import traceback
from .task import Task


class TaskExecutor:
    async def run(self, task: Task):
        print(f"Running task \"{task.name}\"...")
        try:
            await task.run()
        except Exception as e:
            print(f"Failed to run task {task.name}. Error:")
            traceback.print_exception(e)
            print("Moving on with normal schedule.")

