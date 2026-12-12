# Codex Smart Router v3 — user-selected Root

一套可直接复制/安装到 Codex 的多 Agent 路由配置，目标是：**尽量保持复杂任务质量，同时减少高价模型的无效 token 消耗。**

## 角色映射

```text
Current conversation model -> Root

Optional roles for independent work
gpt-6-luna -> explorer / researcher / tester / fast_worker
gpt-6.1-terra -> worker
gpt-6.1-terra -> browser_operator
gpt-6.2-sol -> expert / reviewer
gpt-6.3-astra -> deep_reviewer (high effort, high-risk review only)
```

Root 使用当前会话模型，直接处理简单、顺序依赖强或需要共享状态的工作。按收益选择独立子任务。

## 路由原则

- Root：用户在 Codex 对话框模型选择器中选什么模型，该对话就用什么模型做 Root；包括 Astra 在内的 Root 都可以直接完成分析、实现、测试、Review 和整合。
- 委派前评估上下文交接、协调和验收成本。未指定模型时，通用子代理默认使用 GPT-6 Luna，推理强度为 medium。
- 不要求固定代理数量，也不要求 explorer → worker → tester → reviewer 的角色流水线。运行时并发上限只是容量限制，不是启动目标。
- 委派发生时，优先用 Luna 做聚焦搜索、研究、验证和明确的小改动；Terra 做常规实现；Sol 做困难实现或有必要的独立 Review。
- 简单界面操作可由 Root 直接完成。较长且独立的浏览器或原生应用流程可委派给 browser_operator。同一会话同时只允许一个执行者控制界面。
- 优先使用合适的专用工具。移交时说明当前状态、授权范围和验收标准，接管后重新核实界面。
- 若无法委派且用户未限定执行者，Root 可在原有权限下继续。登录、确认和手动接管要求不随委派改变。
- 额外的 Astra subagent 只用于失败代价很高的独立深度复核；这项限制不影响 Astra 作为 Root 正常工作。

## 版本要求

建议使用最新 Codex App / Codex CLI。

- 使用前核对当前账户可用模型。角色文件的固定型号优先于通用子代理默认值。
- 额外的 GPT-6.3 Astra subagent 仅在实际需要高风险深度复核时才会被调用；用户选择 Astra 作为 Root 时不受此限制。

默认情况下，安装器不会设置或替换 `model`、`model_reasoning_effort`。请直接在 Codex 对话框选择 Root 模型；新对话和当前对话都可独立选择。

如果希望给“未在对话框显式选择模型”的新对话设置默认值，可在安装时传入 `--default-model`。这是默认值，不会覆盖用户在对话框中的选择；对话框选择始终优先。

---

# 方案 A：全局安装（推荐）

一次安装后，所有 Codex 项目都可以使用。

## 一条命令安装（无需 clone 或保留项目目录）

安装器会将 GitHub 归档下载到临时目录，执行全局安装后自动删除临时文件。

### macOS / Linux

```bash
curl -fsSL https://raw.githubusercontent.com/nar142857/codex-smart-router/main/scripts/install-remote.sh | bash
```

### Windows PowerShell

```powershell
irm https://raw.githubusercontent.com/nar142857/codex-smart-router/main/scripts/install-remote.ps1 | iex
```

如需固定某个已审阅的 tag、分支或 commit，可先下载引导脚本后传入 `--ref`（macOS / Linux），或保存脚本后使用 `-Ref`（PowerShell）。默认使用 `main` 的最新版本。

## 可选：设置默认 Root 模型

以下命令只设置 Codex 的默认模型。用户在对话框模型选择器中选择的模型始终优先，并成为当前对话的 Root。

```bash
curl -fsSL https://raw.githubusercontent.com/nar142857/codex-smart-router/main/scripts/install-remote.sh | bash -s -- --default-model gpt-6.1-terra
```

默认推理强度为 `medium`；需要时可明确指定：

```bash
curl -fsSL https://raw.githubusercontent.com/nar142857/codex-smart-router/main/scripts/install-remote.sh | bash -s -- --default-model gpt-6.2-sol --default-reasoning-effort high
```

PowerShell（先保存引导脚本再传入参数）：

```powershell
irm https://raw.githubusercontent.com/nar142857/codex-smart-router/main/scripts/install-remote.ps1 -OutFile install-remote.ps1
.\install-remote.ps1 -DefaultModel gpt-6.1-terra
```

## macOS / Linux

解压后进入目录：

```bash
cd codex-smart-router
chmod +x scripts/install-global.sh
./scripts/install-global.sh
```

可选默认模型：`./scripts/install-global.sh --default-model gpt-6.1-terra`。

安装器会：

- 安装角色到 `~/.codex/agents/`
- 安装 Skill 到 `~/.agents/skills/smart-router/`
- 合并路由规则到 `~/.codex/AGENTS.md`
- 合并 `~/.codex/config.toml` 中的 `[agents]` 设置及 8 个角色注册；不写入 Root 模型
- 保留你其他 config section，例如 MCP server / provider / permissions
- 项目级安装同样采用备份、合并和 TOML 校验，不覆盖项目已有的顶层配置或 AGENTS 规则
- 新增 `~/.codex/smart-router.toml`，默认在任务结束时显示 root 与各 subagent 的 token 用量快照
- 修改已有文件前自动生成 `.bak-时间戳` 备份

## Windows PowerShell

```powershell
cd codex-smart-router
powershell -ExecutionPolicy Bypass -File .\scripts\install-global.ps1
```

可选默认模型：`powershell -ExecutionPolicy Bypass -File .\scripts\install-global.ps1 -DefaultModel gpt-6.1-terra`。

安装完成后**完全退出并重启 Codex App / CLI**。

> 如果安装后 Codex 报 `expected struct AgentRoleToml in \`agents\``，请运行 `./scripts/repair-global.sh`，详见 [HOTFIX.md](HOTFIX.md)。

---

# 方案 B：项目级安装

适合只想让某一个 repo 使用这套架构。

## macOS / Linux

```bash
./scripts/install-project.sh /path/to/your/repo
```

## Windows PowerShell

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install-project.ps1 -Target "D:\Projects\MyApp"
```

项目最终会包含：

```text
repo/
├── .codex/
│   ├── config.toml
│   └── agents/
├── .agents/
│   └── skills/
│       └── smart-router/
│           └── SKILL.md
└── AGENTS.md
```

远程引导安装只支持全局安装；项目级安装仍需传入目标项目路径。

---

# 怎么使用

## 任务结束时的 Token 用量报告

默认开启。实际路由或有子代理用量时，运行已安装的 `scripts/token_report.py`，普通单代理任务跳过。优先按 CODEX_THREAD_ID 定位当前会话，未指定线程时按工作目录选择最近的主会话。按本轮 ID 筛选记录，使用响应 ID 去重。快照生成后才发送的最终回复不在统计内。

默认按代理展示总 Token、预估 Credits、任务占比和 API 等价费用。添加 `--detailed` 可查看输入、缓存命中、输出和预算占比。也可用 `--root-turn-id` 指定轮次。估算采用 [OpenAI 标准 API 费率](https://developers.openai.com/api/docs/pricing) 和 [Codex Credits 标准费率](https://help.openai.com/en/articles/11481834-chatgpt-rate-card-business-enterpriseedu-credit-based-pricing)，本轮更新于 2026-12-13。未知模型费用和含未知模型的任务占比显示 N/A。实际套餐、加速模式和其他优惠以账单为准。

可在 smart-router.toml 设置预算分母，例如

```toml
quota_budget_credits = 1000
```

全局关闭：编辑 `~/.codex/smart-router.toml`。关闭后，即使使用 Smart Router 或 subagent 也不输出报告：

```toml
token_usage_report = false
```

项目级关闭：在项目根目录创建或编辑 `.codex/smart-router.toml`，写入相同设置。项目设置优先于全局设置。重新设为 `true` 或删除该行即可恢复；没有配置文件时默认开启。

需要手动查看当前任务快照时，运行已安装 Smart Router skill 中的 `scripts/token_report.py`。项目级安装时该文件位于 `.agents/skills/smart-router/scripts/token_report.py`。

## 1. 普通使用：让 Codex 自动判断

直接正常下任务即可：

```text
实现完整的用户登录和会话管理，并补齐测试。
```

全局规则会要求 Codex：

```text
当前对话选中模型 -> Root / 规划 / 决策 / 整合
Root 可以直接完成常规开发和简单 UI 操作
同一个 UI 会话同时只有一名执行者
其它研发工作仅当子任务独立、边界清楚且工作量足够时委派
委派的聚焦搜索/验证 -> Luna
独立的复杂 UI 流程可委派给 browser_operator / gpt-6.1-terra
委派的常规实现 -> Terra
委派的困难实现或重要 Review -> Sol
额外的极高风险深度复核 -> Astra
```

## 2. 显式调用路由 Skill

复杂任务建议直接写：

```text
$smart-router

实现完整的支付退款功能。
由 Root 先确认边界并推进。独立的复杂界面流程可交给浏览器代理。
其它研发工作只有存在可独立交付、工作量足够的子任务时才委派。
不要固定代理数量，也不要套用角色流水线。
需要委派时，根据实际难度选择 Luna、Terra 或 Sol；仅在失败代价很高且独立复核有明显价值时使用额外的 Astra deep reviewer。
```

## 3. Smoke Test

安装后先运行这个只读任务：

```text
$smart-router

只分析，不修改代码。
并行找出：
1. 应用入口
2. 数据访问层
3. 测试入口

最后只返回关键文件、调用关系和风险。
```

然后再测试实现：

```text
$smart-router

检查当前仓库中三个互不依赖的模块，分别返回入口、关键依赖和现有测试；不要修改文件。
这三个只读结果可以并行获取，Root 最后合并结论。
```

这个示例专门验证独立任务的并行能力，不代表日常任务需要启动三个 subagent。

---

# Agent 列表

| Agent | 模型 | 权限 | 用途 |
|---|---|---|---|
| `explorer` | Luna | read-only | 搜索代码、调用链、依赖、测试 |
| `researcher` | Luna | read-only | API / 框架 / 文档研究 |
| `tester` | Luna | workspace-write | 测试、lint、typecheck、build |
| `fast_worker` | Luna | workspace-write | 非常明确的低风险小改动 |
| `worker` | Terra | workspace-write | 委派的常规实现 |
| `browser_operator` | `gpt-6.1-terra` | workspace-write | 独立的浏览器或桌面操作流程 |
| `expert` | Sol | workspace-write | 困难实现、Debug、算法/并发/性能 |
| `reviewer` | Sol | read-only | 独立代码 Review |
| `deep_reviewer` | Astra | read-only | 仅失败代价很高的独立复核 |

---

# Root 模型选择

在 Codex 模型选择器中指定当前会话的 Root。更换主模型时，已固定型号的子代理保持原有配置。更新角色后在新会话核验。

---

# Luna subagent 启动失败

如果出现类似：

```text
Unknown model gpt-6-luna for spawn_agent
```

或 subagent Luna 返回 404：

1. 先更新 Codex App / CLI 到最新版并重启。
2. 如果 Luna 主线程可用但 subagent 仍不可用，阅读：

```text
fallbacks/luna-to-terra.md
```

临时把 Luna 角色替换成 Terra。

---

# 注意：Codex App Custom Instructions

Codex 的全局 instructions 会使用 `~/.codex/AGENTS.md`。
某些 Codex App 版本中，在 Settings → Personalization 保存 Custom Instructions 可能重写这个文件。
本安装器会在修改前自动备份，但安装后仍建议确认 `~/.codex/AGENTS.md` 中的 `SMART-ROUTER` 区块没有被覆盖。

---

# 包内文件

```text
codex-smart-router/
├── README.md
├── global/
│   ├── .codex/
│   │   ├── config.toml
│   │   ├── AGENTS.md
│   │   └── agents/
│   │       ├── explorer.toml
│   │       ├── researcher.toml
│   │       ├── tester.toml
│   │       ├── fast_worker.toml
│   │       ├── worker.toml
│   │       ├── browser_operator.toml
│   │       ├── expert.toml
│   │       ├── reviewer.toml
│   │       └── deep_reviewer.toml
│   └── .agents/
│       └── skills/
│           └── smart-router/
│               ├── SKILL.md
│               └── scripts/token_report.py
├── project-template/
│   └── AGENTS.md
├── fallbacks/
│   ├── config-root-sol.toml
│   └── luna-to-terra.md
└── scripts/
    ├── install_global.py
    ├── install-global.sh
    ├── install-global.ps1
    ├── install-remote.sh
    ├── install-remote.ps1
    ├── install-project.sh
    ├── install-project.ps1
    ├── repair-global.sh
    └── repair_config.py
```

每次 push 和 pull request 都会在 GitHub Actions 中执行单元测试、Shell 语法、Python 编译和 diff 格式检查。
