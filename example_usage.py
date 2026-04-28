"""
快速测试示例：验证 DAG 引擎基本功能
"""

import os
import sys
import asyncio

# 设置工作目录和路径,确保可以独立运行
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.dirname(__file__))

from dag_engine import NodeProtocol, WorkflowGraphProtocol, WorkflowEngine


# 1. 定义简单的节点
class StartNode(NodeProtocol):
    async def execute(self, context):
        print("StartNode: 初始化数据...")
        context["value"] = 10


class ProcessNode(NodeProtocol):
    async def execute(self, context):
        await asyncio.sleep(1)  # 模拟耗时操作
        context["value"] *= 2
        print(f"ProcessNode: 处理完成，当前值为 {context['value']}")


class EndNode(NodeProtocol):
    async def execute(self, context):
        context["status"] = "finished"
        print(f"EndNode: 工作流结束。最终结果: {context}")


# 2. 编排工作流
class SimpleWorkflow(WorkflowGraphProtocol):
    def build_graph(self):
        return [
            (StartNode(), "start", []),
            (ProcessNode(), "process", ["start"]),
            (EndNode(), "end", ["process"]),
        ]


# 3. 运行测试
async def main():
    engine = WorkflowEngine()
    workflow = SimpleWorkflow()
    initial_context = {}

    print("--- 开始执行轻量化 DAG 引擎测试 ---")
    final_context = await engine.run(workflow, initial_context)
    print("----------------------------------")


if __name__ == "__main__":
    asyncio.run(main())
