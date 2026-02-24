#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dify DSL Generator Module
封装 DSL 生成功能，提供简单的函数接口供 Agent 调用

CherryIn 平台注册: https://open.cherryin.ai/register?aff=gXKS

使用方法:
    from dsl_generator import WorkflowBuilder
    
    # 链式构建工作流
    builder = WorkflowBuilder("我的工作流")
    builder.add_start(variables=[...]) \
           .add_llm(system_prompt="...") \
           .add_answer() \
           .connect_all() \
           .save("output.yml")
"""

import os
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional, Union

# 修复 Windows 控制台编码问题
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except (AttributeError, LookupError):
        pass

# 尝试导入 yaml
try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

# CherryIn 平台信息
CHERRYIN_REGISTER_URL = "https://open.cherryin.ai/register?aff=gXKS"


# ============================================================================
# 核心类：WorkflowBuilder - Agent 主要使用的接口
# ============================================================================

class WorkflowBuilder:
    """
    工作流构建器 - Agent 调用的主要接口
    
    使用链式调用构建工作流：
    
    builder = WorkflowBuilder("工作流名称")
    builder.add_start(...).add_llm(...).add_answer(...).connect_all().save("output.yml")
    """
    
    def __init__(
        self,
        name: str = "工作流",
        description: str = "",
        icon: str = "💬",
        icon_background: str = "#2563EB",
        mode: str = "workflow"
    ):
        """
        初始化工作流构建器
        
        Args:
            name: 工作流名称
            description: 描述
            icon: 图标 (emoji)
            icon_background: 背景色
            mode: 模式 (workflow/advanced-chat)
        """
        self._name = name
        self._description = description
        self._icon = icon
        self._icon_background = icon_background
        self._mode = mode
        
        self._nodes: List[Dict] = []
        self._edges: List[Dict] = []
        self._node_order: List[str] = []  # 节点顺序，用于自动连接
        self._x_position = 100
        self._node_counter: Dict[str, int] = {}
        self._prompt_id = datetime.now().strftime("%Y%m%d%H%M%S")
    
    # ==================== 节点添加方法 ====================
    
    def add_start(
        self,
        node_id: str = "start_01",
        title: str = "开始",
        variables: Optional[List[Dict]] = None
    ) -> "WorkflowBuilder":
        """
        添加开始节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            variables: 变量列表，格式：
                [{"label": "输入", "variable": "query", "type": "string", "max_length": 1000, "required": True}]
        
        Returns:
            self (支持链式调用)
        """
        if variables is None:
            variables = [{"label": "用户输入", "variable": "query", "type": "string", "max_length": 1000, "required": True}]
        
        position = self._get_next_position()
        node = {
            "data": {"selected": False, "title": title, "type": "start", "variables": variables},
            "height": 90, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_llm(
        self,
        node_id: str = None,
        title: str = "LLM",
        system_prompt: str = "你是一个有帮助的助手。",
        user_prompt: str = "{{#start_01.query#}}",
        model: str = "gpt-4o",
        provider: str = "openai",
        temperature: float = 0.7,
        vision_enabled: bool = False,
        memory_enabled: bool = False
    ) -> "WorkflowBuilder":
        """
        添加 LLM 节点
        
        Args:
            node_id: 节点 ID (默认自动生成)
            title: 标题
            system_prompt: 系统提示词
            user_prompt: 用户提示词模板
            model: 模型名称
            provider: 提供商
            temperature: 温度
            vision_enabled: 启用视觉
            memory_enabled: 启用记忆
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("llm")
        
        position = self._get_next_position()
        
        node = {
            "data": {
                "context": {"enabled": False, "variable_selector": []},
                "model": {
                    "completion_params": {"temperature": temperature},
                    "mode": "chat", "name": model, "provider": provider
                },
                "prompt_template": [
                    {"id": f"system-{self._prompt_id}", "role": "system", "text": system_prompt},
                    {"id": f"user-{self._prompt_id}", "role": "user", "text": user_prompt}
                ],
                "selected": False, "title": title, "type": "llm",
                "vision": {"enabled": vision_enabled}
            },
            "height": 98, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        
        if memory_enabled:
            node["data"]["memory"] = {
                "query_prompt_template": "{{#sys.query#}}",
                "role_prefix": {"assistant": "", "user": ""},
                "window": {"enabled": True, "size": 5}
            }
        
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_answer(
        self,
        node_id: str = None,
        title: str = "回答",
        answer_template: str = "{{#llm_01.text#}}"
    ) -> "WorkflowBuilder":
        """
        添加回答节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            answer_template: 回答模板
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("answer")
        
        position = self._get_next_position()
        node = {
            "data": {"answer": answer_template, "selected": False, "title": title, "type": "answer", "variables": []},
            "height": 107, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_code(
        self,
        node_id: str = None,
        title: str = "代码执行",
        code: str = "",
        language: str = "python3",
        inputs: Optional[List[Dict]] = None,
        outputs: Optional[Dict] = None
    ) -> "WorkflowBuilder":
        """
        添加代码执行节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            code: 代码内容
            language: 语言 (python3/javascript)
            inputs: 输入变量
            outputs: 输出定义
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("code")
        
        position = self._get_next_position()
        default_code = '''def main(arg1: str) -> dict:
    return {"result": arg1}
'''
        node = {
            "data": {
                "code": code or default_code,
                "code_language": language,
                "outputs": outputs or {"result": {"children": None, "type": "string"}},
                "selected": False, "title": title, "type": "code",
                "variables": inputs or []
            },
            "height": 51, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_http(
        self,
        node_id: str = None,
        title: str = "HTTP请求",
        url: str = "",
        method: str = "get",
        headers: str = "",
        body: Optional[Dict] = None
    ) -> "WorkflowBuilder":
        """
        添加 HTTP 请求节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            url: 请求 URL
            method: 请求方法
            headers: 请求头
            body: 请求体
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("http")
        
        position = self._get_next_position()
        node = {
            "data": {
                "authorization": {"config": None, "type": "no-auth"},
                "body": body or {"data": [], "type": "none"},
                "headers": headers, "method": method, "params": "",
                "retry_config": {"max_retries": 3, "retry_enabled": True, "retry_interval": 100},
                "selected": False, "ssl_verify": True,
                "timeout": {"max_connect_timeout": 0, "max_read_timeout": 0, "max_write_timeout": 0},
                "title": title, "type": "http-request", "url": url, "variables": []
            },
            "height": 81, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_template(
        self,
        node_id: str = None,
        title: str = "模板转换",
        template: str = "{{ arg1 }}",
        variables: Optional[List[Dict]] = None
    ) -> "WorkflowBuilder":
        """
        添加模板转换节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            template: 模板内容
            variables: 变量列表
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("template")
        
        position = self._get_next_position()
        node = {
            "data": {
                "selected": False, "template": template, "title": title,
                "type": "template-transform", "variables": variables or []
            },
            "height": 51, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_classifier(
        self,
        node_id: str = None,
        title: str = "问题分类器",
        classes: Optional[List[Dict]] = None,
        model: str = "gpt-4o",
        provider: str = "openai",
        query_variable: Optional[List[str]] = None
    ) -> "WorkflowBuilder":
        """
        添加问题分类器节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            classes: 分类列表 [{"id": "1", "name": "分类名"}, ...]
            model: 模型名称
            provider: 提供商
            query_variable: 查询变量选择器
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("classifier")
        
        position = self._get_next_position()
        if classes is None:
            classes = [{"id": "1", "name": "分类1"}, {"id": "2", "name": "分类2"}]
        
        node = {
            "data": {
                "classes": classes,
                "instructions": "",
                "model": {
                    "completion_params": {"temperature": 0.7},
                    "mode": "chat", "name": model, "provider": provider
                },
                "query_variable_selector": query_variable or ["start_01", "query"],
                "selected": False, "title": title, "type": "question-classifier",
                "vision": {"enabled": False}
            },
            "height": 137, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_if_else(
        self,
        node_id: str = None,
        title: str = "条件分支",
        conditions: Optional[List[Dict]] = None
    ) -> "WorkflowBuilder":
        """
        添加条件分支节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            conditions: 条件列表
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("ifelse")
        
        position = self._get_next_position()
        node = {
            "data": {
                "cases": [{"case_id": "true", "conditions": conditions or [], "id": "true", "logical_operator": "and"}],
                "selected": False, "title": title, "type": "if-else"
            },
            "height": 99, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_aggregator(
        self,
        node_id: str = None,
        title: str = "变量聚合器",
        variables: Optional[List[Dict]] = None,
        output_type: str = "any"
    ) -> "WorkflowBuilder":
        """
        添加变量聚合器节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            variables: 变量列表 [{"value_selector": ["node_id", "field"]}, ...]
            output_type: 输出类型
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("aggregator")
        
        position = self._get_next_position()
        node = {
            "data": {
                "output_type": output_type,
                "selected": False, "title": title, "type": "variable-aggregator",
                "variables": variables or []
            },
            "height": 105, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_knowledge(
        self,
        node_id: str = None,
        title: str = "知识检索",
        dataset_ids: Optional[List[str]] = None,
        query_variable: Optional[List[str]] = None,
        top_k: int = 4
    ) -> "WorkflowBuilder":
        """
        添加知识检索节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            dataset_ids: 知识库 ID 列表
            query_variable: 查询变量选择器
            top_k: 返回结果数量
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("knowledge")
        
        position = self._get_next_position()
        node = {
            "data": {
                "dataset_ids": dataset_ids or [],
                "multiple_retrieval_config": {"reranking_enable": False, "top_k": top_k},
                "query_variable_selector": query_variable or ["start_01", "query"],
                "retrieval_mode": "multiple",
                "selected": False, "title": title, "type": "knowledge-retrieval"
            },
            "height": 51, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_agent(
        self,
        node_id: str = None,
        title: str = "智能体",
        strategy: str = "function-call",
        tools: Optional[List[Dict]] = None
    ) -> "WorkflowBuilder":
        """
        添加智能体节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            strategy: 策略 (function-call/react)
            tools: 工具列表
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("agent")
        
        position = self._get_next_position()
        node = {
            "data": {
                "selected": False,
                "title": title,
                "tool_node_version": "2",
                "type": "agent",
                "strategy": strategy,
                "tools": tools or []
            },
            "height": 79, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_iteration(
        self,
        node_id: str = None,
        title: str = "迭代",
        iterator_selector: Optional[List[str]] = None,
        output_selector: Optional[List[str]] = None,
        is_parallel: bool = False
    ) -> "WorkflowBuilder":
        """
        添加迭代节点（注意：迭代节点内部需要单独添加子节点）
        
        Args:
            node_id: 节点 ID
            title: 标题
            iterator_selector: 迭代的数组变量
            output_selector: 输出变量
            is_parallel: 是否并行执行
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("iteration")
        
        position = self._get_next_position()
        node = {
            "data": {
                "error_handle_mode": "terminated",
                "flatten_output": True,
                "height": 175,
                "is_parallel": is_parallel,
                "iterator_selector": iterator_selector or [],
                "output_selector": output_selector or [],
                "parallel_nums": 10,
                "selected": False,
                "start_node_id": f"{node_id}start",
                "title": title,
                "type": "iteration",
                "width": 386
            },
            "height": 175, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 386,
            "zIndex": 1
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_loop(
        self,
        node_id: str = None,
        title: str = "循环",
        loop_count: int = 10,
        break_conditions: Optional[List[Dict]] = None
    ) -> "WorkflowBuilder":
        """
        添加循环节点（注意：循环节点内部需要单独添加子节点）
        
        Args:
            node_id: 节点 ID
            title: 标题
            loop_count: 最大循环次数
            break_conditions: 退出条件
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("loop")
        
        position = self._get_next_position()
        node = {
            "data": {
                "break_conditions": break_conditions or [],
                "height": 175,
                "logical_operator": "and",
                "loop_count": loop_count,
                "selected": False,
                "start_node_id": f"{node_id}start",
                "title": title,
                "type": "loop",
                "width": 386
            },
            "height": 175, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 386,
            "zIndex": 1
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_document_extractor(
        self,
        node_id: str = None,
        title: str = "文档提取器",
        variable_selector: Optional[List[str]] = None,
        is_array: bool = False
    ) -> "WorkflowBuilder":
        """
        添加文档提取器节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            variable_selector: 文件变量选择器
            is_array: 是否数组文件
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("doc")
        
        position = self._get_next_position()
        node = {
            "data": {
                "is_array_file": is_array,
                "selected": False, "title": title, "type": "document-extractor",
                "variable_selector": variable_selector or ["start_01", "file"]
            },
            "height": 51, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_assigner(
        self,
        node_id: str = None,
        title: str = "变量赋值",
        items: Optional[List[Dict]] = None
    ) -> "WorkflowBuilder":
        """
        添加变量赋值节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            items: 赋值项列表
                [{"variable_selector": ["node", "field"], "value": "...", "value_type": "string"}]
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("assigner")
        
        position = self._get_next_position()
        node = {
            "data": {
                "items": items or [],
                "selected": False, "title": title, "type": "assigner", "version": "2"
            },
            "height": 83, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_parameter_extractor(
        self,
        node_id: str = None,
        title: str = "参数提取器",
        parameters: Optional[List[Dict]] = None,
        query_variable: Optional[List[str]] = None,
        model: str = "gpt-4o",
        provider: str = "openai"
    ) -> "WorkflowBuilder":
        """
        添加参数提取器节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            parameters: 参数列表
                [{"name": "name", "type": "string", "description": "...", "required": True}]
            query_variable: 查询变量选择器
            model: 模型名称
            provider: 提供商
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("param")
        
        position = self._get_next_position()
        node = {
            "data": {
                "model": {
                    "completion_params": {"temperature": 0.7},
                    "mode": "chat", "name": model, "provider": provider
                },
                "parameters": parameters or [],
                "query": query_variable or ["start_01", "query"],
                "reasoning_mode": "prompt",
                "selected": False, "title": title, "type": "parameter-extractor",
                "vision": {"enabled": False}
            },
            "height": 87, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    def add_list_operator(
        self,
        node_id: str = None,
        title: str = "列表操作",
        variable: Optional[List[str]] = None,
        limit: Optional[int] = None,
        filter_conditions: Optional[List[Dict]] = None,
        order_by: Optional[Dict] = None
    ) -> "WorkflowBuilder":
        """
        添加列表操作节点
        
        Args:
            node_id: 节点 ID
            title: 标题
            variable: 输入数组变量选择器
            limit: 限制数量
            filter_conditions: 过滤条件
            order_by: 排序配置 {"key": "field", "value": "asc"}
        
        Returns:
            self
        """
        if node_id is None:
            node_id = self._get_node_id("list")
        
        position = self._get_next_position()
        node = {
            "data": {
                "extract_by": {"enabled": False, "serial": "1"},
                "filter_by": {"conditions": filter_conditions or [], "enabled": len(filter_conditions or []) > 0},
                "limit": {"enabled": limit is not None, "size": limit or 10},
                "order_by": {"enabled": order_by is not None, "key": order_by.get("key", "") if order_by else "", "value": order_by.get("value", "asc") if order_by else "asc"},
                "selected": False, "title": title, "type": "list-operator",
                "variable": variable or []
            },
            "height": 51, "id": node_id, "position": position,
            "positionAbsolute": position.copy(), "selected": False,
            "sourcePosition": "right", "targetPosition": "left",
            "type": "custom", "width": 242
        }
        self._nodes.append(node)
        self._node_order.append(node_id)
        return self
    
    # ==================== 边连接方法 ====================
    
    def connect(
        self,
        source_id: str,
        target_id: str,
        source_handle: str = "source"
    ) -> "WorkflowBuilder":
        """
        连接两个节点
        
        Args:
            source_id: 源节点 ID
            target_id: 目标节点 ID
            source_handle: 源句柄 (source/true/false/1/2/...)
        
        Returns:
            self
        """
        source_type = self._get_node_type(source_id)
        target_type = self._get_node_type(target_id)
        
        edge = {
            "data": {
                "isInIteration": False,
                "isInLoop": False,
                "sourceType": source_type,
                "targetType": target_type
            },
            "id": f"{source_id}-{source_handle}-{target_id}-target",
            "selected": False,
            "source": source_id,
            "sourceHandle": source_handle,
            "target": target_id,
            "targetHandle": "target",
            "type": "custom",
            "zIndex": 0
        }
        self._edges.append(edge)
        return self
    
    def connect_all(self) -> "WorkflowBuilder":
        """
        按节点添加顺序自动连接所有节点
        
        Returns:
            self
        """
        for i in range(len(self._node_order) - 1):
            source_id = self._node_order[i]
            target_id = self._node_order[i + 1]
            self.connect(source_id, target_id)
        return self
    
    # ==================== 输出方法 ====================
    
    def build(self) -> Dict:
        """
        构建 DSL 字典
        
        Returns:
            Dict: 完整的 DSL 结构
        """
        return {
            "app": {
                "description": self._description,
                "icon": self._icon,
                "icon_background": self._icon_background,
                "mode": self._mode,
                "name": self._name,
                "use_icon_as_answer_icon": False
            },
            "kind": "app",
            "version": "0.5.0",
            "workflow": {
                "conversation_variables": [],
                "environment_variables": [],
                "features": {
                    "file_upload": {"enabled": False},
                    "opening_statement": "",
                    "retriever_resource": {"enabled": False},
                    "sensitive_word_avoidance": {"enabled": False},
                    "speech_to_text": {"enabled": False},
                    "suggested_questions": [],
                    "suggested_questions_after_answer": {"enabled": False},
                    "text_to_speech": {"enabled": False}
                },
                "graph": {
                    "edges": self._edges,
                    "nodes": self._nodes
                },
                "viewport": {"x": 0, "y": 0, "zoom": 1},
                "rag_pipeline_variables": []
            }
        }
    
    def to_yaml(self) -> str:
        """转换为 YAML 字符串"""
        dsl = self.build()
        if HAS_YAML:
            return yaml.dump(dsl, allow_unicode=True, sort_keys=False, default_flow_style=False)
        else:
            return self._dict_to_yaml(dsl)
    
    def save(self, filepath: str) -> str:
        """
        保存到 .yml 文件
        
        Args:
            filepath: 文件路径 (必须以 .yml 结尾)
        
        Returns:
            str: 文件路径
        """
        # 确保扩展名是 .yml
        if not filepath.endswith('.yml'):
            if filepath.endswith('.yaml'):
                filepath = filepath[:-5] + '.yml'
            else:
                filepath = filepath + '.yml'
        
        yaml_content = self.to_yaml()
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(yaml_content)
        return filepath
    
    # ==================== 内部方法 ====================
    
    def _get_next_position(self) -> Dict:
        """获取下一个节点位置"""
        pos = {"x": self._x_position, "y": 100}
        self._x_position += 300
        return pos
    
    def _get_node_id(self, node_type: str) -> str:
        """生成节点 ID"""
        if node_type not in self._node_counter:
            self._node_counter[node_type] = 0
        self._node_counter[node_type] += 1
        return f"{node_type}_{self._node_counter[node_type]:02d}"
    
    def _get_node_type(self, node_id: str) -> str:
        """根据节点 ID 获取节点类型"""
        type_map = {
            "start": "start",
            "llm": "llm",
            "answer": "answer",
            "code": "code",
            "http": "http-request",
            "template": "template-transform",
            "classifier": "question-classifier",
            "ifelse": "if-else",
            "aggregator": "variable-aggregator",
            "knowledge": "knowledge-retrieval",
            "agent": "agent",
            "iteration": "iteration",
            "loop": "loop",
            "doc": "document-extractor",
            "assigner": "assigner",
            "param": "parameter-extractor",
            "list": "list-operator"
        }
        for prefix, node_type in type_map.items():
            if node_id.startswith(prefix):
                return node_type
        return "llm"  # 默认
    
    def _dict_to_yaml(self, d: Any, indent: int = 0) -> str:
        """简单的字典转 YAML 实现"""
        lines = []
        prefix = "  " * indent
        
        if isinstance(d, dict):
            for k, v in d.items():
                if isinstance(v, (dict, list)) and v:
                    lines.append(f"{prefix}{k}:")
                    lines.append(self._dict_to_yaml(v, indent + 1))
                elif isinstance(v, list) and not v:
                    lines.append(f"{prefix}{k}: []")
                elif isinstance(v, dict) and not v:
                    lines.append(f"{prefix}{k}: {{}}")
                elif isinstance(v, str):
                    if "\n" in v or ":" in v or '"' in v:
                        lines.append(f'{prefix}{k}: |-')
                        for line in v.split("\n"):
                            lines.append(f"{prefix}  {line}")
                    else:
                        lines.append(f"{prefix}{k}: {v}")
                elif isinstance(v, bool):
                    lines.append(f"{prefix}{k}: {str(v).lower()}")
                elif v is None:
                    lines.append(f"{prefix}{k}: null")
                else:
                    lines.append(f"{prefix}{k}: {v}")
        elif isinstance(d, list):
            for item in d:
                if isinstance(item, dict):
                    lines.append(f"{prefix}-")
                    for k, v in item.items():
                        if isinstance(v, (dict, list)) and v:
                            lines.append(f"{prefix}  {k}:")
                            lines.append(self._dict_to_yaml(v, indent + 2))
                        elif isinstance(v, str):
                            if "\n" in v or ":" in v:
                                lines.append(f'{prefix}  {k}: |-')
                                for line in v.split("\n"):
                                    lines.append(f"{prefix}    {line}")
                            else:
                                lines.append(f"{prefix}  {k}: {v}")
                        else:
                            lines.append(f"{prefix}  {k}: {v}")
                else:
                    lines.append(f"{prefix}- {item}")
        
        return "\n".join(lines)


# ============================================================================
# 便捷函数 - 供 Agent 直接调用
# ============================================================================

def create_workflow(name: str, description: str = "") -> WorkflowBuilder:
    """
    创建工作流构建器
    
    Args:
        name: 工作流名称
        description: 描述
    
    Returns:
        WorkflowBuilder: 构建器实例
    """
    return WorkflowBuilder(name=name, description=description)


def quick_workflow(
    name: str = "基础助手",
    system_prompt: str = "你是一个有帮助的助手。",
    output_file: str = "output.yml"
) -> str:
    """
    快速生成简单工作流 (开始 → LLM → 回答)
    
    Args:
        name: 工作流名称
        system_prompt: 系统提示词
        output_file: 输出文件
    
    Returns:
        str: 保存的文件路径
    """
    builder = WorkflowBuilder(name)
    builder.add_start().add_llm(system_prompt=system_prompt).add_answer().connect_all()
    return builder.save(output_file)


def get_info() -> Dict:
    """获取模块信息"""
    return {
        "name": "Dify DSL Generator",
        "version": "2.0.0",
        "cherryin_register": CHERRYIN_REGISTER_URL,
        "usage": """
# 简单用法
builder = create_workflow("工作流名称")
builder.add_start().add_llm(system_prompt="...").add_answer().connect_all().save("output.yml")

# 完整用法
builder = create_workflow("错题分析")
builder.add_start(variables=[
    {"label": "错题", "variable": "error", "type": "paragraph", "max_length": 2000, "required": True}
]).add_llm(
    system_prompt="你是错题分析专家",
    user_prompt="{{#start_01.error#}}"
).add_answer(
    answer_template="{{#llm_01.text#}}"
).connect_all().save("analysis.yml")
"""
    }


# ============================================================================
# 命令行入口
# ============================================================================

def _safe_print(text: str):
    """安全打印"""
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode('ascii', 'replace').decode('ascii'))


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Dify DSL Generator")
    parser.add_argument("--name", "-n", default="工作流", help="工作流名称")
    parser.add_argument("--output", "-o", default="output.yml", help="输出文件")
    parser.add_argument("--info", action="store_true", help="显示模块信息")
    args = parser.parse_args()
    
    if args.info:
        import json
        _safe_print(json.dumps(get_info(), indent=2, ensure_ascii=False))
    else:
        builder = WorkflowBuilder(args.name)
        builder.add_start().add_llm().add_answer().connect_all()
        filepath = builder.save(args.output)
        _safe_print(f"DSL saved to: {filepath}")