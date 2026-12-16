import json
import csv
from pathlib import Path
from abc import ABC, abstractmethod
from src.models import TaskItem
from dataclasses import asdict




class TaskStorage(ABC):
    """КЛАСС ИНТЕРФЕЙС (АБЦ) ДЛЯ ХРАНИЛИЩА"""

    @abstractmethod
    def save(self, tasks: list[TaskItem]) -> None:
        """НИЧЕГО НЕ ВОЗВРАЩАЕТ, СОХРАНЯЕТ ЛИШЬ В ФАЙЛ/БД"""
        pass

    @abstractmethod
    def load(self) -> list[TaskItem]:
        """ВОЗВРАЩАЕТ ИЗ ФАЙЛА/БД СПИСОК ОБЪЕКТОВ TaskItem"""
        pass




class JsonStorage(TaskStorage):
    """КЛАСС СОХРАНЕНИЯ В JSON"""
    def __init__(self, filepath: str = "tasks.json") -> None:
        self.filepath = Path(filepath)

    def save(self, tasks: list[TaskItem]) -> None:
        tasks = [asdict(task) for task in tasks]
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(tasks, f, ensure_ascii=False, indent=2)

    def load(self) -> list[TaskItem]:
        if not self.filepath.exists():
            return []
        with open(self.filepath, "r", encoding="utf-8") as f:
            tasks = json.load(f)
            return [TaskItem(**task) for task in tasks]




class CsvStorage(TaskStorage):
    """КЛАСС СОХРАНЕНИЯ В CSV"""
    def __init__(self, filepath: str = "tasks.csv") -> None:
        self.filepath = Path(filepath)
        self.fieldnames = ["id", "user_id", "title", "done", "created_at", "deadline"]

    def save(self, tasks: list[TaskItem]) -> None:
        tasks = [asdict(task) for task in tasks]
        with open(self.filepath, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=self.fieldnames)
            writer.writeheader()
            writer.writerows(tasks)

    def load(self) -> list[TaskItem]:
        if not self.filepath.exists():
            return []
        with open(self.filepath, "r", encoding="utf-8", newline="") as f:
            result = []
            for row in csv.DictReader(f):
                row["done"] = row["done"] == "True"
                row["user_id"] = int(row["user_id"])
                row["id"] = int(row["id"])
                row["title"] = row["title"].strip()
                row["deadline"] = row["deadline"].strip() or None
                result.append(TaskItem(**row))
            return result