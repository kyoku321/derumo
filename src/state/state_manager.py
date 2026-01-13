from typing import Dict, Optional, List
from dataclasses import dataclass, field
from threading import Lock

@dataclass
class ExecutionStep:
    """Represents a single execution step"""
    step_number: int
    action: str
    command: str
    description: str
    result: Optional[str] = None
    executed: bool = False

@dataclass
class ExecutionState:
    """Tracks state of ongoing patch execution"""
    vulnerability_id: str
    hostname: str
    package_name: str
    os_type: str
    execution_plan: List[ExecutionStep] = field(default_factory=list)
    current_step_index: int = 0
    
    @property
    def current_step(self) -> Optional[ExecutionStep]:
        """Get current step to execute"""
        if 0 <= self.current_step_index < len(self.execution_plan):
            return self.execution_plan[self.current_step_index]
        return None
    
    @property
    def is_complete(self) -> bool:
        """Check if all steps are completed"""
        return self.current_step_index >= len(self.execution_plan)
    
    def advance_step(self):
        """Move to next step"""
        self.current_step_index += 1

class StateManager:
    """In-memory state management for execution tracking"""
    
    def __init__(self):
        self._states: Dict[str, ExecutionState] = {}
        self._lock = Lock()
    
    def save_state(self, thread_ts: str, state: ExecutionState):
        """Save execution state for a thread"""
        with self._lock:
            self._states[thread_ts] = state
    
    def get_state(self, thread_ts: str) -> Optional[ExecutionState]:
        """Get execution state for a thread"""
        with self._lock:
            return self._states.get(thread_ts)
    
    def clear_state(self, thread_ts: str):
        """Clear execution state for a thread"""
        with self._lock:
            if thread_ts in self._states:
                del self._states[thread_ts]
    
    def has_state(self, thread_ts: str) -> bool:
        """Check if state exists for a thread"""
        with self._lock:
            return thread_ts in self._states
