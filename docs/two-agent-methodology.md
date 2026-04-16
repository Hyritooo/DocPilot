# 两 agent 方法论

这份方法论的目标是，把当前工作区已经形成的流程压缩成一个别人拿到就能复用的最小闭环。

闭环只有两段：

1. 先把文档做成可检索语料
2. 再让 agent 按证据链去检索和组织答案

## 方法论总览

```mermaid
flowchart TD
    A[新文档进入 Database/00_To_Process 或指定项目文件夹] --> B[Corpus Preprocessing]
    B --> C[分类到长期目录]
    C --> D[抽取 txt json assets]
    D --> E[注册 document index]
    E --> F[重建 chunk index]
    F --> G[run intake acceptance]
    G --> H[形成 searchable corpus]
    H --> I[Corpus Retrieval]
    I --> J[document index 定位候选文档]
    J --> K[chunk index 抓取代表性证据]
    K --> L{baseline 是否足够}
    L -- 是 --> M[输出证据化答案]
    L -- 否 --> N[图扩展或其他图层]
    N --> O[re-ground 到 chunk 或 extracted text]
    O --> P[输出 baseline 与 expanded findings]
```

## 为什么一定要分成两个 agent

### 预处理和检索的完成条件不同

预处理的完成条件是“语料进入检索层”；检索的完成条件是“答案回到证据层”。如果让同一个 agent 同时承担两件事，最常见的问题就是：

- 预处理只做了 extraction 就误报完成
- 检索没走索引层就直接读原始文件
- workflow 边界不清，导致方法不可复制

### 两类 agent 的思考方式不同

- 预处理 agent 关注的是目录、格式、输出、索引、验收
- 检索 agent 关注的是范围、证据、对比、缺口、可信度

所以这两个角色最好拆开，不要混写。

## Agent A: Corpus Preprocessing

### 目标

把一批新文档从“原始文件”推进到“可被检索 agent 使用”的状态。

### 输入

- 一个新 batch
- 一个已知目标文件夹
- 或一个已经抽取过但没有进入检索层的旧 batch

### 标准步骤

1. 判断 intake mode

- triage only
- extraction only
- searchable intake
- repair existing batch

2. 分类并放入长期结构

- `Database/10_Product_Documents/`
- `Database/20_Field_Cases/`
- `Database/30_Training_Materials/`
- `Database/40_Standards/`

3. 运行预处理

- 生成 `txt/json/assets`
- 保持抽取层与原始文件的 traceability

4. 检查抽取结果

- 文本是否存在
- JSON 是否存在
- 资产目录是否存在

5. 注册文档索引

- 更新 `database_document_index.csv`
- 保证 `path_raw`、`path_txt`、`path_json` 可回溯

6. 重建 chunk 索引

- 让新文档真正进入 `database_chunk_index.jsonl`

7. 运行 searchable acceptance

- 这是方法论里最关键的一步
- 没经过 acceptance，不应该说“已经可检索”

### 完成标准

除非用户明确要求 extraction-only，否则默认完成标准必须是：

1. 原始文档归位
2. 抽取层齐全
3. document index 已注册
4. chunk index 已刷新
5. acceptance 已验证

## Agent B: Corpus Retrieval

### 目标

从已索引的语料里构造证据化答案，而不是做一个“看起来像正确”的泛化回答。

### 输入

- 一个明确的问题
- 一个明确范围或产品族
- 或一个需要对比的文档集合 / 案例集合

### 标准步骤

1. 定义问题类型

- 定义解释
- 证据查找
- 交叉比较
- 可复用整理

2. 确定语料范围

- 先缩小到最小相关子树
- 不要无边界搜索全库

3. 按索引优先顺序检索

1. `database_document_index.csv`
2. `database_chunk_index.jsonl`
3. extracted `txt/json`
4. raw source files

4. 形成 baseline

- baseline 必须能独立成立
- 不应该把图扩展推断混进去

5. 判断是否需要扩展

只有在 baseline 仍有明确缺口时才启用图扩展或类似图层：

- 问题跨多个文档族
- 需要系统级拓扑连接
- 需要更广的 field aggregation

6. 扩展后重新落回语料

- 图上候选只能作为 lead
- 真正进入答案前，必须回到 chunk 或 extracted text 做 re-grounding

7. 组织输出

- baseline answer
- expanded findings
- remaining gaps or risks

### 完成标准

一个检索任务完成，不是因为“agent 写完回答了”，而是因为：

1. 证据层真的被读过
2. 答案和证据被分开组织
3. 缺口和不确定性被显式写出
4. 如果用了图扩展，图层内容已经被 re-grounded

## 这套方法和当前工作区完全一致的地方

### 一致点 1: searchable intake 不是可选项，而是默认目标

当前工作区的 skill 已经把 searchable completion 作为默认期望，这里原样保留。

### 一致点 2: index-first retrieval 是硬规则

当前工作区的检索规则明确要求先看 `Source_Index/`，这里原样保留。

### 一致点 3: 图扩展层是扩展层，不是真相层

参考流程里的 Hybrid Retrieval Agent 已经把图扩展层定位为 gap-driven expansion，这里原样保留。

## 真正准备发布到 GitHub 时的建议边界

为了让别人拿到就能用，后续发布时建议至少包含：

- `.github/agents/`
- `.github/instructions/`
- `Tools/10_Document_Processing/`
- `Tools/40_Retrieval/`
- `Tools/python_shared/`
- `requirements.txt`
- 一个空的 `Database/` 和 `Source_Index/` 目录骨架

当前这个草稿阶段先不把整个工具链复制进来，而是先把方法、边界和 agent 角色压清楚，便于你评审。