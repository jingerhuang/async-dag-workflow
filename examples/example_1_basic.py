"""
示例 1: 基础数据流 (Basic Data Flow)
展示节点如何通过 context 字典传递和修改数据。
"""

import os
import sys
import asyncio

# 设置工作目录和路径,确保可以独立运行(需要向上到项目根目录)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(__file__), "../"))

from dag_engine import NodeProtocol, WorkflowGraphProtocol, WorkflowEngine


class FetchDataNode(NodeProtocol):
    """模拟从 API 获取数据"""

    async def execute(self, context):
        print("[Fetch] 正在获取用户信息...")
        await asyncio.sleep(0.5)
        context["user"] = {"id": 101, "name": "Alice"}


class ProcessDataNode(NodeProtocol):
    """处理获取到的数据"""

    async def execute(self, context):
        user = context.get("user")
        if user:
            print(f"[Process] 正在处理用户: {user['name']}")
            context["greeting"] = f"Hello, {user['name']}!"


class SaveResultNode(NodeProtocol):
    """保存最终结果"""

    async def execute(self, context):
        greeting = context.get("greeting")
        print(f"[Save] 结果已存储: {greeting}")
        context["status"] = "success"


class BasicWorkflow(WorkflowGraphProtocol):
    def build_graph(self):
        return [
            (FetchDataNode(), "fetch", []),
            (ProcessDataNode(), "process", ["fetch"]),
            (SaveResultNode(), "save", ["process"]),
        ]


async def main():
    engine = WorkflowEngine()
    workflow = BasicWorkflow()

    print("=== 运行基础数据流示例 ===")
    result = await engine.run(workflow, {})
    print(f"最终 Context: {result}\n")


if __name__ == "__main__":
    asyncio.run(main())
