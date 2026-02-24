# Dify DSL 构建指南

本文档记录了正确的 Dify DSL 文件格式，供创建工作流时参考。

## 文件结构

### 根节点顺序（重要！）

```yaml
app:          # 第一：应用配置
kind: app     # 第二：类型标识
version: 0.5.0  # 第三：版本号
workflow:     # 第四：工作流配置
```

**错误顺序会导致导入失败！**

### 完整结构示例

```yaml
app:
  description: 应用描述
  icon: 💬
  icon_background: '#2563EB'
  mode: workflow
  name: 应用名称
  use_icon_as_answer_icon: false
kind: app
version: 0.5.0
workflow:
  conversation_variables: []
  environment_variables: []
  features:
    file_upload:
      enabled: false
    opening_statement: ''
    retriever_resource:
      enabled: false
    sensitive_word_avoidance:
      enabled: false
    speech_to_text:
      enabled: false
    suggested_questions: []
    suggested_questions_after_answer:
      enabled: false
    text_to_speech:
      enabled: false
  graph:
    edges: []
    nodes: []
  viewport:
    x: 0
    y: 0
    zoom: 1
  rag_pipeline_variables: []
```

---

## 节点格式 (nodes)

### 通用节点字段

每个节点**必须**包含以下字段：

```yaml
- data:           # 节点数据
    type: start   # 节点类型
    title: 开始
    selected: false
    # ... 其他特定字段
  height: 90      # 节点高度
  id: start_01    # 节点ID（建议用 _01 后缀）
  position:
    x: 100
    y: 100
  positionAbsolute:  # 必须有！
    x: 100
    y: 100
  selected: false
  sourcePosition: right   # 必须有！
  targetPosition: left    # 必须有！
  type: custom            # 必须是 custom！
  width: 242
```

### Start 节点

```yaml
- data:
    selected: false
    title: 开始
    type: start
    variables:
    - label: 用户问题
      max_length: 1000
      required: true
      type: string
      variable: query
  height: 90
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

### LLM 节点

```yaml
- data:
    context:
      enabled: false
      variable_selector: []
    model:
      completion_params:
        temperature: 0.7
      mode: chat
      name: gpt-4o
      provider: openai
    prompt_template:
    - id: system-001        # 必须有 id！
      role: system
      text: 你是一个有帮助的助手。
    - id: user-001          # 必须有 id！
      role: user
      text: '{{#start_01.query#}}'
    selected: false
    title: AI 回复
    type: llm
    vision:
      enabled: false
  height: 98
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

### Answer 节点

```yaml
- data:
    answer: '{{#llm_01.text#}}'
    selected: false
    title: 回答
    type: answer
    variables: []
  height: 107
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

### End 节点

```yaml
- data:
    outputs: []
    selected: false
    title: 结束
    type: end
  height: 90
  id: end_01
  position:
    x: 1000
    y: 100
  positionAbsolute:
    x: 1000
    y: 100
  selected: false
  sourcePosition: right
  targetPosition: left
  type: custom
  width: 242
```

---

## 边格式 (edges)

每条边**必须**包含以下字段：

```yaml
- data:
    isInIteration: false
    isInLoop: false
    sourceType: start     # 源节点类型
    targetType: llm       # 目标节点类型
  id: start-01-source-llm-01-target  # 唯一ID
  selected: false
  source: start_01        # 源节点ID
  sourceHandle: source    # 固定值
  target: llm_01          # 目标节点ID
  targetHandle: target    # 固定值
  type: custom            # 必须是 custom！
  zIndex: 0
```

### sourceType/targetType 可选值

| 节点类型 | sourceType/targetType 值 |
|---------|-------------------------|
| 开始 | `start` |
| LLM | `llm` |
| 回答 | `answer` |
| 结束 | `end` |
| HTTP请求 | `http-request` |
| 代码 | `code` |
| 工具 | `tool` |

---

## 变量引用语法

```yaml
# 引用节点输出
{{#node_id.field#}}

# 常用示例
{{#start_01.query#}}      # 开始节点的输入变量
{{#llm_01.text#}}         # LLM 节点的输出文本
{{#sys.query#}}           # 系统查询变量
```

---

## 常见错误

### 1. 根节点顺序错误
```yaml
# 错误 ❌
version: 0.5.0
kind: app
app:
  name: xxx

# 正确 ✅
app:
  name: xxx
kind: app
version: 0.5.0
```

### 2. 节点缺少必要字段
```yaml
# 错误 ❌
- id: llm_01
  data:
    type: llm
  position:
    x: 100
    y: 100

# 正确 ✅
- id: llm_01
  data:
    type: llm
    # ...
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
  height: 98
```

### 3. 边缺少 data 字段
```yaml
# 错误 ❌
- id: edge_0
  source: start_01
  target: llm_01
  sourceHandle: source
  targetHandle: target

# 正确 ✅
- data:
    isInIteration: false
    isInLoop: false
    sourceType: start
    targetType: llm
  id: edge_0
  selected: false
  source: start_01
  sourceHandle: source
  target: llm_01
  targetHandle: target
  type: custom
  zIndex: 0
```

### 4. LLM prompt_template 缺少 id
```yaml
# 错误 ❌
prompt_template:
- role: system
  text: xxx
- role: user
  text: xxx

# 正确 ✅
prompt_template:
- id: system-001
  role: system
  text: xxx
- id: user-001
  role: user
  text: xxx
```

---

## 快速模板

### 最小工作流（开始 → LLM → 回答 → 结束）

```yaml
app:
  description: 基础问答助手
  icon: 💬
  icon_background: '#2563EB'
  mode: workflow
  name: 基础助手
  use_icon_as_answer_icon: false
kind: app
version: 0.5.0
workflow:
  conversation_variables: []
  environment_variables: []
  features:
    file_upload:
      enabled: false
    opening_statement: ''
    retriever_resource:
      enabled: false
    sensitive_word_avoidance:
      enabled: false
    speech_to_text:
      enabled: false
    suggested_questions: []
    suggested_questions_after_answer:
      enabled: false
    text_to_speech:
      enabled: false
  graph:
    edges:
    - data:
        isInIteration: false
        isInLoop: false
        sourceType: start
        targetType: llm
      id: start-01-source-llm-01-target
      selected: false
      source: start_01
      sourceHandle: source
      target: llm_01
      targetHandle: target
      type: custom
      zIndex: 0
    - data:
        isInIteration: false
        isInLoop: false
        sourceType: llm
        targetType: answer
      id: llm-01-source-answer-01-target
      selected: false
      source: llm_01
      sourceHandle: source
      target: answer_01
      targetHandle: target
      type: custom
      zIndex: 0
    - data:
        isInIteration: false
        isInLoop: false
        sourceType: answer
        targetType: end
      id: answer-01-source-end-01-target
      selected: false
      source: answer_01
      sourceHandle: source
      target: end_01
      targetHandle: target
      type: custom
      zIndex: 0
    nodes:
    - data:
        selected: false
        title: 开始
        type: start
        variables:
        - label: 用户问题
          max_length: 1000
          required: true
          type: string
          variable: query
      height: 90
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
    - data:
        context:
          enabled: false
          variable_selector: []
        model:
          completion_params:
            temperature: 0.7
          mode: chat
          name: gpt-4o
          provider: openai
        prompt_template:
        - id: system-001
          role: system
          text: 你是一个有帮助的助手。
        - id: user-001
          role: user
          text: '{{#start_01.query#}}'
        selected: false
        title: AI 回复
        type: llm
        vision:
          enabled: false
      height: 98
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
    - data:
        answer: '{{#llm_01.text#}}'
        selected: false
        title: 回答
        type: answer
        variables: []
      height: 107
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
    - data:
        outputs: []
        selected: false
        title: 结束
        type: end
      height: 90
      id: end_01
      position:
        x: 1000
        y: 100
      positionAbsolute:
        x: 1000
        y: 100
      selected: false
      sourcePosition: right
      targetPosition: left
      type: custom
      width: 242
  viewport:
    x: 0
    y: 0
    zoom: 1
  rag_pipeline_variables: []
```

---

## 检查清单

创建 DSL 文件时，请确认：

- [ ] 根节点顺序正确：app → kind → version → workflow
- [ ] workflow 包含 features 配置
- [ ] workflow 包含 viewport 配置
- [ ] 每个节点包含 `type: custom`
- [ ] 每个节点包含 `positionAbsolute`
- [ ] 每个节点包含 `sourcePosition: right`
- [ ] 每个节点包含 `targetPosition: left`
- [ ] 每条边包含完整的 `data` 字段
- [ ] 每条边包含 `type: custom` 和 `zIndex: 0`
- [ ] LLM 节点的 prompt_template 中每个 item 有 `id`
