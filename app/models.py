# app/models.py
from datetime import datetime
from enum import Enum
from typing import Optional, List
from sqlalchemy import JSON, Column  # 关键导入
from sqlmodel import SQLModel, Field


# 使用 Python 枚举定义状态和优先级
class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class TaskBase(SQLModel):
    """任务的基础模型（共享字段）"""
    title: str = Field(..., min_length=1, max_length=200, description="任务标题")
    description: Optional[str] = Field(None, max_length=2000, description="任务描述")
    status: TaskStatus = Field(default=TaskStatus.PENDING, description="任务状态")
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, description="任务优先级")
    # 核心配置：使用 SQLAlchemy 的 Column 和 JSON 类型来定义如何存储列表
    tags: List[str] = Field(default_factory=list, sa_column=Column(JSON()))


class Task(TaskBase, table=True):
    """数据库表模型"""
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # 在保存时自动更新 `updated_at` 的方法
    def update_timestamp(self):
        self.updated_at = datetime.utcnow()


class TaskCreate(TaskBase):
    """创建任务时的请求模型"""
    pass


class TaskRead(TaskBase):
    """读取任务时的响应模型"""
    id: int
    created_at: datetime
    updated_at: datetime