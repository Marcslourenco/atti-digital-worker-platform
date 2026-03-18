"""Worker Pool - Stateless worker pool for ATTI Digital Worker Platform"""

from typing import Dict, Any, Callable, Optional
from dataclasses import dataclass
import logging
import asyncio

logger = logging.getLogger(__name__)


@dataclass
class WorkerConfig:
    """Worker configuration"""
    worker_id: str
    worker_type: str
    capacity: int = 1
    timeout: int = 300


class WorkerPool:
    """Manages a pool of stateless workers"""
    
    def __init__(self, num_workers: int = 100, worker_type: str = "default"):
        self.num_workers = num_workers
        self.worker_type = worker_type
        self.workers: Dict[str, WorkerConfig] = {}
        self.task_handlers: Dict[str, Callable] = {}
        self.active_tasks: Dict[str, Any] = {}
        
        # Initialize workers
        for i in range(num_workers):
            worker_id = f"{worker_type}_worker_{i}"
            self.workers[worker_id] = WorkerConfig(
                worker_id=worker_id,
                worker_type=worker_type,
                capacity=1,
                timeout=300
            )
            
    def register_handler(self, task_type: str, handler: Callable) -> None:
        """Register a task handler"""
        self.task_handlers[task_type] = handler
        logger.info(f"Registered handler for task type: {task_type}")
        
    async def execute_task(self, task_id: str, task_type: str, payload: Dict[str, Any]) -> Any:
        """Execute a task with a worker from the pool"""
        if task_type not in self.task_handlers:
            raise ValueError(f"No handler registered for task type: {task_type}")
            
        handler = self.task_handlers[task_type]
        
        try:
            self.active_tasks[task_id] = {"status": "running", "task_type": task_type}
            result = await asyncio.wait_for(
                handler(payload),
                timeout=300
            )
            self.active_tasks[task_id]["status"] = "completed"
            return result
        except asyncio.TimeoutError:
            self.active_tasks[task_id]["status"] = "timeout"
            logger.error(f"Task {task_id} timed out")
            raise
        except Exception as e:
            self.active_tasks[task_id]["status"] = "failed"
            logger.error(f"Task {task_id} failed: {str(e)}")
            raise
        finally:
            if task_id in self.active_tasks:
                del self.active_tasks[task_id]
                
    def get_pool_stats(self) -> Dict[str, Any]:
        """Get pool statistics"""
        return {
            "total_workers": self.num_workers,
            "active_tasks": len(self.active_tasks),
            "utilization": len(self.active_tasks) / self.num_workers * 100,
            "registered_handlers": list(self.task_handlers.keys()),
        }
