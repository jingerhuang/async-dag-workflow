# 项目结构说明

## 📁 目录结构

```
async-dag-workflow/
├── dag_engine.py              # 核心引擎实现（零依赖）
├── examples/                  # 使用示例
│   ├── example_1_basic.py    # 基础数据流示例
│   ├── example_2_parallel.py # 并行任务示例
│   └── example_3_error_handling.py  # 错误处理示例
├── example_usage.py           # 快速测试脚本
├── README.md                  # 中文说明文档
├── README_EN.md              # 英文说明文档
├── setup.py                   # 打包配置文件
├── requirements.txt           # 依赖管理文件
├── LICENSE                    # MIT 许可证
├── .gitignore                # Git 忽略配置
└── PROJECT_STRUCTURE.md      # 本文件
```

## 📄 文件说明

### 核心文件
- **dag_engine.py**: 轻量级 DAG 工作流引擎的核心实现
  - `NodeProtocol`: 节点协议基类
  - `WorkflowGraphProtocol`: 工作流图协议基类
  - `WorkflowEngine`: 工作流引擎主类

### 示例文件
- **examples/example_1_basic.py**: 展示如何通过 context 字典在节点间传递数据
- **examples/example_2_parallel.py**: 展示引擎的并行调度能力
- **examples/example_3_error_handling.py**: 展示错误处理和生命周期回调
- **example_usage.py**: 快速验证引擎功能的测试脚本

### 文档文件
- **README.md**: 中文版项目说明（默认）
- **README_EN.md**: 英文版项目说明
- **PROJECT_STRUCTURE.md**: 项目结构说明（本文件）

### 配置文件
- **setup.py**: Python 包打包配置，支持 `pip install`
- **requirements.txt**: 项目依赖列表（核心引擎零依赖）
- **LICENSE**: MIT 开源许可证
- **.gitignore**: Git 版本控制忽略规则

## 🎯 注释规范

本项目遵循国内开源项目的一般规范：

1. **核心库代码** (dag_engine.py)
   - 文档字符串 (Docstrings): **英文**（国际化标准）
   - 行内注释: **中文**（便于理解复杂逻辑）

2. **示例代码** (examples/)
   - 所有注释和输出: **中文**（降低学习门槛）

3. **文档文件**
   - 提供中英双语版本 (README.md / README_EN.md)

## 🚀 快速开始

### 运行示例
```bash
# 直接运行示例（无需安装）
python examples/example_1_basic.py
python examples/example_2_parallel.py
python examples/example_3_error_handling.py

# 快速测试
python example_usage.py
```

### 安装使用
```bash
# 从源码安装
pip install -e .

# 或从 PyPI 安装（发布后）
pip install async-dag-workflow
```

## 📝 开发建议

- 新增节点时，继承 `NodeProtocol` 并实现 `execute` 方法
- 编排工作流时，继承 `WorkflowGraphProtocol` 并实现 `build_graph` 方法
- 所有节点间的数据交换都通过 `context` 字典完成
- 利用引擎的全局并行特性，合理设计节点依赖关系以提升性能
