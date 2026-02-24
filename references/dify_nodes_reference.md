# Dify 节点参考手册

本文档整理了 Dify 工作流中所有官方节点的完整格式，供创建 DSL 文件时参考。

---

## 目录

1. [Start 开始节点](#start-开始节点)
2. [LLM 大语言模型节点](#llm-大语言模型节点)
3. [Answer 直接回复节点](#answer-直接回复节点)
4. [Knowledge-Retrieval 知识检索节点](#knowledge-retrieval-知识检索节点)
5. [Agent 智能体节点](#agent-智能体节点)
6. [Question-Classifier 问题分类器节点](#question-classifier-问题分类器节点)
7. [If-Else 条件分支节点](#if-else-条件分支节点)
8. [Iteration 迭代节点](#iteration-迭代节点)
9. [Loop 循环节点](#loop-循环节点)
10. [Code 代码执行节点](#code-代码执行节点)
11. [Template-Transform 模板转换节点](#template-transform-模板转换节点)
12. [Variable-Aggregator 变量聚合器节点](#variable-aggregator-变量聚合器节点)
13. [Document-Extractor 文档提取器节点](#document-extractor-文档提取器节点)
14. [Assigner 变量赋值节点](#assigner-变量赋值节点)
15. [Parameter-Extractor 参数提取器节点](#parameter-extractor-参数提取器节点)
16. [HTTP-Request HTTP请求节点](#http-request-http请求节点)
17. [List-Operator 列表操作节点](#list-operator-列表操作节点)

---

## 通用字段说明

所有节点都必须包含以下基础字段：

```yaml
- data:                    # 节点数据配置
    type: <节点类型>        # 节点类型标识
    title: 节点标题         # 显示标题
    selected: false         # 选中状态
    # ... 节点特定配置
  height: 90               # 节点高度
  id: node_01              # 节点唯一ID
  position:
    x: 100
    y: 100
  positionAbsolute:        # 绝对位置（必须！）
    x: 100
    y: 100
  selected: false
  sourcePosition: right    # 源连接点位置
  targetPosition: left     # 目标连接点位置
  type: custom             # 必须是 custom
  width: 242               # 节点宽度
```

---

## Start 开始节点

工作流的入口节点，定义输入变量。

```yaml
- data:
    selected: false
    title: 用户输入
    type: start
    variables:              # 输入变量列表
    - label: 文本输入
      max_length: 1000
      required: true
      type: string          # string/paragraph/select/number/file
      variable: query
    - label: 段落输入
      max_length: 5000
      required: false
      type: paragraph
      variable: content
    - label: 下拉选择
      options:
      - 选项1
      - 选项2
      required: true
      type: select
      variable: choice
    - label: 文件上传
      max_length: 48
      required: false
      type: file
      variable: upload_file
  height: 72
  id: start_01
  position:
    x: 100
    y: 100
  positionAbsolute:
    x: 100
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

### 变量类型

| type | 说明 | 必需字段 |
|------|------|---------|
| `string` | 短文本 | label, max_length, required, variable |
| `paragraph` | 长文本 | label, max_length, required, variable |
| `select` | 下拉选择 | label, options, required, variable |
| `number` | 数字 | label, required, variable |
| `file` | 文件上传 | label, max_length, required, variable |

---

## LLM 大语言模型节点

调用大语言模型进行文本生成。

```yaml
- data:
    context:
      enabled: false
      variable_selector: []
    memory:                        # 记忆配置
      query_prompt_template: '{{#sys.query#}}

        {{#sys.files#}}'
      role_prefix:
        assistant: ''
        user: ''
      window:
        enabled: false
        size: 10
    model:
      completion_params:
        temperature: 0.7
      mode: chat                   # chat/complete
      name: gpt-4o                 # 模型名称
      provider: openai             # 提供商
    prompt_template:               # 提示词模板
    - id: system-001               # 必须有 id！
      role: system
      text: 你是一个有帮助的助手。
    - id: user-001
      role: user
      text: '{{#start_01.query#}}'
    selected: false
    title: LLM
    type: llm
    vision:                        # 视觉能力
      enabled: false
  height: 87
  id: llm_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

### 常用模型配置

```yaml
# OpenAI
model:
  completion_params:
    temperature: 0.7
  mode: chat
  name: gpt-4o
  provider: openai

# DeepSeek (通过插件)
model:
  completion_params:
    temperature: 0.7
  mode: chat
  name: deepseek-chat
  provider: langgenius/deepseek/deepseek

# 国内模型示例
model:
  completion_params:
    temperature: 0.7
  mode: chat
  name: qwen-max
  provider: tongyi
```

---

## Answer 直接回复节点

直接输出内容给用户。

```yaml
- data:
    answer: '{{#llm_01.text#}}'    # 输出内容，支持变量
    selected: false
    title: 直接回复
    type: answer
    variables: []                   # 额外变量
  height: 102
  id: answer_01
  position:
    x: 700
    y: 100
  positionAbsolute:
    x: 700
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

---

## Knowledge-Retrieval 知识检索节点

从知识库中检索相关内容。

```yaml
- data:
    dataset_ids:                    # 知识库ID列表
    - kb_123456
    multiple_retrieval_config:      # 多路检索配置
      reranking_enable: false
      top_k: 4
    query_variable_selector:        # 查询变量
    - start_01
    - query
    retrieval_mode: multiple        # single/multiple
    selected: false
    title: 知识检索
    type: knowledge-retrieval
  height: 51
  id: knowledge_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

---

## Agent 智能体节点

自主规划和执行任务的智能体。

```yaml
- data:
    selected: false
    title: Agent
    tool_node_version: '2'          # 工具节点版本
    type: agent
    # 可选：添加策略配置
    strategy: function-call         # function-call/react
    tools: []                       # 工具列表
  height: 79
  id: agent_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

---

## Question-Classifier 问题分类器节点

对用户问题进行分类。

```yaml
- data:
    classes:                        # 分类类别
    - id: '1'
      name: 技术问题
    - id: '2'
      name: 业务问题
    - id: '3'
      name: 其他问题
    instructions: ''                # 分类指令
    model:
      completion_params:
        temperature: 0.7
      mode: chat
      name: gpt-4o
      provider: openai
    query_variable_selector:        # 查询变量
    - start_01
    - query
    selected: false
    title: 问题分类器
    type: question-classifier
    vision:
      enabled: false
  height: 137
  id: classifier_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

### 分类器输出

分类器会有多个输出端口，每个类别对应一个 `sourceHandle`：
- `sourceHandle: '1'` → 类别1的输出
- `sourceHandle: '2'` → 类别2的输出
- 以此类推

---

## If-Else 条件分支节点

根据条件进行分支判断。

```yaml
- data:
    cases:                          # 条件分支
    - case_id: 'true'
      conditions:
      - comparison_operator: '='    # 比较运算符
        id: condition_1
        value: 'yes'
        variable_selector:
        - start_01
        - choice
      id: 'true'
      logical_operator: and         # and/or
    selected: false
    title: 条件分支
    type: if-else
  height: 99
  id: ifelse_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

### 比较运算符

| 运算符 | 说明 | 适用类型 |
|--------|------|---------|
| `=` | 等于 | 所有 |
| `!=` | 不等于 | 所有 |
| `>` | 大于 | 数字 |
| `<` | 小于 | 数字 |
| `>=` | 大于等于 | 数字 |
| `<=` | 小于等于 | 数字 |
| `contains` | 包含 | 字符串/数组 |
| `not contains` | 不包含 | 字符串/数组 |
| `is empty` | 为空 | 所有 |
| `is not empty` | 不为空 | 所有 |
| `starts with` | 开头是 | 字符串 |
| `ends with` | 结尾是 | 字符串 |

### 条件分支输出

- `sourceHandle: 'true'` → 条件为真的输出
- `sourceHandle: 'false'` → 条件为假的输出

---

## Iteration 迭代节点

对数组进行迭代处理。

```yaml
- data:
    error_handle_mode: terminated   # terminated/continue
    flatten_output: true            # 扁平化输出
    height: 175
    is_parallel: false              # 是否并行
    iterator_selector:              # 迭代的数组变量
    - start_01
    - items
    output_selector:                # 输出变量
    - iteration_item_01
    - result
    parallel_nums: 10               # 并行数量
    selected: false
    start_node_id: iteration_01start
    title: 迭代
    type: iteration
    width: 386
  height: 175
  id: iteration_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 386
  zIndex: 1
```

### 迭代开始节点（内部）

迭代节点内部包含一个自动的开始节点：

```yaml
- data:
    desc: ''
    isInIteration: true
    selected: false
    title: ''
    type: iteration-start
  draggable: false
  height: 48
  id: iteration_01start
  parentId: iteration_01            # 父节点ID
  position:
    x: 24
    y: 68
  positionAbsolute:
    x: 424
    y: 168
  selectable: false
  sourcePosition: right
  targetPosition: left
  type: custom-iteration-start
  width: 44
  zIndex: 1002
```

### 迭代内部节点

迭代内部的节点需要额外字段：

```yaml
- data:
    # ... 普通节点配置
    isInIteration: true
    isInLoop: false
    iteration_id: iteration_01      # 所属迭代节点ID
  # ...
  parentId: iteration_01            # 父节点ID
  zIndex: 1002
```

### 迭代边

迭代内部的边需要额外字段：

```yaml
- data:
    isInIteration: true
    isInLoop: false
    iteration_id: iteration_01
    sourceType: iteration-start
    targetType: llm
  # ... 其他边字段
```

---

## Loop 循环节点

条件循环执行。

```yaml
- data:
    break_conditions:               # 退出条件
    - comparison_operator: '='
      value: 'done'
      variable_selector:
      - loop_item_01
      - status
    height: 175
    logical_operator: and           # 条件逻辑
    loop_count: 10                  # 最大循环次数
    selected: false
    start_node_id: loop_01start
    title: 循环
    type: loop
    width: 386
  height: 175
  id: loop_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 386
  zIndex: 1
```

### 循环开始节点（内部）

```yaml
- data:
    desc: ''
    isInLoop: true
    selected: false
    title: ''
    type: loop-start
  draggable: false
  height: 48
  id: loop_01start
  parentId: loop_01
  position:
    x: 24
    y: 68
  positionAbsolute:
    x: 424
    y: 168
  selectable: false
  sourcePosition: right
  targetPosition: left
  type: custom-loop-start
  width: 44
  zIndex: 1002
```

### 循环内部节点

```yaml
- data:
    # ... 普通节点配置
    isInIteration: false
    isInLoop: true
    loop_id: loop_01
  # ...
  parentId: loop_01
  zIndex: 1002
```

---

## Code 代码执行节点

执行 Python/JavaScript 代码。

```yaml
- data:
    code: |
      def main(arg1: str, arg2: str) -> dict:
          return {
              "result": arg1 + arg2,
          }
    code_language: python3          # python3/javascript
    outputs:                        # 输出定义
      result:
        children: null
        type: string                # string/number/object/array
    selected: false
    title: 代码执行
    type: code
    variables:                      # 输入变量
    - value_selector:
      - start_01
      - query
      variable: arg1
    - value_selector:
      - start_01
      - content
      variable: arg2
  height: 51
  id: code_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

### 代码模板

**Python:**
```python
def main(arg1: str, arg2: str) -> dict:
    return {
        "result": arg1 + arg2,
        "count": len(arg1),
    }
```

**JavaScript:**
```javascript
function main(arg1, arg2) {
    return {
        result: arg1 + arg2,
        count: arg1.length
    };
}
```

---

## Template-Transform 模板转换节点

使用模板语法转换文本。

```yaml
- data:
    selected: false
    template: |
      # 标题
      用户输入：{{ arg1 }}
      
      处理结果：
      {{#code_01.result#}}
    title: 模板转换
    type: template-transform
    variables:
    - value_selector:
      - start_01
      - query
      variable: arg1
  height: 51
  id: template_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

---

## Variable-Aggregator 变量聚合器节点

聚合多个分支的变量输出。

```yaml
- data:
    output_type: any                # any/string/number/object/array
    selected: false
    title: 变量聚合器
    type: variable-aggregator
    variables:
    - value_selector:
      - branch_01
      - output
    - value_selector:
      - branch_02
      - output
  height: 105
  id: aggregator_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

---

## Document-Extractor 文档提取器节点

从文档中提取文本内容。

```yaml
- data:
    is_array_file: false            # 是否数组文件
    selected: false
    title: 文档提取器
    type: document-extractor
    variable_selector:              # 文件变量
    - start_01
    - upload_file
  height: 51
  id: extractor_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

---

## Assigner 变量赋值节点

对变量进行赋值操作。

```yaml
- data:
    items:                          # 赋值项列表
    - variable_selector:
      - sys
      - query
      value: '{{#llm_01.text#}}'
      value_type: string
    - variable_selector:
      - start_01
      - count
      value: '0'
      value_type: number
    selected: false
    title: 变量赋值
    type: assigner
    version: '2'
  height: 83
  id: assigner_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

---

## Parameter-Extractor 参数提取器节点

使用 LLM 从文本中提取结构化参数。

```yaml
- data:
    model:
      completion_params:
        temperature: 0.7
      mode: chat
      name: gpt-4o
      provider: openai
    parameters:                     # 要提取的参数
    - name: name
      type: string
      description: 用户姓名
      required: true
    - name: age
      type: number
      description: 用户年龄
      required: false
    query:                          # 查询变量
    - start_01
    - query
    reasoning_mode: prompt          # prompt/function-call
    selected: false
    title: 参数提取器
    type: parameter-extractor
    vision:
      enabled: false
  height: 87
  id: extractor_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

---

## HTTP-Request HTTP请求节点

发送 HTTP 请求。

```yaml
- data:
    authorization:                  # 认证配置
      config: null
      type: no-auth                 # no-auth/api-key/oauth
    body:                           # 请求体
      data: []
      type: none                    # none/form-data/x-www-form-urlencoded/raw/json
    headers: |-
      Content-Type: application/json
      Authorization: Bearer YOUR_TOKEN
    method: post                    # get/post/put/delete/patch
    params: ''                      # URL参数
    retry_config:                   # 重试配置
      max_retries: 3
      retry_enabled: true
      retry_interval: 100
    selected: false
    ssl_verify: true                # SSL验证
    timeout:                        # 超时配置
      max_connect_timeout: 0
      max_read_timeout: 0
      max_write_timeout: 0
    title: HTTP 请求
    type: http-request
    url: https://api.example.com/endpoint
    variables:                      # 变量替换
    - value_selector:
      - start_01
      - query
      variable: query
  height: 81
  id: http_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

### 请求体格式

**JSON:**
```yaml
body:
  data: []
  type: raw
  value: |
    {
      "query": "{{#start_01.query#}}",
      "limit": 10
    }
```

**Form-Data:**
```yaml
body:
  type: form-data
  data:
  - key: file
    type: file
    value_selector:
    - start_01
    - upload_file
  - key: name
    type: text
    value: test
```

---

## List-Operator 列表操作节点

对数组进行过滤、排序、提取等操作。

```yaml
- data:
    extract_by:                     # 提取配置
      enabled: true
      serial: '1'                   # 提取第几个元素
    filter_by:                      # 过滤条件
      conditions:
      - comparison_operator: '!='
        key: status
        value: deleted
      enabled: true
    limit:                          # 限制数量
      enabled: true
      size: 10
    order_by:                       # 排序
      enabled: true
      key: created_at
      value: desc                   # asc/desc
    selected: false
    title: 列表操作
    type: list-operator
    variable:                       # 输入数组
    - http_01
    - body
    - data
  height: 51
  id: list_01
  position:
    x: 400
    y: 100
  positionAbsolute:
    x: 400
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

---

## 边(Edge)格式参考

### 基本边格式

```yaml
- data:
    isInIteration: false
    isInLoop: false
    sourceType: start               # 源节点类型
    targetType: llm                 # 目标节点类型
  id: start-01-source-llm-01-target
  selected: false
  source: start_01
  sourceHandle: source
  target: llm_01
  targetHandle: target
  type: custom
  zIndex: 0
```

### 条件分支边

```yaml
- data:
    isInIteration: false
    isInLoop: false
    sourceType: if-else
    targetType: llm
  id: ifelse-01-true-llm-01-target
  source: ifelse_01
  sourceHandle: 'true'              # true/false 分支
  target: llm_01
  targetHandle: target
  type: custom
  zIndex: 0
```

### 分类器边

```yaml
- data:
    isInIteration: false
    isInLoop: false
    sourceType: question-classifier
    targetType: llm
  id: classifier-01-1-llm-01-target
  source: classifier_01
  sourceHandle: '1'                 # 分类ID
  target: llm_01
  targetHandle: target
  type: custom
  zIndex: 0
```

### 迭代/循环内部边

```yaml
- data:
    isInIteration: true
    isInLoop: false
    iteration_id: iteration_01      # 所属迭代节点
    sourceType: iteration-start
    targetType: llm
  id: iteration-01start-llm-02-target
  source: iteration_01start
  sourceHandle: source
  target: llm_02
  targetHandle: target
  type: custom
  zIndex: 1002
```

---

## 节点类型对照表

| 类型 | sourceType/targetType | 说明 |
|------|----------------------|------|
| start | `start` | 开始节点 |
| llm | `llm` | 大语言模型 |
| answer | `answer` | 直接回复 |
| knowledge-retrieval | `knowledge-retrieval` | 知识检索 |
| agent | `agent` | 智能体 |
| question-classifier | `question-classifier` | 问题分类器 |
| if-else | `if-else` | 条件分支 |
| iteration | `iteration` | 迭代 |
| iteration-start | `iteration-start` | 迭代开始(内部) |
| loop | `loop` | 循环 |
| loop-start | `loop-start` | 循环开始(内部) |
| code | `code` | 代码执行 |
| template-transform | `template-transform` | 模板转换 |
| variable-aggregator | `variable-aggregator` | 变量聚合器 |
| document-extractor | `document-extractor` | 文档提取器 |
| assigner | `assigner` | 变量赋值 |
| parameter-extractor | `parameter-extractor` | 参数提取器 |
| http-request | `http-request` | HTTP请求 |
| list-operator | `list-operator` | 列表操作 |
