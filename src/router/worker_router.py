"""Worker Router - Intelligent task routing for ATTI Digital Worker Platform"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class TaskPriority(Enum):
    """Task priority levels"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class Task:
    """Represents a task to be routed"""
    id: str
    type: str
    payload: Dict[str, Any]
    priority: TaskPriority = TaskPriority.MEDIUM
    tenant_id: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3


class WorkerRouter:
    """Routes tasks to appropriate workers based on type and priority"""
    
    def __init__(self, max_queue_size: int = 10000):
        self.max_queue_size = max_queue_size
        self.task_queue: List[Task] = []
        self.worker_assignments: Dict[str, List[str]] = {}
        self.tenant_isolation = True
        
    def register_worker_type(self, worker_type: str, capacity: int) -> None:
        """Register a worker type with capacity"""
        self.worker_assignments[worker_type] = []
        logger.info(f"Registered worker type: {worker_type} (capacity: {capacity})")
        
    def route_task(self, task: Task) -> bool:
        """Route a task to appropriate worker"""
        if len(self.task_queue) >= self.max_queue_size:
            logger.error(f"Task queue full ({self.max_queue_size})")
            return False
            
        if self.tenant_isolation and task.tenant_id:
            # Isolate tasks by tenant
            pass
            
        # Sort by priority
        self.task_queue.append(task)
        self.task_queue.sort(key=lambda t: t.priority.value, reverse=True)
        
        logger.info(f"Task {task.id} routed (type: {task.type}, priority: {task.priority.name})")
        return True
        
    def get_next_task(self, worker_type: str) -> Optional[Task]:
        """Get next task for a worker"""
        for i, task in enumerate(self.task_queue):
            if task.type == worker_type:
                return self.task_queue.pop(i)
        return None
        
    def get_queue_stats(self) -> Dict[str, Any]:
        """Get queue statistics"""
        return {
            "total_tasks": len(self.task_queue),
            "max_capacity": self.max_queue_size,
            "utilization": len(self.task_queue) / self.max_queue_size * 100,
            "worker_types": list(self.worker_assignments.keys()),
        }
