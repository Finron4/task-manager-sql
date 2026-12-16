from dataclasses import dataclass

@dataclass(frozen=True)
class UserStats:
    total_tasks: int
    done_tasks: int
    active_tasks: int
    overdue_tasks: int = 0
