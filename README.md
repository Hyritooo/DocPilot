# DocPilot

这个仓库把一套已经验证过的文档预处理与证据检索流程，收敛成一个可复用的两 agent 方案。

目标不是复制整个工作区，而是先把最重要的可复用层整理出来：

- 一个负责预处理和 searchable intake 的 agent
- 一个负责 index-first 检索和证据组织的 agent
- 一套清晰的目录约定、安装说明、运行顺序和自测方法

## 这份仓库解决什么问题

拿到一批新文档后，团队成员应该可以按统一流程完成下面两件事：

1. 把文档预处理成可检索状态，而不是只停在抽取文本。
2. 让 AI agent 以索引优先的方式做证据检索，而不是每次都从原始文件乱搜。

这套方法严格参照一套已经跑通的参考流程：

- 原始文档放在 `Database/`
- 抽取层输出 `txt/json/assets`
- 检索层维护 `Source_Index/`
- 可复用工具放在 `Tools/`
- agent 行为放在 `.github/agents/` 和 `.github/instructions/`

## 仓库内容

```text
DocPilot/
├── .github/
│   ├── agents/
│   │   ├── corpus-preprocessing.agent.md
│   │   └── corpus-retrieval.agent.md
│   └── instructions/
│       └── workflow-routing.instructions.md
├── .cursor/
│   └── rules/
│       └── document-preprocess-retrieval.mdc
├── docs/
│   ├── current-workspace-agent-summary.md
│   ├── platform-adapters.md
│   ├── self-test.md
│   ├── setup-and-platforms.md
│   └── two-agent-methodology.md
├── scripts/
│   ├── install_platform_adapters.py
│   ├── platform_adapter_payload.py
│   └── selftest.py
├── .gitignore
├── AGENTS.md
├── bootstrap.py
├── CLAUDE.md
├── GEMINI.md
└── requirements.txt
```

## 先看哪几个文件

- `docs/current-workspace-agent-summary.md`: 当前工作区两个现有 agent 的完整总结
- `docs/two-agent-methodology.md`: 我建议整理后的两 agent 方法论主文档
- `.github/agents/`: 准备给 GitHub 仓库使用的两个 agent 定义
- `docs/setup-and-platforms.md`: 安装方式、平台边界、最小可运行子集
- `docs/platform-adapters.md`: VS Code 之外的平台适配规则与安装方式
- `scripts/selftest.py`: 对这份方法论和当前工作区实际入口做一致性检查

## 快速开始

如果你后面准备把这份方法论变成一个真正可运行的公开或团队仓库，建议使用下面的最小步骤：

```bash
python bootstrap.py
```

如果你希望安装后顺手跑一遍当前仓库自测：

```bash
python bootstrap.py --run-selftest
```

然后把当前工作区中真正执行处理与检索的最小运行层一并带上：

- `Tools/10_Document_Processing/`
- `Tools/40_Retrieval/`
- `Tools/python_shared/`
- `Database/` 的你的实际文档语料
- `Source_Index/` 的索引输出目录

如果只是先评审方法论本身，直接阅读 `docs/` 和 `.github/agents/` 即可。

如果你要把这套方法直接装到别人的仓库里，再补一步：

```bash
python scripts/install_platform_adapters.py --platform all --target-root /path/to/target-repo
```

这个 Python 安装器会把当前两 agent 方法导出成跨平台常见入口：

- `AGENTS.md`
- `CLAUDE.md`
- `GEMINI.md`
- `.cursor/rules/document-preprocess-retrieval.mdc`

## 推荐使用方式

```mermaid
flowchart TD
    A[New documents] --> B[Corpus Preprocessing agent]
    B --> C[txt/json/assets extraction]
    C --> D[document index registration]
    D --> E[chunk index rebuild]
    E --> F[intake acceptance]
    F --> G[search-ready corpus]
    G --> H[Corpus Retrieval agent]
    H --> I{baseline enough?}
    I -- yes --> J[evidence-backed answer]
    I -- no --> K[Graph expansion or other graph layer]
    K --> L[re-ground to corpus]
    L --> J
```

## 设计取向

- 用两类 agent 切开预处理和检索，降低角色混杂。
- 预处理默认以 searchable completion 为结束条件，不停在 extraction-only。
- 检索默认走 index-first，而不是 raw-file-first。
- 图扩展层只做扩展，不是基础真相层。
- repo 要先把方法讲清楚，再决定是否把工具完全 vendor 进去。

## 自测

这份草稿带了一个结构与入口一致性自测脚本。它会检查：

- 必要文件是否齐全
- agent frontmatter 是否存在
- 平台适配文件是否与 Python 渲染源保持一致
- 当前工作区的关键预处理与检索入口是否存在
- 这些入口的 `--help` 是否可以跑通
- 平台适配安装器是否能在临时目录里成功导出文件

运行方式：

```bash
python .\scripts\selftest.py
```

也可以直接通过 bootstrap 入口执行：

```bash
python bootstrap.py --run-selftest
```