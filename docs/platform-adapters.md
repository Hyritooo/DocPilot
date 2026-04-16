# 平台适配说明

这份方法论仓库现在把“VS Code 之外的平台适配”单独拆成一层，并且只使用 Python 脚本生成规则文件，不再依赖 PowerShell。

## 目标

让不同 IDE 或 CLI 拿到同一套方法论时，不需要手工再写一遍规则文件。

核心做法是：

1. 用 `.github/agents/` 和 `.github/instructions/` 保留原始方法约束
2. 用一个 Python 渲染源统一生成其他平台入口
3. 把这些平台入口控制在 repo-local 文件层，而不是依赖 shell hook

## 当前支持的输出文件

| 平台 | 输出文件 | 说明 |
|---|---|---|
| Claude Code | `CLAUDE.md` | Claude Code 常见 repo-local 规则入口 |
| Cursor | `.cursor/rules/document-preprocess-retrieval.mdc` | Cursor rule 文件 |
| Gemini CLI | `GEMINI.md` | Gemini CLI 常见 repo-local 规则入口 |
| Codex | `AGENTS.md` | 当前方法包默认走 generic agents 文件 |
| GitHub Copilot CLI | `AGENTS.md` | 当前方法包默认走 generic agents 文件 |
| Aider | `AGENTS.md` | 当前方法包默认走 generic agents 文件 |
| OpenCode | `AGENTS.md` | 当前方法包默认走 generic agents 文件 |
| OpenClaw | `AGENTS.md` | 当前方法包默认走 generic agents 文件 |
| Trae | `AGENTS.md` | 当前方法包默认走 generic agents 文件 |

说明：

- 并不是所有平台都已经形成稳定统一的 repo-local 规则文件标准
- 对这些平台，当前方法包统一落到 `AGENTS.md`
- 这样至少能保证“同一份方法约束”被复用，而不是每个平台各写一套互相漂移的说明

## Python 安装器

安装器位置：`scripts/install_platform_adapters.py`

最常用命令：

```bash
python scripts/install_platform_adapters.py --platform all --target-root /path/to/target-repo
```

只安装单个平台：

```bash
python scripts/install_platform_adapters.py --platform claude --target-root /path/to/target-repo
python scripts/install_platform_adapters.py --platform cursor --target-root /path/to/target-repo
python scripts/install_platform_adapters.py --platform gemini --target-root /path/to/target-repo
```

列出支持的平台：

```bash
python scripts/install_platform_adapters.py --list-platforms
```

## 安装器行为

这个脚本会：

- 从统一的 Python 渲染源生成各平台文件
- 自动创建必要目录
- 避免无意覆盖非本方法包管理的现有文件
- 在文件已经是本方法包生成物时允许安全覆盖

如果你确实想强制覆盖已有文件，可以加 `--force`。

## 为什么不用 shell hook

这一步刻意没有做 shell hook，原因是：

1. hook 格式在不同平台之间差异太大
2. 很多 hook 天生带 shell 假设，不利于跨平台
3. 你这次明确要求“只能用 Python 写脚本”

所以当前方案只做 repo-local 规则文件，不做 shell 注入。

## 方法论约束如何保持一致

一致性靠的是 `scripts/platform_adapter_payload.py`。

它是当前所有平台适配文件的单一渲染源：

- `AGENTS.md`
- `CLAUDE.md`
- `GEMINI.md`
- `.cursor/rules/document-preprocess-retrieval.mdc`

这样做的好处是：

- 更新方法时只改一处
- 自测可以直接验证 repo 内文件是否漂移
- 外部仓库安装出的规则文件和当前仓库内审阅文件保持同源

## 能力边界

平台适配文件解决的是“agent 如何被正确引导”，不是“底层工具一定跨平台”。

因此它们能保证的是：

- 预处理和检索的角色边界一致
- searchable intake 和 index-first retrieval 规则一致
- 图扩展层只作为扩展层的规则一致

但它们不能自动改变这些事实：

- 旧 Office COM 自动化仍是 Windows-only
- 目标仓库仍然需要真实的 `Database/`、`Source_Index/`、`Tools/` 才能跑完整流程

## 推荐使用顺序

1. 先把方法论 repo 审过
2. 再把 `Tools/`、`Database/`、`Source_Index/` 最小运行层决定下来
3. 然后用 `install_platform_adapters.py` 把规则落到目标仓库
4. 最后在目标仓库跑 `scripts/selftest.py` 或对应的安装后自检