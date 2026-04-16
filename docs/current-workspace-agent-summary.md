# 参考工作区两个 agent 总结

这部分先忠实总结当前工作区里已经存在的两个 agent，然后再说明为什么我建议把 GitHub 版方法论重组为“预处理 agent + 检索 agent”。

## 1. Local Workspace Router

对应角色：参考工作区里的本地路由 agent

### 定位

它是工作区级总调度 agent，不是单一流程执行器。

它解决的问题是：同一个工作区同时承载 Database 检索、文档 intake、工具维护、发布同步、agent 定制等多种任务，如果不先路由，agent 很容易混着做。

### 核心职责

- 先判断用户请求属于哪一类工作流
- 再决定该走 retrieval、intake、processing、publishing 还是 customization
- 强调 `Database/`、`Source_Index/`、`Tools/`、`.github/` 是主根目录
- 要求 repo 级行为尽量写进持久化文件，而不是只留在对话里

### 它最强的地方

- 对当前复杂工作区很合适，因为它能先把任务分流
- 对“边界感”要求很强，能减少把检索任务做成工具调试、或把 intake 任务做成临时搜索的情况
- 很适合作为本地 AI 工作区的守门人

### 它的局限

- 它不是一个可直接外发的单一业务 agent
- 它把 publishing、customization 这些本地工作区治理动作也混在职责里
- 对 GitHub 分享场景来说，它过于依赖当前工作区的多任务背景

### 结论

`Local Workspace Router` 更像“本地工作区调度总控”，不是最适合直接对外分享的角色拆分单位。

## 2. Hybrid Retrieval Agent

对应角色：参考工作区里的复杂检索 agent

### 定位

它是一个复杂检索 agent，专门处理基于 `Database/` 和 `Source_Index/` 的高可信度问题回答。

### 核心方法

它遵循一个非常明确的四段式流程：

1. 先做 KB baseline retrieval
2. 判断 baseline 是否仍有缺口
3. 必要时再启用图扩展层
4. 图扩展层给出的候选必须重新回到语料文本里做 re-grounding

### 它最强的地方

- 很强调 index-first，不会一上来就乱翻原始文件
- 能把 baseline 和 graph 扩展分开
- 对“高可信输出”的健康检查要求比较严格
- 适合复杂的 cross-document 问题、案例聚合问题、系统拓扑类问题

### 它的局限

- 它只覆盖检索和回答，不覆盖预处理链路
- 它默认站在“语料已经可检索”的前提上工作
- 如果要给外部同事一个完整可复用方案，只给这个 agent 还不够

### 结论

`Hybrid Retrieval Agent` 很适合作为 GitHub 版方案中的“检索 agent”原型，但它需要和一个对称的“预处理 agent”配套，才能形成闭环。

## 为什么不直接把这两个原样搬到 GitHub

原因很直接：

1. `Local Workspace Router` 太偏本地工作区治理，不够聚焦。
2. `Hybrid Retrieval Agent` 只覆盖检索，不覆盖 intake 和 searchable completion。
3. 对外复用更需要“清晰分工”，而不是“一个调度总控 + 一个复杂检索器”的组合。

## GitHub 版更合适的重组方式

我建议重组为下面两个角色：

### A. Corpus Preprocessing

它吸收当前工作区里这些能力：

- `document-intake-retrieval-workflow`
- `document-processing-and-index-maintenance`
- `Tools/10_Document_Processing/`
- `Tools/40_Retrieval/` 中与注册、建索引、验收相关的部分

它的目标不是“抽完文本就结束”，而是把一个 batch 送到真正 searchable 的状态。

### B. Corpus Retrieval

它吸收当前工作区里这些能力：

- `knowledge-base-search-and-curation`
- `Hybrid Retrieval Agent`
- `Source_Index/` 优先检索顺序
- 图扩展层的 gap-driven expansion 和 re-grounding 规则

它的目标不是“给一个泛泛答案”，而是给一个可以回溯到语料证据的答案。

## 这次整理后的结果

这份新方法论仓库就是按这个思路搭的：

- 不再把发布、定制、工作区治理混进对外分享主线
- 只保留最可复用的两大主流程：预处理、检索
- 保留参考流程里最重要的方法约束：searchable completion、index-first retrieval、图扩展层只做扩展层