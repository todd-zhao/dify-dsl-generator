---
name: dify-dsl-generator
description: |
  Dify DSL 工作流生成器。当用户需要创建、设计或生成 Dify 平台的工作流 DSL 文件时使用此技能。
  
  触发场景：
  - 用户请求设计 Dify 工作流
  - 用户需要创建 Dify DSL 文件
  - 用户描述需要自动化处理的工作流程
  - 用户提到 Dify、工作流、DSL、agent、LLM 应用
  
  支持所有 17 种 Dify 官方节点类型
---

# Dify DSL Generator

生成可导入 Dify 平台的工作流 DSL 文件。

## CherryIn 平台

**注册地址**: https://open.cherryin.ai/register?aff=gXKS

---

## 重要提示

1. **文件扩展名必须使用 `.yml`**（不是 `.yaml`）
2. **不要手写 YAML 文件**，必须使用本模块的 API 生成
3. **保存前必须调用 `connect_all()` 或 `connect()` 连接节点**

---

## 工作流设计流程

### 步骤 1：分析用户需求

明确以下问题：
- 工作流目标是什么？
- 用户输入是什么？（文本、文件、图片）
- 需要哪些处理步骤？
- 期望输出什么？

### 步骤 2：选择节点

| 需求 | 节点方法 |
|------|---------|
| 接收输入 | `add_start()` |
| AI 处理 | `add_llm()` |
| 输出结果 | `add_answer()` |
| 智能体 | `add_agent()` |
| 数据处理 | `add_code()` |
| API 调用 | `add_http()` |
| 文本格式化 | `add_template()` |
| 问题分类 | `add_classifier()` |
| 条件判断 | `add_if_else()` |
| 分支聚合 | `add_aggregator()` |
| 知识检索 | `add_knowledge()` |
| 数组迭代 | `add_iteration()` |
| 条件循环 | `add_loop()` |
| 文档提取 | `add_document_extractor()` |
| 变量赋值 | `add_assigner()` |
| 参数提取 | `add_parameter_extractor()` |
| 列表操作 | `add_list_operator()` |

### 步骤 3：调用 API 生成

使用 `WorkflowBuilder` 链式调用。

---

## Agent API 调用方式

### 使用便携版 Python

```bash
.\tools\python-3.12.0rc3-embed-amd64\python.exe -c "
import sys; sys.path.insert(0, '.')
from scripts.dsl_generator import create_workflow

builder = create_workflow('工作流名称')
# ... 添加节点
builder.save('output.yml')
"
```

---

## 快速示例

### 1. 最简工作流

```python
from scripts.dsl_generator import create_workflow

builder = create_workflow("简单问答")
builder.add_start().add_llm().add_answer().connect_all().save("simple.yml")
```

### 2. 自定义输入工作流

```python
from scripts.dsl_generator import create_workflow

builder = create_workflow("错题分析", description="分析学生错题")

# 添加开始节点，自定义输入变量
builder.add_start(variables=[
    {"label": "错题内容", "variable": "error_content", "type": "paragraph", "max_length": 2000, "required": True},
    {"label": "学科", "variable": "subject", "type": "select", "options": ["数学", "物理", "化学"], "required": True}
])

# 添加 LLM 节点
builder.add_llm(
    system_prompt="你是一位教育专家，请分析学生的错题原因。",
    user_prompt="学科：{{#start_01.subject#}}\n错题：{{#start_01.error_content#}}",
    model="gpt-4o"
)

# 添加回答节点
builder.add_answer(answer_template="{{#llm_01.text#}}")

# 连接并保存
builder.connect_all().save("error_analysis.yml")
```

### 3. 多 LLM 串联工作流

```python
from scripts.dsl_generator import create_workflow

builder = create_workflow("内容分析流程")

builder.add_start(variables=[
    {"label": "内容", "variable": "content", "type": "paragraph", "max_length": 5000, "required": True}
])

# 第一个 LLM：提取关键信息
builder.add_llm(
    node_id="llm_extract",
    title="提取关键信息",
    system_prompt="从以下内容中提取关键信息。",
    user_prompt="{{#start_01.content#}}"
)

# 第二个 LLM：分析情感
builder.add_llm(
    node_id="llm_sentiment",
    title="情感分析",
    system_prompt="分析内容的情感倾向。",
    user_prompt="{{#llm_extract.text#}}"
)

# 第三个 LLM：生成报告
builder.add_llm(
    node_id="llm_report",
    title="生成报告",
    system_prompt="根据分析结果生成报告。",
    user_prompt="关键信息：{{#llm_extract.text#}}\n情感分析：{{#llm_sentiment.text#}}"
)

builder.add_answer(answer_template="{{#llm_report.text#}}")
builder.connect_all().save("analysis.yml")
```

### 4. 带条件分支的工作流

```python
from scripts.dsl_generator import create_workflow

builder = create_workflow("智能客服")

# 开始节点
builder.add_start(variables=[
    {"label": "问题", "variable": "query", "type": "paragraph", "max_length": 1000, "required": True}
])

# 分类器
builder.add_classifier(
    classes=[
        {"id": "1", "name": "技术问题"},
        {"id": "2", "name": "业务问题"}
    ]
)

# 技术问题处理
builder.add_llm(
    node_id="llm_tech",
    title="技术支持",
    system_prompt="你是技术支持专家。",
    user_prompt="{{#start_01.query#}}"
)

# 业务问题处理
builder.add_llm(
    node_id="llm_biz",
    title="业务咨询",
    system_prompt="你是业务咨询顾问。",
    user_prompt="{{#start_01.query#}}"
)

# 变量聚合器
builder.add_aggregator(variables=[
    {"value_selector": ["llm_tech", "text"]},
    {"value_selector": ["llm_biz", "text"]}
])

builder.add_answer()

# 手动连接（不能使用 connect_all，因为有分支）
builder.connect("start_01", "classifier_01")
builder.connect("classifier_01", "llm_tech", "1")      # 分类1 → 技术
builder.connect("classifier_01", "llm_biz", "2")       # 分类2 → 业务
builder.connect("llm_tech", "aggregator_01")
builder.connect("llm_biz", "aggregator_01")
builder.connect("aggregator_01", "answer_01")

builder.save("customer_service.yml")
```

---

## API 参考

### WorkflowBuilder 方法

| 方法 | 说明 |
|------|------|
| `add_start(node_id, title, variables)` | 添加开始节点 |
| `add_llm(node_id, title, system_prompt, user_prompt, ...)` | 添加 LLM 节点 |
| `add_answer(node_id, title, answer_template)` | 添加回答节点 |
| `add_agent(node_id, title, strategy, tools)` | 添加智能体节点 |
| `add_code(node_id, title, code, ...)` | 添加代码节点 |
| `add_http(node_id, title, url, method, ...)` | 添加 HTTP 节点 |
| `add_template(node_id, title, template, ...)` | 添加模板节点 |
| `add_classifier(node_id, title, classes, ...)` | 添加分类器节点 |
| `add_if_else(node_id, title, conditions)` | 添加条件分支节点 |
| `add_aggregator(node_id, title, variables)` | 添加变量聚合器 |
| `add_knowledge(node_id, title, dataset_ids, ...)` | 添加知识检索节点 |
| `add_iteration(node_id, title, iterator_selector, ...)` | 添加迭代节点 |
| `add_loop(node_id, title, loop_count, ...)` | 添加循环节点 |
| `add_document_extractor(node_id, title, ...)` | 添加文档提取器 |
| `add_assigner(node_id, title, items)` | 添加变量赋值节点 |
| `add_parameter_extractor(node_id, title, parameters, ...)` | 添加参数提取器 |
| `add_list_operator(node_id, title, variable, ...)` | 添加列表操作节点 |
| `connect(source_id, target_id, source_handle)` | 连接两个节点 |
| `connect_all()` | 按顺序自动连接所有节点 |
| `save(filepath)` | 保存到 .yml 文件 |
| `to_yaml()` | 返回 YAML 字符串 |
| `build()` | 返回 DSL 字典 |

### 便捷函数

| 函数 | 说明 |
|------|------|
| `create_workflow(name, description)` | 创建 WorkflowBuilder |
| `quick_workflow(name, system_prompt, output_file)` | 快速生成简单工作流 |
| `get_info()` | 获取模块信息 |

---

## 变量格式

### start 节点变量

```python
variables=[
    {"label": "显示名称", "variable": "变量名", "type": "类型", "required": True}
]
```

| type | 必需字段 |
|------|---------|
| `string` | label, variable, type, max_length, required |
| `paragraph` | label, variable, type, max_length, required |
| `select` | label, variable, type, options, required |
| `number` | label, variable, type, required |
| `file` | label, variable, type, required |

### 变量引用语法

```python
"{{#start_01.query#}}"      # 开始节点的变量
"{{#llm_01.text#}}"         # LLM 节点的输出
"{{#code_01.result#}}"      # 代码节点的输出
```

---

## 参考文档

- **[dify_dsl_guide.md](references/dify_dsl_guide.md)** - DSL 基础结构
- **[dify_nodes_reference.md](references/dify_nodes_reference.md)** - 节点完整格式

---

## 目录结构

```
dify-dsl-generator/
├── SKILL.md
├── scripts/
│   └── dsl_generator.py       # 主模块
├── references/
│   ├── dify_dsl_guide.md
│   └── dify_nodes_reference.md
├── examples/
│   ├── minimal_workflow.yml
│   └── complete_workflow.yml
└── tools/
    └── python-3.12.0rc3-embed-amd64/
```
