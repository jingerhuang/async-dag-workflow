"""
示例 2: 并行任务处理 (Parallel Execution)
展示引擎如何自动调度没有依赖关系的节点并发执行。
"""

import os
import sys
import asyncio
import time

# 设置工作目录和路径,确保可以独立运行(需要向上到项目根目录)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(__file__), "../"))

from dag_engine import NodeProtocol, WorkflowGraphProtocol, WorkflowEngine


class TaskNode(NodeProtocol):
    def __init__(self, name, duration):
        self.name = name
        self.duration = duration

    async def execute(self, context):
        print(f"[{self.name}] 开始执行 (耗时 {self.duration}s)...")
        start = time.time()
        await asyncio.sleep(self.duration)
        elapsed = time.time() - start
        context[self.name] = f"完成于 {elapsed:.2f}s"
        print(f"[{self.name}] 执行完毕")


class MergeNode(NodeProtocol):
    """汇聚节点：等待所有并行任务完成后执行"""

    async def execute(self, context):
        print("[Merge] 所有并行任务已完成，正在汇总结果...")
        context["final_report"] = "所有数据已就绪"


class ParallelWorkflow(WorkflowGraphProtocol):
    def build_graph(self):
        # A, B, C 三个任务互不依赖，将并行启动
        return [
            (TaskNode("Task_A", 2), "task_a", []),
            (TaskNode("Task_B", 3), "task_b", []),
            (TaskNode("Task_C", 1), "task_c", []),
            (MergeNode(), "merge", ["task_a", "task_b", "task_c"]),
        ]


async def main():
    engine = WorkflowEngine()
    workflow = ParallelWorkflow()

    print("=== 运行并行任务示例 ===")
    start_time = time.time()
    result = await engine.run(workflow, {})
    total_time = time.time() - start_time

    print(f"总耗时: {total_time:.2f}s (如果串行则需 6s+)")
    print(f"最终 Context: {result}\n")


if __name__ == "__main__":
    asyncio.run(main())
