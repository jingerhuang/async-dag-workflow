from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Set
import asyncio
import time


class NodeProtocol(ABC):
    """
    Workflow node protocol.

    Core design:
    - Nodes exchange data through a shared `context` dictionary.
    - No external dependencies (database, cache), achieving true lightweight and zero-dependency.
    """

    @abstractmethod
    async def execute(self, context: Dict[str, Any]):
        """
        Execute node logic.
        :param context: Context dictionary for data sharing and state passing between nodes
        """
        pass


class WorkflowGraphProtocol(ABC):
    """
    Workflow graph protocol.
    Defines the orchestration of nodes for a complete business process.
    """

    @abstractmethod
    def build_graph(self) -> List[tuple[NodeProtocol, str, List[str]]]:
        """
        Build the workflow graph.
        :return: List of tuples, each containing (node instance, node ID, list of dependency node IDs)
        """
        pass

    async def on_start(self, context: Dict[str, Any]):
        """Workflow start callback (optional)"""
        pass

    async def on_complete(self, context: Dict[str, Any]):
        """Workflow completion callback (optional)"""
        pass

    async def on_error(self, context: Dict[str, Any], error: Exception):
        """Workflow error callback (optional)"""
        pass

    def visualize_graph(self, title: str = "Workflow Graph"):
        """
        Visualize the workflow graph (requires matplotlib and networkx).
        """
        try:
            import matplotlib.pyplot as plt
            import networkx as nx
        except ImportError:
            raise ImportError(
                "Visualization feature requires matplotlib and networkx.\nPlease run: pip install matplotlib networkx"
            )

        graph_data = self.build_graph()
        if not graph_data:
            raise ValueError("Workflow graph is empty")

        G = nx.DiGraph()
        node_order = []
        for node, node_id, dependencies in graph_data:
            if node_id not in node_order:
                node_order.append(node_id)
            G.add_node(node_id)
            for dep_id in dependencies:
                if dep_id not in node_order:
                    node_order.append(dep_id)
                G.add_edge(dep_id, node_id)

        # Simple hierarchical layout
        pos = nx.spring_layout(G, seed=42)

        plt.figure(figsize=(12, 8))
        nx.draw(
            G,
            pos,
            with_labels=True,
            node_color="lightblue",
            node_size=3000,
            font_size=10,
            font_weight="bold",
            arrows=True,
        )
        plt.title(title)
        plt.axis("off")
        plt.show()


class WorkflowEngine:
    """
    Lightweight DAG workflow engine.

    Features:
    - Zero external dependencies: Uses only Python standard library and asyncio.
    - Context-driven: All data flows between nodes via the `context` dictionary.
    - Global parallelism: Topology-sort-based event-driven scheduling for maximum concurrency.
    - Cycle detection: Built-in strict circular dependency checking.
    - Extreme performance: Event-driven instead of polling, pre-computed execution order.
    """

    def __init__(
        self, enable_cache_lock: bool = False, max_concurrency: Optional[int] = None
    ):
        """
        Initialize the workflow engine.
        :param enable_cache_lock: Enable async lock protection for context.
                                  Recommended if there is a risk of write conflicts between independent nodes.
        :param max_concurrency: Maximum concurrency limit. None means unlimited.
        """
        self.workflow_graph: Optional[WorkflowGraphProtocol] = None
        self.context: Dict[str, Any] = {}
        self._cache_lock: Optional[asyncio.Lock] = (
            asyncio.Lock() if enable_cache_lock else None
        )
        self.nodes: Dict[str, tuple[NodeProtocol, List[str]]] = {}
        self.dependency_graph: Dict[str, List[str]] = {}
        self.reverse_graph: Dict[str, List[str]] = (
            {}
        )  # 反向图：节点 -> 依赖它的节点列表
        self.topological_order: List[str] = []  # 预计算的拓扑排序结果
        self.max_concurrency = max_concurrency
        self._semaphore: Optional[asyncio.Semaphore] = None

    async def _safe_get(self, key: str, default: Any = None) -> Any:
        if self._cache_lock:
            async with self._cache_lock:
                return self.context.get(key, default)
        return self.context.get(key, default)

    async def _safe_set(self, key: str, value: Any):
        if self._cache_lock:
            async with self._cache_lock:
                self.context[key] = value
        else:
            self.context[key] = value

    def _parse_workflow_graph(self):
        if not self.workflow_graph:
            raise ValueError("Workflow graph not set")

        graph_data = self.workflow_graph.build_graph()
        for node, node_id, dependencies in graph_data:
            if node_id in self.nodes:
                raise ValueError(f"Duplicate node ID: {node_id}")

            self.nodes[node_id] = (node, dependencies.copy())
            self.dependency_graph[node_id] = dependencies.copy()

            # 构建反向图（用于快速查找后继节点）
            if node_id not in self.reverse_graph:
                self.reverse_graph[node_id] = []
            for dep_id in dependencies:
                if dep_id not in self.reverse_graph:
                    self.reverse_graph[dep_id] = []
                self.reverse_graph[dep_id].append(node_id)

        # 验证整个图的循环依赖并计算拓扑排序
        self._validate_and_compute_topological_order()

    def _validate_and_compute_topological_order(self):
        """
        Validate circular dependencies in the graph and compute topological sort order.
        Uses Kahn's algorithm for efficient cycle detection and topological sorting.
        """
        # 计算每个节点的入度（依赖数量）
        in_degree = {
            node_id: len(deps) for node_id, deps in self.dependency_graph.items()
        }

        # 找到所有入度为0的节点（没有依赖的节点）
        queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
        self.topological_order = []

        while queue:
            # 取一个入度为0的节点
            node_id = queue.pop(0)
            self.topological_order.append(node_id)

            # 将该节点的所有后继节点的入度减1
            for successor in self.reverse_graph.get(node_id, []):
                in_degree[successor] -= 1
                if in_degree[successor] == 0:
                    queue.append(successor)

        # 如果拓扑排序的结果不包含所有节点，说明存在循环依赖
        if len(self.topological_order) != len(self.nodes):
            raise ValueError("Circular dependency detected in workflow graph")

    async def run(
        self, workflow_graph: WorkflowGraphProtocol, context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute the workflow.
        :param workflow_graph: Workflow graph instance
        :param context: Initial context dictionary
        :return: Final context dictionary
        """
        self.workflow_graph = workflow_graph
        self.context = context
        self.nodes = {}
        self.dependency_graph = {}

        self._parse_workflow_graph()

        if not self.nodes:
            return self.context

        try:
            await self.workflow_graph.on_start(self.context)
            await self._execute_global_parallel()
            await self.workflow_graph.on_complete(self.context)
        except Exception as e:
            await self.workflow_graph.on_error(self.context, e)
            raise

        return self.context

    async def _execute_global_parallel(self):
        """
        Execute global parallel tasks using an event-driven approach.
        Based on pre-computed topological sort, uses event notification mechanism instead of polling.
        """
        completed_nodes: Set[str] = set()
        execution_error: Optional[Exception] = None
        error_lock = asyncio.Lock()  # 保护 execution_error 的访问
        completion_events: Dict[str, asyncio.Event] = {
            node_id: asyncio.Event() for node_id in self.nodes.keys()
        }

        # 创建信号量以限制并发（如果设置了最大并发数）
        if self.max_concurrency is not None:
            self._semaphore = asyncio.Semaphore(self.max_concurrency)
        else:
            self._semaphore = None

        async def execute_node(node_id: str):
            nonlocal execution_error

            try:
                # 等待所有依赖节点完成（事件驱动，无轮询开销）
                _, deps = self.nodes[node_id]
                for dep_id in deps:
                    await completion_events[dep_id].wait()
                    # 检查是否有错误发生
                    async with error_lock:
                        if execution_error:
                            return

                # 再次检查错误（防止在等待期间发生错误）
                async with error_lock:
                    if execution_error:
                        return

                # 如果有并发限制，获取信号量
                if self._semaphore:
                    async with self._semaphore:
                        node, _ = self.nodes[node_id]
                        await node.execute(self.context)
                else:
                    node, _ = self.nodes[node_id]
                    await node.execute(self.context)

                completed_nodes.add(node_id)
                completion_events[node_id].set()  # 通知等待该节点的后续节点
            except Exception as e:
                # 原子性地设置错误状态
                async with error_lock:
                    if execution_error is None:  # 只记录第一个错误
                        execution_error = e

                # 设置所有未完成的事件，让其他等待的任务尽快退出
                for event in completion_events.values():
                    if not event.is_set():
                        event.set()
                raise

        # 按照拓扑顺序创建任务（确保依赖关系正确处理）
        tasks = [
            asyncio.create_task(execute_node(nid)) for nid in self.topological_order
        ]
        await asyncio.gather(*tasks, return_exceptions=False)
