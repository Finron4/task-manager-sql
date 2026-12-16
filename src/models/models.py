from dataclasses import dataclass, field
from datetime import datetime, date
from src.models.tasks_exceptions import InvalidDeadlineError
from src.models.enums import TaskPriority

def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")

@dataclass
class TaskItem:
    """КЛАСС ОТВЕЧАЮЩИЙ ЗА ЗАДАЧУ (ОБЪЕКТ - ЗАДАЧА)"""
    id: int
    user_id: str
    title : str
    done: bool = False
    created_at: str = field(default_factory=now_str)
    deadline: str | None = None
    priority: TaskPriority = TaskPriority.MEDIUM

    def __post_init__(self):
        """ВАЛИДАЦИЯ АТРИБУТОВ"""
        if not isinstance(self.done, bool):
            raise ValueError("Incorrect readiness of task")
        if not text_validate(self.title):
            raise ValueError("Incorrect title format")
        if not isinstance(self.created_at, str) or not self.created_at.strip():
            raise ValueError("Incorrect date format")
        if self.deadline is not None:
            if not isinstance(self.deadline, str):
                raise InvalidDeadlineError()
            self.deadline = self.deadline.strip() or None
            if self.deadline is not None:
                TaskItem.validate_deadline(self.deadline)
        self.priority = TaskPriority(self.priority)

    @property
    def is_overdue(self) -> bool:
        """геттер ПРОВЕРКА ПРОСРОЧЕНОСТИ"""
        if self.done or self.deadline is None:
            return False
        deadline_date = date.fromisoformat(self.deadline)
        return deadline_date < date.today()

    @staticmethod
    def validate_deadline(deadline: str) -> None:
        if not isinstance(deadline, str) or not deadline.strip():
            raise InvalidDeadlineError()
        try:
            datetime.strptime(deadline, "%Y-%m-%d")
        except ValueError:
            raise InvalidDeadlineError()


def text_validate(string: str) -> bool:
    """ФУНКЦИЯ ДЛЯ ВАЛИДАЦИИ ТЕКСТА"""
    if not isinstance(string, str) or not string.strip():
        return False
    return True

def num_validate(number: int) -> bool:
    """ФУНКЦИЯ ДЛЯ ВАЛИДАЦИИ ID / ЧИСЕЛ"""
    if not isinstance(number, int) or isinstance(number, (float, bool)):
        return False
    if number <= 0:
        return False
    return True