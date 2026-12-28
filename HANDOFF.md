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
