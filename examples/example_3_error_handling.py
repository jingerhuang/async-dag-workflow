"""
示例 3: 错误处理与生命周期 (Error Handling & Lifecycle)
展示如何使用 on_error 回调以及引擎如何处理节点异常。
"""

import os
import sys
import asyncio

# 设置工作目录和路径,确保可以独立运行(需要向上到项目根目录)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(__file__), "../"))

from dag_engine import NodeProtocol, WorkflowGraphProtocol, WorkflowEngine


class UnstableNode(NodeProtocol):
    """一个可能失败的节点"""

    async def execute(self, context):
        print("[Unstable] 正在执行高风险操作...")
        if not context.get("allow_failure"):
            raise RuntimeError("模拟节点执行失败！")
        context["status"] = "success"


class ErrorHandlingWorkflow(WorkflowGraphProtocol):
    def build_graph(self):
        return [
            (UnstableNode(), "risky_step", []),
        ]

    async def on_start(self, context):
        print("[Lifecycle] 工作流已启动")

    async def on_complete(self, context):
        print("[Lifecycle] 工作流正常完成")

    async def on_error(self, context, error):
        print(f"[Lifecycle] 捕获到错误: {error}")
        context["error_handled"] = True
        context["error_msg"] = str(error)


async def main():
    engine = WorkflowEngine()
    workflow = ErrorHandlingWorkflow()

    print("=== 运行错误处理示例 ===")

    # 场景 1: 触发错误
    print("\n--- 场景 1: 预期会发生错误 ---")
    try:
        result = await engine.run(workflow, {"allow_failure": False})
    except RuntimeError:
        print("主程序捕获到了从引擎抛出的异常")

    # 场景 2: 成功执行
    print("\n--- 场景 2: 允许失败，正常执行 ---")
    result = await engine.run(workflow, {"allow_failure": True})
    print(f"最终 Context: {result}\n")


if __name__ == "__main__":
    asyncio.run(main())
