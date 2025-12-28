from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uuid
from datetime import datetime


# Define Pydantic models for Todo items
class TodoBase(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class Todo(TodoBase):
    id: str
    created_at: datetime
    updated_at: datetime


# Initialize FastAPI app
app = FastAPI(
    title="Todo List API",
    description="A simple Todo List API with CRUD operations",
    version="1.0.9",
    authors=["Sadiq Khan"],
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT"
    },
    openapi_tags=[
        {
            "name": "todos",
            "description": "Operations with todos"
        }
    ],
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
    
)


# Simple in-memory storage for todos
todos_db: List[Todo] = []



@app.get("/")
async def root():
    """Root endpoint to check if the API is running."""
    return {"message": "Welcome to the Todo List API!"}


@app.post("/todos/", response_model=Todo, status_code=201)
async def create_todo(todo_create: TodoCreate) -> Todo:
    """
    Create a new todo item.
    """
    new_todo = Todo(
        id=str(uuid.uuid4()),
        title=todo_create.title,
        description=todo_create.description,
        completed=todo_create.completed,
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    todos_db.append(new_todo)
    return new_todo


@app.get("/todos/", response_model=List[Todo])
async def get_todos(skip: int = 0, limit: int = 100) -> List[Todo]:
    """
    Get a list of todos with optional pagination.
    """
    return todos_db[skip:skip + limit]


@app.get("/todos/{todo_id}", response_model=Todo)
async def get_todo(todo_id: str) -> Todo:
    """
    Get a specific todo by ID.
    """
    for todo in todos_db:
        if todo.id == todo_id:
            return todo

    raise HTTPException(status_code=404, detail="Todo not found")


@app.put("/todos/{todo_id}", response_model=Todo)
async def update_todo(todo_id: str, todo_update: TodoUpdate) -> Todo:
    """
    Update a specific todo by ID.
    """
    for i, todo in enumerate(todos_db):
        if todo.id == todo_id:
            # Create updated todo with new values or fallback to existing values
            updated_todo = Todo(
                id=todo.id,
                title=todo_update.title if todo_update.title is not None else todo.title,
                description=todo_update.description if todo_update.description is not None else todo.description,
                completed=todo_update.completed if todo_update.completed is not None else todo.completed,
                created_at=todo.created_at,
                updated_at=datetime.now()
            )

            todos_db[i] = updated_todo
            return updated_todo

    raise HTTPException(status_code=404, detail="Todo not found")


@app.delete("/todos/{todo_id}")
async def delete_todo(todo_id: str) -> dict:
    """
    Delete a specific todo by ID.
    """
    global todos_db
    initial_length = len(todos_db)
    todos_db = [todo for todo in todos_db if todo.id != todo_id]

    if len(todos_db) == initial_length:
        raise HTTPException(status_code=404, detail="Todo not found")

    return {"message": "Todo deleted successfully"}


@app.delete("/todos/")  # Delete all todos endpoint
async def delete_all_todos() -> dict:
    """
    Delete all todos.
    """
    global todos_db
    count = len(todos_db)
    todos_db.clear()
    return {"message": f"{count} todos deleted successfully"}
