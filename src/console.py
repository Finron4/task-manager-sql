from src.models.enums import TaskPriority
from src.tasks_manager import TaskManager
from src.models.tasks_exceptions import TaskError
from src.user.authorization import authorization_menu
from src.user.user_manager import UserManager

def print_menu(username: str) -> None:
    """МЕНЮ"""
    print("\nTask Console\n")
    print(f"Current user: {username}\n")
    print("'1' - Show tasks")
    print("'2' - Add task")
    print("'3' - Toggle task status")
    print("'4' - Edit task title")
    print("'5' - Delete task")
    print("'6' - Delete all tasks")
    print("'7' - Delete all completed tasks")
    print("'8' - Find tasks by title")
    print("'9' - Switch user")
    print("'0' - Exit")
    print("'s' | 'stats' - Your statistics")
    print("'h' | 'help' - Menu")


def print_tasks(tasks: list, header: str = "The list of tasks") -> None:
    """ВЫВОД ВСЕХ ЗАДАЧ"""
    print(header)
    if tasks:
        for task in tasks:
            status = "[DONE]" if task.done else "[NOT READY]"
            overdue = " [OVERDUE]" if task.is_overdue else ""
            deadline = f" | Deadline: {task.deadline}" if task.deadline else ""
            print(f"{status}{overdue} [ID: {task.id}] {task.title} (Created: {task.created_at}{deadline}) [PRIORITY: {task.priority}]")
    else:
        print("The list of tasks is empty")


def read_task_id(prompt: str = "Enter ID of the task") -> int:
    """ВАЛИДАЦИЯ ДЛЯ ID"""
    user_input = input(prompt).strip()
    if not user_input or not user_input.isdigit():
        raise ValueError("ID must be an integer")
    user_input = int(user_input)
    if user_input <= 0:
        raise ValueError("ID must be an positive number")
    return user_input

async def main(manager: TaskManager, user_manager: UserManager) -> None:
    current_user = await authorization_menu(user_manager)
    if current_user is None:
        return
    user_id = current_user.user_id
    print_menu(current_user.username)
    while True:
        choice = input("\nPlease enter your choice: ").strip()
        try:
            match choice:
                case "1":
                    status = input("Filter (all/active/done/overdue): ").strip().lower() or "all"
                    tasks = await manager.get_user_tasks(user_id=user_id, status=status)
                    print_tasks(tasks, header="Tasks:\n")

                case "2":
                    title = input("Enter task title: ")
                    deadline = input("Enter deadline (YYYY-MM-DD, optional):").strip() or None
                    priority = input("Enter priority (1-3, optional): ").strip().lower()
                    match priority:
                        case "1":
                            priority = TaskPriority.LOW
                        case "" | "2":
                            priority = TaskPriority.MEDIUM
                        case "3":
                            priority = TaskPriority.HIGH
                        case _:
                            raise ValueError("Invalid input")
                    task = await manager.add_task(user_id=user_id, title=title, deadline=deadline, priority=priority)
                    print(f"Task added: [ID: {task.id}] {task.title}")

                case "3":
                    task_id_toggle = read_task_id("Enter task ID to toggle status: ")
                    task = await manager.toggle_status(user_id=user_id, task_id=task_id_toggle)
                    print(f"Task toggled: [ID: {task.id}] {task.title} [STATUS: {"DONE" if task.done else "NOT READY"}]")

                case "4":
                    task_id = read_task_id("Enter task ID to edit: ")
                    new_title = input("Enter new task title: ")
                    new_deadline = input("Enter new deadline (YYYY-MM-DD, empty = remove): ").strip() or None
                    new_priority = input("Enter new priority (1-3, optional): ").strip()
                    match new_priority:
                        case "":
                            new_priority = None
                        case "1":
                            new_priority = TaskPriority.LOW
                        case "2":
                            new_priority = TaskPriority.MEDIUM
                        case "3":
                            new_priority = TaskPriority.HIGH
                        case _:
                            raise ValueError("Invalid input")
                    task = await manager.edit_task(user_id=user_id, task_id=task_id, new_title=new_title, deadline=new_deadline, priority=new_priority)
                    print(f"Task updated: [{task.id}] {task.title} [PRIORITY: {task.priority}]")

                case "5":
                    task_id = read_task_id("Enter task ID to remove: ")
                    removed_task = await manager.delete_task(user_id=user_id, task_id=task_id)
                    print(f"Task removed: [{removed_task.id}] {removed_task.title}")

                case "6":
                    agreement = input("Are you sure? (yes/no): ").strip().lower()
                    if agreement == "yes":
                        deleted_count = await manager.delete_all_tasks(user_id=user_id)
                        print(f"Deleted {deleted_count} tasks")
                    elif agreement == "no":
                        print("Deletion cancelled")
                    else:
                        print("Please enter 'yes' or 'no'")

                case "7":
                    deleted_count = await manager.delete_all_completed_tasks(user_id=user_id)
                    print(f"Deleted {deleted_count} completed tasks")

                case "8":
                    keyword = input("Enter keyword: ")
                    tasks_list = await manager.search_by_title(user_id=user_id, title=keyword)
                    print_tasks(tasks=tasks_list)

                case "9":
                    current_user = await authorization_menu(user_manager)
                    if current_user is None:
                        return
                    user_id = current_user.user_id
                    print_menu(current_user.username)

                case "0":
                    print("Goodbye")
                    return

                case "s" | "stats":
                    stat_obj = await manager.get_user_stats(user_id=user_id)
                    print(f"[TOTAL] {stat_obj.total_tasks}")
                    print(f"[DONE] {stat_obj.done_tasks}")
                    print(f"[NOT READY] {stat_obj.active_tasks}")
                    print(f"[OVERDUE] {stat_obj.overdue_tasks}")

                case "h" | "help":
                    if current_user is not None:
                        print_menu(current_user.username)

                case _:
                    raise ValueError("Invalid input")

        except (TaskError, ValueError) as error:
            print(f"Error: {error}")
            continue