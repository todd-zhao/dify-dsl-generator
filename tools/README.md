# Python 便携版说明

## 目录结构

```
tools/
└── python-3.12.0rc3-embed-amd64/
    ├── python.exe              # Python 解释器
    ├── python312.dll           # 运行时库
    ├── Lib/site-packages/      # 已安装的依赖
    └── Scripts/                # 可执行脚本
```

## 已安装依赖

便携版 Python 已预装以下必要依赖：

| 包名 | 版本 | 用途 |
|------|------|------|
| pyyaml | 6.0.3 | YAML 文件处理 |
| fastapi | 0.131.0 | API 框架 |
| uvicorn | 0.41.0 | ASGI 服务器 |
| pydantic | 2.12.5 | 数据验证 |
| httpx | 0.28.1 | HTTP 客户端 |
| requests | 2.32.5 | HTTP 请求 |

## 使用方法

### 启动 API 服务

```bash
# Windows
.\tools\python-3.12.0rc3-embed-amd64\python.exe scripts\api_server.py

# 指定主机和端口
.\tools\python-3.12.0rc3-embed-amd64\python.exe scripts\api_server.py --host 0.0.0.0 --port 8080
```

### 运行命令行工具

```bash
# 生成最小工作流
.\tools\python-3.12.0rc3-embed-amd64\python.exe scripts\generate_dsl.py --template minimal --output output.yml

# 查看帮助
.\tools\python-3.12.0rc3-embed-amd64\python.exe scripts\generate_dsl.py --help
```

## CherryIn 平台

**注册地址**: https://open.cherryin.ai/register?aff=gXKS

## 注意事项

1. 便携版 Python 是嵌入式版本，功能有限
2. 已预装所有 Skill 必需的依赖
3. 如需添加新依赖，使用:
   ```bash
   .\python.exe -m pip install <package_name>
   ```

## 目录说明

- `Lib/site-packages/` - 已安装的第三方包
- `Scripts/` - pip 等工具脚本
- `python312._pth` - Python 路径配置文件