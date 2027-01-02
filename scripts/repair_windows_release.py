from pathlib import Path
import re

account_path = Path("app/lib/services/shanhai_account.dart")
account = account_path.read_text(encoding="utf-8")
primary = "const shanhaiPanelApiBaseUrl = 'https://panel.724120.xyz/api/v1/';"
if primary not in account:
    raise SystemExit("Primary panel API constant missing")
account = account.replace(primary, primary + "\nconst shanhaiPanelApiFallbackBaseUrl = 'https://panel.yunjiway.com/api/v1/';", 1)
anchor = "  Future<Map<String, dynamic>?> _retryThroughRunningProxy("
helper = """  Future<dynamic> _requestPanel(String method, String path, {
    Map<String, dynamic>? data,
    Map<String, String>? headers,
    bool authenticationRequired = false,
  }) async {
    try {
      return await _request(method, '$_baseUrl$path', data: data, headers: headers,
          authenticationRequired: authenticationRequired);
    } catch (primaryError) {
      final fallbackBase = shanhaiPanelApiFallbackBaseUrl;
      if (Uri.parse(_baseUrl).host == Uri.parse(fallbackBase).host) rethrow;
      try {
        return await _request(method, '$fallbackBase$path', data: data, headers: headers,
            authenticationRequired: authenticationRequired);
      } catch (fallbackError) {
        if (fallbackError is DioException &&
            (fallbackError.response?.statusCode == 401 || fallbackError.response?.statusCode == 403)) rethrow;
        throw ShanhaiAccountException(
          '主线路 panel.724120.xyz 请求失败（$primaryError）；备用线路 panel.yunjiway.com 请求失败（$fallbackError）。');
      }
    }
  }

"""
if anchor not in account: raise SystemExit("Panel helper insertion point missing")
account = account.replace(anchor, helper + anchor, 1)
replacements = [
    ("_request(\n        'POST',\n        '${_baseUrl}passport/auth/login',", "_requestPanel(\n        'POST',\n        'passport/auth/login',"),
    ("_request(\n          'GET',\n          '${_baseUrl}user/info',", "_requestPanel(\n          'GET',\n          'user/info',"),
    ("_request(\n          'GET',\n          '${_baseUrl}user/getSubscribe',", "_requestPanel(\n          'GET',\n          'user/getSubscribe',"),
]
for old, new in replacements:
    if old not in account: raise SystemExit("Panel API call-site anchor missing")
    account = account.replace(old, new, 1)

old_plan = """          (planId is num && planId == 0 ? true : null) ??
          (RegExp(r'免费|free|trial', caseSensitive: false).hasMatch(planName)"""
new_plan = """          (planId is num && planId == 0 ? true : null) ??
          (planId is num && planId > 0 ? false : null) ??
          (planId is String && int.tryParse(planId) == 0 ? true : null) ??
          (planId is String && (int.tryParse(planId) ?? 0) > 0 ? false : null) ??
          (RegExp(r'免费|free|trial', caseSensitive: false).hasMatch(planName)"""
if old_plan not in account: raise SystemExit("Plan ID inference anchor missing")
account = account.replace(old_plan, new_plan, 1)

old_catch = """    } catch (_) {
      state = ShanhaiAccountState(
        hasStoredAuth: true,
        account: account,
        subscriptionImportStatus: '订阅自动导入失败，请稍后刷新重试。',
      );
    }"""
new_catch = """    } catch (error) {
      final detail = error is DioException
          ? (error.response?.statusCode != null
              ? 'HTTP ${error.response!.statusCode}'
              : (error.message ?? error.type.name))
          : error.toString();
      state = ShanhaiAccountState(
        hasStoredAuth: true,
        account: account,
        error: '订阅自动导入失败：$detail',
        subscriptionImportStatus: '订阅自动导入失败：$detail',
      );
    }"""
if old_catch not in account: raise SystemExit("Subscription error handler anchor missing")
account = account.replace(old_catch, new_catch, 1)
account_path.write_text(account, encoding="utf-8")

request_path = Path("app/lib/common/request.dart")
request = request_path.read_text(encoding="utf-8")
old_download = """    return _download<Uint8List>(url, ResponseType.bytes);
  }

  Future<Response<String>> getTextResponseForUrl"""
new_download = """    if (Platform.isWindows) {
      final options = Options(responseType: ResponseType.bytes, headers: {
        ...target.headers,
        HttpHeaders.cacheControlHeader: 'no-cache, no-store, max-age=0',
        HttpHeaders.pragmaHeader: 'no-cache',
      });
      try {
        final response = await _directUpdateDio.getUri<Uint8List>(target.uri, options: options);
        final bytes = response.data ?? Uint8List(0);
        if (bytes.length > maxSubscriptionDownloadBytes) {
          throw DioException(requestOptions: response.requestOptions, message: '订阅响应超过大小限制。');
        }
        return response;
      } catch (directError) {
        commonPrint.log('Direct Windows subscription download failed; retrying through proxy: ${compactError(directError)}',
            logLevel: LogLevel.warning);
        try {
          final response = await _updateProxyDio.getUri<Uint8List>(target.uri, options: options);
          final bytes = response.data ?? Uint8List(0);
          if (bytes.length > maxSubscriptionDownloadBytes) {
            throw DioException(requestOptions: response.requestOptions, message: '代理订阅响应超过大小限制。');
          }
          return response;
        } catch (proxyError) {
          throw DioException(requestOptions: RequestOptions(path: url),
              message: '订阅直连失败：${compactError(directError)}；代理重试失败：${compactError(proxyError)}',
              error: proxyError);
        }
      }
    }
    return _download<Uint8List>(url, ResponseType.bytes);
  }

  Future<Response<String>> getTextResponseForUrl"""
if old_download not in request: raise SystemExit("Windows subscription download anchor missing")
request_path.write_text(request.replace(old_download, new_download, 1), encoding="utf-8")

action_path = Path("app/lib/providers/action.dart")
action = action_path.read_text(encoding="utf-8")
if "import 'package:yaml/yaml.dart';" not in action:
    action = action.replace(
        "import 'package:flutter_riverpod/flutter_riverpod.dart';",
        "import 'package:flutter_riverpod/flutter_riverpod.dart';\nimport 'package:yaml/yaml.dart';",
        1,
    )
action_path.write_text(action, encoding="utf-8")

profiles_path = Path("app/lib/providers/actions/profiles.dart")
profiles = profiles_path.read_text(encoding="utf-8")
pattern = re.compile(r"  Future<void> importProfileFromLinkSilently\(.*?\n  \}\n\n  /// Ids are taken up front", re.S)
replacement = """  Future<void> importProfileFromLinkSilently(String link, {String? label}) async {
    String normalizedUrl(String value) {
      final uri = Uri.tryParse(value);
      if (uri == null) return value;
      final query = Map<String, String>.from(uri.queryParameters)..remove('flag');
      return uri.replace(queryParameters: query).toString();
    }
    final normalizedLink = normalizedUrl(link);
    final existing = ref.read(profilesProvider).where((profile) =>
        profile.type == ProfileType.url && normalizedUrl(profile.url) == normalizedLink).firstOrNull;

    // Always download to a temporary profile first; never let URL de-duplication
    // skip a request or let an empty response overwrite the last good profile.
    final temporary = Profile.normal(label: label, url: link);
    final downloaded = await _withAgeSecretKey(temporary, _download);
    final downloadedFile = await downloaded.file;
    final Object? decoded;
    try {
      decoded = loadYaml(await downloadedFile.readAsString());
    } catch (error) {
      await clearEffect(downloaded.id);
      throw MessageException('订阅文件解析失败：$error');
    }
    final proxies = decoded is Map ? decoded['proxies'] : null;
    final providers = decoded is Map ? decoded['proxy-providers'] : null;
    final nodeCount = (proxies is List ? proxies.length : 0) +
        (providers is Map ? providers.length : 0);
    if (nodeCount <= 0) {
      await clearEffect(downloaded.id);
      throw MessageException('订阅下载成功，但节点数为 0；已保留原有节点配置。');
    }

    final Profile saved;
    if (existing != null) {
      saved = await existing.copyWith(
        label: label == null || label.trim().isEmpty ? existing.label : label.trim(),
        url: link,
        subscriptionInfo: downloaded.subscriptionInfo,
      ).saveFile(await downloadedFile.readAsBytes(), validate: _validateProfile);
      await clearEffect(downloaded.id);
    } else {
      saved = downloaded;
    }
    putProfile(saved);
    ref.read(currentProfileIdProvider.notifier).value = saved.id;
    ref.read(setupActionProvider.notifier).applyProfileDebounce(silence: true);
    commonPrint.log('Yunji subscription imported: ${saved.realLabel}, nodes/providers: $nodeCount',
        logLevel: LogLevel.info);
  }

  /// Ids are taken up front"""
profiles, count = pattern.subn(replacement, profiles, count=1)
if count != 1: raise SystemExit("Forced subscription importer replacement failed")
profiles_path.write_text(profiles, encoding="utf-8")

shared_path = Path("app/lib/views/shanhai/shanhai_shared.dart")
shared = shared_path.read_text(encoding="utf-8")
shared = shared.replace("'全天候连接，始终多一点'", "'云外有界，连接无界'")
shared = shared.replace("'assets/images/yunji-brand.jpg'", "'assets/images/未来地球轨道徽标展演.png'")
shared = shared.replace("fit: BoxFit.cover,", "fit: BoxFit.contain,", 1)
shared = shared.replace(".copyWith(color: color);",
    ".copyWith(color: color, fontFamilyFallback: const ['Twemoji', 'Segoe UI Emoji']);", 1)
shared_path.write_text(shared, encoding="utf-8")
for file in Path("app/lib").rglob("*.dart"):
    source = file.read_text(encoding="utf-8")
    updated = source.replace("'全天候连接，始终多一点'", "'云外有界，连接无界'")
    updated = updated.replace('"全天候连接，始终多一点"', '"云外有界，连接无界"')
    if updated != source: file.write_text(updated, encoding="utf-8")

update_path = Path("app/lib/common/app_update.dart")
update = update_path.read_text(encoding="utf-8")
old_detect = "return File(join(appPath.executableDirPath, 'unins000.exe')).existsSync();"
new_detect = """return File(join(appPath.executableDirPath, 'unins000.exe')).existsSync() ||
      File(join(appPath.executableDirPath, 'Uninstall.exe')).existsSync();"""
if old_detect not in update: raise SystemExit("Windows installer detection anchor missing")
update = update.replace(old_detect, new_detect, 1)
old_args = "return '/SILENT /SUPPRESSMSGBOXES /NORESTART /SP- /updatefrom=$pid';"
if old_args not in update: raise SystemExit("Windows updater args anchor missing")
update = update.replace(old_args, "return '/S /updatefrom=$pid';", 1)
update_path.write_text(update, encoding="utf-8")
print("Windows subscription, failover, node validation, branding and updater patches applied.")


rules_path = Path("app/lib/views/shanhai/shanhai_rules.dart")
rules = rules_path.read_text(encoding="utf-8")
old_paid = """    final profile = ref.watch(currentProfileProvider);\n    final paid = _isPaid(profile);"""
new_paid = """    final profile = ref.watch(currentProfileProvider);\n    final account = ref.watch(shanhaiAccountProvider).account;\n    final paid = _isPaid(profile, account);"""
if old_paid not in rules:
    raise SystemExit("Paid rules state anchor missing; refusing to publish")
rules_path.write_text(rules.replace(old_paid, new_paid, 1), encoding="utf-8")

shared_path = Path("app/lib/views/shanhai/shanhai_shared.dart")
shared = shared_path.read_text(encoding="utf-8")
shared = shared.replace("fontFamilyFallback: const ['Twemoji', 'Segoe UI Emoji']", "fontFamilyFallback: const ['Segoe UI', 'Segoe UI Symbol', 'Segoe Fluent Icons', 'Microsoft YaHei UI', 'Twemoji', 'Segoe UI Emoji']")
shared_path.write_text(shared, encoding="utf-8")
print("Windows paid state, country selector, rule actions and font fallbacks repaired.")
