# 自测说明

这份方法论草稿带了一个自测脚本，目标不是验证整库语料质量，而是验证两件事：

1. 这份“GitHub 版方法论仓库骨架”本身是不是完整
2. 它引用的当前工作区关键入口是不是还真实存在、还能正常显示帮助信息
3. 新增的平台适配文件是不是和 Python 渲染源保持一致

## 自测覆盖范围

### 结构检查

- README 是否存在
- `AGENTS.md` 是否存在
- `CLAUDE.md` 是否存在
- `GEMINI.md` 是否存在
- `.cursor/rules/document-preprocess-retrieval.mdc` 是否存在
- 两个 `.github/agents/*.agent.md` 是否存在
- 路由 instruction 是否存在
- 主要文档是否存在
- 平台适配脚本是否存在

### frontmatter 检查

- agent 文件是否包含 `---`
- 是否有 `name:`
- 是否有 `description:`

### 当前工作区关键入口检查

- `Tools/10_Document_Processing/preprocess_document_folder.py`
- `Tools/40_Retrieval/register_database_documents.py`
- `Tools/40_Retrieval/build_chunk_index.py`
- `Tools/40_Retrieval/run_intake_acceptance.py`
- `Tools/40_Retrieval/check_retrieval_health.py`
- `.github/skills/document-intake-retrieval-workflow/scripts/preprocess-folder.py`

### 命令级 smoke test

脚本会对关键入口执行 `--help`，确认它们当前至少能被 Python 调起。

### 平台适配一致性检查

脚本会：

- 读取 `scripts/platform_adapter_payload.py`
- 验证 repo 内现有平台文件是否和渲染结果一致
- 在临时目录里运行一次 `scripts/install_platform_adapters.py --platform all`
- 确认安装器能真正导出目标文件

## 运行方式

### 运行方式

```bash
python .\scripts\selftest.py
```

或者通过 bootstrap 入口在安装完成后直接调用：

```bash
python bootstrap.py --run-selftest
```

## 可选参数

如果方法论文件夹不在工作区根目录下，可以显式传入当前工作区根目录：

```bash
python .\scripts\selftest.py --workspace-root C:\path\to\workspace
```

## 通过标准

自测通过，说明这份方法论至少满足：

- 角色定义齐全
- 路由规则齐全
- 文档齐全
- 它引用的关键处理入口和检索入口没有漂移

它不代表整个语料已经健康，也不代表所有依赖在任何机器上都一定装全。那属于运行环境验证，不属于这份方法论草稿的最小自测范围。