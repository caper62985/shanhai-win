# SHANHAI Windows 构建交接

总档案与产品约束： [Android 主仓库 HANDOFF.md](https://github.com/caper62985/shanhai-build/blob/main/HANDOFF.md)

- 仓库：`caper62985/shanhai-win`，main 分支。
- 目标：Windows x64 ZIP。
- workflow：`.github/workflows/shanhai-windows-x64.yaml`。
- 已知 Run 2：https://github.com/caper62985/shanhai-win/actions/runs/52228896676；接手前必须查询最新状态。
- 预期产物：`Shanhai-Windows-x64-2026.12.28.zip`。
- 验收：ZIP 存在、内容完整、PE machine 为 x64。
- 共享定制来源：Android 主仓库 `overlay/`。
- Tailscale 保留。不要为了构建通过而删功能。
- 每次工作前先读主仓库 HANDOFF，再查本仓库最新 commit / run / job / artifact。结束前更新本文件和主档案。
- 绝不将 CI 编译成功描述为实机通过；用户 Windows 实测结果单独记录。


## 2027-01-01 | Windows 云际品牌清理
- 需求：Windows 程序图标、启动/关于品牌图、托盘图标统一为云际；去掉 FlClash 首次启动免责弹窗和设置页免责入口；清理可见 FlClash 品牌字样。
- 修改：共享 overlay 的会员页和首页品牌文字改为云际；删除免责入口；Windows workflow 将 yunji-brand.jpg 生成 app_icon.ico、assets/images/icon.png 和四个托盘状态图标；覆盖可见本地化字符串；将 showDisclaimer 改为直接同意以取消启动弹窗。
- 文件：shanhai-build/overlay/lib/views/tools.dart、overlay/lib/views/shanhai/shanhai.dart、overlay/lib/views/shanhai.dart；shanhai-win/.github/workflows/shanhai-windows-x64.yaml。
- Commit：overlay 5d275a163f9d6cc7c4771208c649cbbaffb09cda、4f34944bcadd26d8dc731fa25b7963eb9b36bf60、d7b3f5329f6d7cdb9d4d6389fca2f037e7276a7a；Windows workflow 0e2143b2a4a51422cde02248b376f825f4c5b9b6。
- Actions Run：[#13](https://github.com/caper62985/shanhai-win/actions/runs/53073378719)。
- 编译状态：排队/待验证。
- 实机验证：待实测。
- 未完成：登录窗口跳转网页打不开，需确认是 Tailscale 授权网页登录，还是会员登录界面的网页链接，再针对具体入口修复。
