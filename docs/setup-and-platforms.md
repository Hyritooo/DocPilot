# 安装与平台说明

这份方法论仓库现在按“纯 Python 脚本 + 平台规则文件”的思路整理，不再依赖 PowerShell 作为默认入口。

这里要区分两层：

1. 方法论与 agent 规则层：可以跨平台分发
2. 实际文档处理工具层：有一部分仍然受底层依赖约束

## 推荐基础环境

- Python 3.10+
- 任意支持 Python 的终端或 IDE
- 一个能消费 repo 规则文件的 agent 平台，例如 VS Code Copilot Chat、Claude Code、Cursor、Gemini CLI，或读取 `AGENTS.md` 的其他客户端

## 平台支持矩阵

| 能力 | 支持度 | 说明 |
|---|---|---|
| 方法论文档阅读 | 完整跨平台 | 纯 Markdown，无平台依赖 |
| 平台适配安装器 | 完整跨平台 | `scripts/install_platform_adapters.py` 只使用 Python 标准库 |
| 自测脚本 | 完整跨平台 | `scripts/selftest.py` 只使用 Python 标准库 |
| PDF / 文本 / JSON / 检索索引相关流程 | 基本跨平台 | 以 Python 实现为主 |
| 旧版 Office / COM 自动化抽取 | Windows 限定 | 依赖 `pywin32` 和本地 Office 自动化 |
| VS Code + GitHub Copilot Chat | 完整推荐 | 可直接使用 `.github/agents/` 和 `.github/instructions/` |
| Claude Code | 推荐 | 使用 `CLAUDE.md` |
| Cursor | 推荐 | 使用 `.cursor/rules/document-preprocess-retrieval.mdc` |
| Gemini CLI | 推荐 | 使用 `GEMINI.md` |
| Codex / GitHub Copilot CLI / Aider / OpenCode / OpenClaw / Trae | 可用 | 默认使用根目录 `AGENTS.md` |

## 关键边界

“只用 Python 写脚本”这件事已经做到，但这不等于所有处理能力都自动跨平台。

真正的限制在底层能力，不在脚本语言：

- Python 脚本本身可以跨平台运行
- 但如果处理链依赖 Windows COM 或本地 Office 自动化，那么那一段仍然是 Windows-only

因此更准确的结论是：

- agent 规则分发层已经可以跨平台
- 非 COM 的处理和检索层可以大体跨平台
- 依赖 `pywin32` 的旧 Office 路径仍是 Windows-only

## 基础安装

在仓库根目录执行：

```bash
python bootstrap.py
```

它会：

- 创建或复用 `.venv`
- 用虚拟环境解释器升级 `pip`
- 安装 `requirements.txt`

如果你想在安装后直接做一轮仓库自检：

```bash
python bootstrap.py --run-selftest
```

如果你想手动执行底层步骤，等价命令如下：

```bash
python -m venv .venv
python -m pip install -r requirements.txt
```

如果你希望明确使用虚拟环境解释器，可以用占位写法：

```text
<venv-python> -m pip install -r requirements.txt
<venv-python> scripts/selftest.py
```

其中：

- Windows 下通常是 `.venv/Scripts/python.exe`
- macOS / Linux 下通常是 `.venv/bin/python`

## requirements.txt 说明

当前依赖与现工作区保持一致，但已做跨平台处理：

- `openpyxl`
- `pypdf`
- `pywin32` 仅在 Windows 上安装

这意味着：

- 非 Windows 平台不会因为 `pywin32` 直接安装失败
- 但非 Windows 平台也不应承诺 COM/Office 自动化那部分能力

## 平台适配安装

详见 `docs/platform-adapters.md`。最常用入口如下：

```bash
python scripts/install_platform_adapters.py --platform all --target-root /path/to/target-repo
```

这个脚本会把方法论导出成常见平台文件：

- `AGENTS.md`
- `CLAUDE.md`
- `GEMINI.md`
- `.cursor/rules/document-preprocess-retrieval.mdc`

## 最小可运行子集

如果你后面准备把这份方法论升级成真正“别人 clone 就能开始用”的仓库，建议至少包含下面这些目录：

```text
.github/
  agents/
  instructions/
Database/
Source_Index/
Tools/
  10_Document_Processing/
  40_Retrieval/
  python_shared/
requirements.txt
```

### 解释

- `.github/` 负责 VS Code / Copilot Chat 的 agent 行为和路由
- `Database/` 放原始语料
- `Source_Index/` 放检索层工件
- `Tools/10_Document_Processing/` 负责抽取
- `Tools/40_Retrieval/` 负责注册、建索引、验收、健康检查
- `Tools/python_shared/` 负责被这些脚本复用的公共层

## 运行层建议

### 预处理推荐入口

- 优先使用 Python 实现层入口，而不是 shell wrapper
- 目标是 searchable intake，而不是 extraction-only

### 检索推荐入口

- 优先从 `database_document_index.csv` 和 `database_chunk_index.jsonl` 启动检索
- 高可信输出前做 retrieval health check

## 对外发布前还建议补的东西

如果后面要真正发到 GitHub 给团队或外部同事使用，建议在这个草稿基础上继续补：

1. 一个空的 `Database/README.md`，说明如何放入新语料
2. 一个空的 `Source_Index/README.md`，说明哪些文件是生成物
3. 继续扩充 `bootstrap.py`，把目标仓库初始化、最小目录模板生成、以及可选的安装后检查也收进去
4. 继续扩充 `install_platform_adapters.py`，按更多 agent 平台生成 repo-local 规则文件