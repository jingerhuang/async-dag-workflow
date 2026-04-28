# Async DAG Workflow

[English](README_EN.md) | [中文](README.md)

A lightweight, async-native DAG (Directed Acyclic Graph) workflow engine designed for AI Agents and real-time applications. Built with pure Python asyncio and zero external dependencies.

## ✨ Features

- **Zero Dependencies**: Uses only Python standard libraries (`asyncio`, `abc`).
- **Context-Driven**: Nodes exchange data via a shared `context` dictionary, eliminating complex parameter passing.
- **Global Parallelism**: Ready-queue-based scheduling strategy automatically maximizes concurrent execution efficiency.
- **Cycle Detection**: Built-in strict dependency cycle checking to ensure workflow stability.
- **Visualization Support**: Optional integration with Matplotlib/NetworkX for one-click flowchart generation.

## 🚀 Quick Start

### 1. Installation

**Method 1: Install with pip (Recommended)**
```bash
git clone https://github.com/jingerhuang/async-dag-workflow.git
cd async-dag-workflow
pip install .
```

**Method 2: Development Mode**
```bash
git clone https://github.com/jingerhuang/async-dag-workflow.git
cd async-dag-workflow
pip install -e .  # or python setup.py develop
```

**Method 3: Use Source Directly**
```bash
git clone https://github.com/jingerhuang/async-dag-workflow.git
cd async-dag-workflow
pip install -r requirements.txt  # Optional: visualization deps
# Then add project path in your code or use PYTHONPATH
```

> **Note**: Core engine has zero dependencies, requires Python 3.7+. Visualization needs `matplotlib` and `networkx`.

### 2. Define Nodes
```python
from dag_engine import NodeProtocol

class AddNode(NodeProtocol):
    async def execute(self, context):
        a = context.get('a', 0)
        b = context.get('b', 0)
        context['result'] = a + b
```

### 3. Orchestrate Workflow
```python
from dag_engine import WorkflowGraphProtocol, WorkflowEngine

class MyWorkflow(WorkflowGraphProtocol):
    def build_graph(self):
        return [
            (AddNode(), "add_step", []),
        ]
```

### 4. Run the Engine
```python
import asyncio

async def main():
    engine = WorkflowEngine()
    workflow = MyWorkflow()
    initial_context = {"a": 10, "b": 20}
    
    final_context = await engine.run(workflow, initial_context)
    print(f"Calculation Result: {final_context['result']}") # Output: 30

asyncio.run(main())
```

## 📂 Project Structure

- `dag_engine.py` - Core engine (protocol definitions & scheduling)
- `examples/` - Usage examples
  - `example_1_basic.py` - Basic data flow
  - `example_2_parallel.py` - Parallel tasks
  - `example_3_error_handling.py` - Error handling
- `setup.py` / `pyproject.toml` - Packaging config

## 🛠️ Development

```bash
# Clone and setup development environment
git clone https://github.com/jingerhuang/async-dag-workflow.git
cd async-dag-workflow
python -m venv venv && source venv/bin/activate  # Linux/Mac
pip install -e .

# Run examples
python examples/example_1_basic.py

# Build distribution packages
pip install build && python -m build
```

## 💡 More Examples

### 1. Parallel Execution
The engine automatically identifies nodes without dependencies and executes them concurrently, significantly reducing total execution time.
```python
# Define multiple independent starting nodes in build_graph
return [
    (TaskA(), "task_a", []),
    (TaskB(), "task_b", []), 
    (Merge(), "merge", ["task_a", "task_b"]),
]
```

### 2. Error Handling
Gracefully handle node exceptions and log context by overriding the `on_error` method.
```python
class MyWorkflow(WorkflowGraphProtocol):
    async def on_error(self, context, error):
        context['last_error'] = str(error)
        # Perform cleanup logic...
```

## 📄 License

MIT License

## 🤝 Contributing

Issues and Pull Requests are welcome!

1. Fork the repository
2. Create feature branch (`git checkout -b feature/xxx`)
3. Commit changes and push to branch
4. Open a Pull Request

---

**Homepage**: https://github.com/jingerhuang/async-dag-workflow
