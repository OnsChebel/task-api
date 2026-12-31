from itertools import count

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

from app.observability import setup_observability

app = FastAPI(title="Task API", version="1.0.0")
setup_observability(app)


class TaskIn(BaseModel):
    model_config = {"str_strip_whitespace": True}
    title: str = Field(min_length=1, max_length=100)
    done: bool = False


class Task(TaskIn):
    id: int


# Stockage en mémoire : les données sont perdues au redémarrage
tasks: dict[int, Task] = {}
ids = count(1)


def find_task(task_id: int) -> Task:
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return tasks[task_id]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/tasks")
def list_tasks() -> list[Task]:
    return list(tasks.values())


@app.post("/tasks", status_code=201)
def create_task(data: TaskIn) -> Task:
    task = Task(id=next(ids), **data.model_dump())
    tasks[task.id] = task
    return task


@app.get("/tasks/{task_id}")
def get_task(task_id: int) -> Task:
    return find_task(task_id)


@app.put("/tasks/{task_id}")
def update_task(task_id: int, data: TaskIn) -> Task:
    """Full replacement: an omitted `done` is reset to False."""
    find_task(task_id)
    tasks[task_id] = Task(id=task_id, **data.model_dump())
    return tasks[task_id]


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    find_task(task_id)
    del tasks[task_id]
    return Response(status_code=204)
