# Async DAG Workflow

[English](README_EN.md) | [中文](README.md)

一个轻量级、纯异步的 Python DAG 工作流引擎，专为 AI Agent 和实时应用设计。

## ✨ 特性

- **零依赖**：仅使用 Python 标准库 (`asyncio`, `abc`)。
- **上下文驱动**：节点间通过共享的 `context` 字典交换数据，无需复杂的参数传递。
- **全局并行**：基于就绪队列的调度策略，自动最大化并发执行效率。
- **循环检测**：内置严格的依赖环检查，确保工作流的稳定性。
- **可视化支持**：可选的 Graphviz/Matplotlib 集成，一键生成流程图。

## 🚀 快速开始

### 1. 安装

**方法一：使用 pip 安装（推荐）**
```bash
git clone https://github.com/jingerhuang/async-dag-workflow.git
cd async-dag-workflow
pip install .
```

**方法二：开发模式安装**
```bash
git clone https://github.com/jingerhuang/async-dag-workflow.git
cd async-dag-workflow
pip install -e .  # 或 python setup.py develop
```

**方法三：直接使用源码**
```bash
git clone https://github.com/jingerhuang/async-dag-workflow.git
cd async-dag-workflow
pip install -r requirements.txt  # 可选：可视化依赖
# 然后在代码中添加项目路径或使用 PYTHONPATH
```

> **提示**：核心引擎零依赖，仅需 Python 3.7+。可视化功能需要 `matplotlib` 和 `networkx`。

### 2. 定义节点
```python
from dag_engine import NodeProtocol

class AddNode(NodeProtocol):
    async def execute(self, context):
        a = context.get('a', 0)
        b = context.get('b', 0)
        context['result'] = a + b
```

### 3. 编排工作流
```python
from dag_engine import WorkflowGraphProtocol, WorkflowEngine

class MyWorkflow(WorkflowGraphProtocol):
    def build_graph(self):
        return [
            (AddNode(), "add_step", []),
        ]
```

### 4. 运行引擎
```python
import asyncio

async def main():
    engine = WorkflowEngine()
    workflow = MyWorkflow()
    initial_context = {"a": 10, "b": 20}
    
    final_context = await engine.run(workflow, initial_context)
    print(f"计算结果: {final_context['result']}") # 输出: 30

asyncio.run(main())
```

## 📂 项目结构

- `dag_engine.py` - 核心引擎（协议定义与调度逻辑）
- `examples/` - 使用示例
  - `example_1_basic.py` - 基础数据流
  - `example_2_parallel.py` - 并行任务
  - `example_3_error_handling.py` - 错误处理
- `setup.py` / `pyproject.toml` - 打包配置

## 🛠️ 开发

```bash
# 克隆并设置开发环境
git clone https://github.com/jingerhuang/async-dag-workflow.git
cd async-dag-workflow
python -m venv venv && source venv/bin/activate  # Linux/Mac
pip install -e .

# 运行示例
python examples/example_1_basic.py

# 构建分发包
pip install build && python -m build
```

## 💡 更多示例

### 1. 并行执行
引擎会自动识别没有依赖关系的节点并并发执行，显著降低总耗时。
```python
# 在 build_graph 中定义多个无依赖的起始节点
return [
    (TaskA(), "task_a", []),
    (TaskB(), "task_b", []), 
    (Merge(), "merge", ["task_a", "task_b"]),
]
```

### 2. 错误处理
通过重写 `on_error` 方法，你可以优雅地处理节点异常并记录上下文。
```python
class MyWorkflow(WorkflowGraphProtocol):
    async def on_error(self, context, error):
        context['last_error'] = str(error)
        # 执行清理逻辑...
```

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/xxx`)
3. 提交更改并推送到分支
4. 开启 Pull Request

---

**项目主页**: https://github.com/jingerhuang/async-dag-workflow
