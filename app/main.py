from fastapi import FastAPI
from app.database import create_db_and_tables
from app.api.v1.endpoints import tasks
from app.api.v1.endpoints import ai_tasks
from app.api.v1.endpoints import ai_advanced

app = FastAPI(
    title="Intelligent Task Management System API",
    description="A backend API for managing tasks with AI capabilities.",
    version="0.1.0"
)

# 包含路由
app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["tasks"])
app.include_router(ai_tasks.router, prefix="/api/v1/ai/tasks", tags=["ai-tasks"])
app.include_router(ai_advanced.router, prefix="/api/v1/ai/advanced", tags=["ai-advanced"])
@app.on_event("startup")
def on_startup():
    """应用启动时创建数据库表"""
    create_db_and_tables()

@app.get("/")
def read_root():
    return {"message": "Welcome to Intelligent Task Management System API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}