#!/usr/bin/env python3
"""
Dify DSL Generator Script
生成可导入 Dify 平台的工作流 DSL 文件

CherryIn 平台注册: https://open.cherryin.ai/register?aff=gXKS

使用方法:
    python generate_dsl.py --name "工作流名称" --description "描述" --output output.yml
    python generate_dsl.py --template minimal --output output.yml
    python generate_dsl.py --help
"""

import argparse
import json
import os
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional


class DifyDSLGenerator:
    """Dify DSL 生成器"""
    
    def __init__(self):
        self.nodes: List[Dict] = []
        self.edges: List[Dict] = []
        self.node_counter = {}
        self.x_position = 100
    
    def _get_node_id(self, node_type: str) -> str:
        """生成节点 ID"""
        if node_type not in self.node_counter:
            self.node_counter[node_type] = 0
        self.node_counter[node_type] += 1
        return f"{node_type}_{self.node_counter[node_type]:02d}"
    
    def _get_next_position(self) -> dict:
        """获取下一个节点位置"""
        pos = {"x": self.x_position, "y": 100}
        self.x_position += 300
        return pos
    
    def _create_base_node(self, node_type: str, title: str, height: int = 90) -> dict:
        """创建基础节点结构"""
        node_id = self._get_node_id(node_type)
        position = self._get_next_position()
        
        return {
            "data": {
                "selected": False,
                "title": title,
                "type": node_type,
            },
            "height": height,
            "id": node_id,
            "position": position,
            "positionAbsolute": position.copy(),
            "selected": False,
            "sourcePosition": "right",
            "targetPosition": "left",
            "type": "custom",
            "width": 242,
        }
    
    def _create_edge(self, source_id: str, target_id: str, 
                     source_type: str, target_type: str,
                     source_handle: str = "source") -> dict:
        """创建边"""
        return {
            "data": {
                "isInIteration": False,
                "isInLoop": False,
                "sourceType": source_type,
                "targetType": target_type,
            },
            "id": f"{source_id}-source-{target_id}-target",
            "selected": False,
            "source": source_id,
            "sourceHandle": source_handle,
            "target": target_id,
            "targetHandle": "target",
            "type": "custom",
            "zIndex": 0,
        }
    
    def add_start_node(self, variables: Optional[List[Dict]] = None) -> str:
        """添加开始节点"""
        node = self._create_base_node("start", "开始", 90)
        
        if variables:
            node["data"]["variables"] = variables
        else:
            node["data"]["variables"] = [
                {
                    "label": "用户输入",
                    "max_length": 1000,
                    "required": True,
                    "type": "string",
                    "variable": "query"
                }
            ]
        
        self.nodes.append(node)
        return node["id"]
    
    def add_llm_node(self, title: str = "LLM", 
                     system_prompt: str = "你是一个有帮助的助手。",
                     user_prompt: str = "{{#start_01.query#}}",
                     model: str = "gpt-4o",
                     provider: str = "openai",
                     temperature: float = 0.7,
                     vision_enabled: bool = False,
                     memory_enabled: bool = False) -> str:
        """添加 LLM 节点"""
        node = self._create_base_node("llm", title, 98)
        
        node["data"]["context"] = {
            "enabled": False,
            "variable_selector": []
        }
        
        node["data"]["model"] = {
            "completion_params": {
                "temperature": temperature
            },
            "mode": "chat",
            "name": model,
            "provider": provider
        }
        
        # 生成 prompt_template
        prompt_id = datetime.now().strftime("%Y%m%d%H%M%S")
        node["data"]["prompt_template"] = [
            {
                "id": f"system-{prompt_id}",
                "role": "system",
                "text": system_prompt
            },
            {
                "id": f"user-{prompt_id}",
                "role": "user",
                "text": user_prompt
            }
        ]
        
        node["data"]["vision"] = {
            "enabled": vision_enabled
        }
        
        if memory_enabled:
            node["data"]["memory"] = {
                "query_prompt_template": "{{#sys.query#}}",
                "role_prefix": {"assistant": "", "user": ""},
                "window": {"enabled": True, "size": 5}
            }
        
        self.nodes.append(node)
        return node["id"]
    
    def add_answer_node(self, answer_content: str = "{{#llm_01.text#}}") -> str:
        """添加回答节点"""
        node = self._create_base_node("answer", "回答", 107)
        node["data"]["answer"] = answer_content
        node["data"]["variables"] = []
        self.nodes.append(node)
        return node["id"]
    
    def add_code_node(self, title: str = "代码执行",
                      code: str = "",
                      language: str = "python3",
                      inputs: Optional[List[Dict]] = None,
                      outputs: Optional[Dict] = None) -> str:
        """添加代码节点"""
        node = self._create_base_node("code", title, 51)
        
        default_code = '''def main(arg1: str) -> dict:
    return {
        "result": arg1,
    }
'''
        node["data"]["code"] = code or default_code
        node["data"]["code_language"] = language
        node["data"]["outputs"] = outputs or {"result": {"children": None, "type": "string"}}
        node["data"]["variables"] = inputs or []
        
        self.nodes.append(node)
        return node["id"]
    
    def add_http_node(self, title: str = "HTTP 请求",
                      url: str = "",
                      method: str = "get",
                      headers: str = "",
                      body: Optional[Dict] = None) -> str:
        """添加 HTTP 请求节点"""
        node = self._create_base_node("http-request", title, 81)
        
        node["data"]["authorization"] = {"config": None, "type": "no-auth"}
        node["data"]["body"] = body or {"data": [], "type": "none"}
        node["data"]["headers"] = headers
        node["data"]["method"] = method
        node["data"]["params"] = ""
        node["data"]["retry_config"] = {
            "max_retries": 3,
            "retry_enabled": True,
            "retry_interval": 100
        }
        node["data"]["ssl_verify"] = True
        node["data"]["timeout"] = {
            "max_connect_timeout": 0,
            "max_read_timeout": 0,
            "max_write_timeout": 0
        }
        node["data"]["url"] = url
        node["data"]["variables"] = []
        
        self.nodes.append(node)
        return node["id"]
    
    def add_template_node(self, title: str = "模板转换",
                          template: str = "",
                          variables: Optional[List[Dict]] = None) -> str:
        """添加模板转换节点"""
        node = self._create_base_node("template-transform", title, 51)
        node["data"]["template"] = template
        node["data"]["variables"] = variables or []
        self.nodes.append(node)
        return node["id"]
    
    def add_if_else_node(self, title: str = "条件分支",
                         conditions: Optional[List[Dict]] = None) -> str:
        """添加条件分支节点"""
        node = self._create_base_node("if-else", title, 99)
        
        node["data"]["cases"] = [
            {
                "case_id": "true",
                "conditions": conditions or [],
                "id": "true",
                "logical_operator": "and"
            }
        ]
        
        self.nodes.append(node)
        return node["id"]
    
    def connect_nodes(self, source_id: str, target_id: str,
                      source_type: str, target_type: str,
                      source_handle: str = "source"):
        """连接两个节点"""
        edge = self._create_edge(source_id, target_id, source_type, target_type, source_handle)
        self.edges.append(edge)
    
    def generate(self, name: str = "工作流", 
                 description: str = "",
                 icon: str = "💬",
                 icon_background: str = "#2563EB",
                 mode: str = "workflow") -> Dict:
        """生成完整的 DSL 结构"""
        return {
            "app": {
                "description": description,
                "icon": icon,
                "icon_background": icon_background,
                "mode": mode,
                "name": name,
                "use_icon_as_answer_icon": False
            },
            "kind": "app",
            "version": "0.5.0",
            "workflow": {
                "conversation_variables": [],
                "environment_variables": [],
                "features": {
                    "file_upload": {
                        "enabled": False
                    },
                    "opening_statement": "",
                    "retriever_resource": {
                        "enabled": False
                    },
                    "sensitive_word_avoidance": {
                        "enabled": False
                    },
                    "speech_to_text": {
                        "enabled": False
                    },
                    "suggested_questions": [],
                    "suggested_questions_after_answer": {
                        "enabled": False
                    },
                    "text_to_speech": {
                        "enabled": False
                    }
                },
                "graph": {
                    "edges": self.edges,
                    "nodes": self.nodes
                },
                "viewport": {
                    "x": 0,
                    "y": 0,
                    "zoom": 1
                },
                "rag_pipeline_variables": []
            }
        }


def create_minimal_workflow() -> Dict:
    """创建最小工作流（开始 → LLM → 回答）"""
    gen = DifyDSLGenerator()
    
    start_id = gen.add_start_node()
    llm_id = gen.add_llm_node()
    answer_id = gen.add_answer_node()
    
    gen.connect_nodes(start_id, llm_id, "start", "llm")
    gen.connect_nodes(llm_id, answer_id, "llm", "answer")
    
    return gen.generate("基础助手", "简单的问答助手")


def create_customer_service_workflow() -> Dict:
    """创建客服工作流"""
    gen = DifyDSLGenerator()
    
    start_id = gen.add_start_node([
        {
            "label": "用户问题",
            "max_length": 2000,
            "required": True,
            "type": "paragraph",
            "variable": "query"
        }
    ])
    
    llm_id = gen.add_llm_node(
        title="客服回复",
        system_prompt="""你是一位专业的客服代表。请根据用户的问题提供友好、专业的回答。
如果无法回答用户的问题，请礼貌地告知用户会转接给专业人员处理。""",
        user_prompt="{{#start_01.query#}}"
    )
    
    answer_id = gen.add_answer_node("{{#llm_01.text#}}")
    
    gen.connect_nodes(start_id, llm_id, "start", "llm")
    gen.connect_nodes(llm_id, answer_id, "llm", "answer")
    
    return gen.generate("智能客服", "智能客服问答助手", "💬", "#2563EB")


def create_analysis_workflow() -> Dict:
    """创建分析工作流（开始 → LLM分析 → 模板转换 → 回答）"""
    gen = DifyDSLGenerator()
    
    start_id = gen.add_start_node([
        {
            "label": "分析内容",
            "max_length": 5000,
            "required": True,
            "type": "paragraph",
            "variable": "content"
        }
    ])
    
    llm_id = gen.add_llm_node(
        title="内容分析",
        system_prompt="""你是一位数据分析专家。请分析用户提供的内容，并输出JSON格式的分析结果。
输出格式：
{
    "summary": "内容摘要",
    "key_points": ["要点1", "要点2"],
    "sentiment": "positive/negative/neutral"
}""",
        user_prompt="{{#start_01.content#}}"
    )
    
    template_id = gen.add_template_node(
        title="格式化输出",
        template="""## 分析结果

{{#llm_01.text#}}

---
分析完成于：{{#sys.date#}}""",
        variables=[]
    )
    
    answer_id = gen.add_answer_node("{{#template-transform_01.output#}}")
    
    gen.connect_nodes(start_id, llm_id, "start", "llm")
    gen.connect_nodes(llm_id, template_id, "llm", "template-transform")
    gen.connect_nodes(template_id, answer_id, "template-transform", "answer")
    
    return gen.generate("内容分析", "智能内容分析工作流", "📊", "#10B981")


def save_dsl(dsl: Dict, output_path: str):
    """保存 DSL 到 YAML 文件"""
    import yaml
    
    with open(output_path, 'w', encoding='utf-8') as f:
        yaml.dump(dsl, f, allow_unicode=True, default_flow_style=False, sort_keys=False)
    
    print(f"✅ DSL 文件已生成: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Dify DSL 工作流生成器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 生成最小工作流
  python generate_dsl.py --template minimal --output workflow.yml
  
  # 生成客服工作流
  python generate_dsl.py --template customer_service --output customer.yml
  
  # 生成分析工作流
  python generate_dsl.py --template analysis --output analysis.yml
  
  # 自定义工作流
  python generate_dsl.py --name "我的工作流" --description "描述" --output custom.yml
        """
    )
    
    parser.add_argument('--template', '-t', 
                        choices=['minimal', 'customer_service', 'analysis'],
                        help='使用预定义模板')
    parser.add_argument('--name', '-n', default='工作流',
                        help='工作流名称')
    parser.add_argument('--description', '-d', default='',
                        help='工作流描述')
    parser.add_argument('--output', '-o', default='output.yml',
                        help='输出文件路径')
    parser.add_argument('--icon', default='💬',
                        help='工作流图标')
    parser.add_argument('--icon-bg', default='#2563EB',
                        help='图标背景色')
    
    args = parser.parse_args()
    
    if args.template:
        if args.template == 'minimal':
            dsl = create_minimal_workflow()
        elif args.template == 'customer_service':
            dsl = create_customer_service_workflow()
        elif args.template == 'analysis':
            dsl = create_analysis_workflow()
    else:
        gen = DifyDSLGenerator()
        start_id = gen.add_start_node()
        llm_id = gen.add_llm_node()
        answer_id = gen.add_answer_node()
        gen.connect_nodes(start_id, llm_id, "start", "llm")
        gen.connect_nodes(llm_id, answer_id, "llm", "answer")
        dsl = gen.generate(args.name, args.description, args.icon, args.icon_bg)
    
    save_dsl(dsl, args.output)


if __name__ == '__main__':
    main()
