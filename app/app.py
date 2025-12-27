from enum import IntEnum
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()


class Priority(IntEnum):
    low = 1
    medium = 2
    high = 3


class TodoBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=512,
                       description="Name of the todo")
    description: str = Field(..., description="Description of the todo")
    priority: Priority = Field(
        default=Priority.low, description="Priority of the todo")


class TodoCreate(TodoBase):
    pass


class Todo(TodoBase):
    todo_id: int = Field(..., description="Unique identifier of the todo")


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(
        None, min_length=3, max_length=512, description="Name of the todo")
    description: Optional[str] = Field(
        None, description="Description of the todo")
    priority: Optional[Priority] = Field(
        None, description="Priority of the todo")


all_todos = [
    Todo(todo_id=1, title="Sports",
         description="Go to the gym", priority=Priority.medium),
    Todo(todo_id=2, title="Groceries",
         description="Buy groceries", priority=Priority.high),
    Todo(todo_id=3, title="Work", description="Go to work", priority=Priority.low),
    Todo(todo_id=4, title="Home", description="Clean the house",
         priority=Priority.medium),
    Todo(todo_id=5, title="School",
         description="Go to school", priority=Priority.high),


]


@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int):
    for todo in all_todos:
        if todo.todo_id == todo_id:
            return todo
    raise HTTPException(status_code=404, detail="Todo not found")


@app.get("/todos", response_model=List[Todo])
def get_todos(first_n: int = None):
    if first_n:
        return all_todos[:first_n]
    else:
        return all_todos


@app.post("/todos", response_model=Todo)
def create_todo(todo: TodoCreate):
    new_todo_id = max(todo.todo_id for todo in all_todos) + 1

    new_todo = Todo(
        todo_id=new_todo_id,
        title=todo.title,
        description=todo.description,
        priority=todo.priority)

    all_todos.append(new_todo)

    return new_todo


@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, updated_todo: TodoUpdate):
    for todo in all_todos:
        if todo.todo_id == todo_id:
            if updated_todo.title is not None:
                todo.title = updated_todo.title
            if updated_todo.description is not None:
                todo.description = updated_todo.description
            if updated_todo.priority is not None:
                todo.priority = updated_todo.priority
            return todo

    raise HTTPException(status_code=404, detail="Todo not found")


@app.delete("/todos/{todo_id}", response_model=Todo)
def delete_todo(todo_id: int):
    for index, todo in enumerate(all_todos):
        if todo.todo_id == todo_id:
            deleted_todo = all_todos.pop(index)
            return {"result": deleted_todo}

    raise HTTPException(status_code=404, detail="Todo not found")
