from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import List

from app import crud, models
from app.database import get_session

router = APIRouter()

@router.post("/", response_model=models.TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    *,
    session: Session = Depends(get_session),
    task_in: models.TaskCreate
):
    """创建新任务"""
    return crud.create_task(session=session, task_create=task_in)

@router.get("/", response_model=List[models.TaskRead])
def read_tasks(
    skip: int = 0,
    limit: int = 100,
    session: Session = Depends(get_session)
):
    """获取任务列表（支持分页）"""
    tasks = crud.get_tasks(session, skip=skip, limit=limit)
    return tasks

@router.get("/{task_id}", response_model=models.TaskRead)
def read_task(
    task_id: int,
    session: Session = Depends(get_session)
):
    """根据ID获取单个任务"""
    task = crud.get_task(session, task_id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.put("/{task_id}", response_model=models.TaskRead)
def update_task(
    *,
    session: Session = Depends(get_session),
    task_id: int,
    task_in: models.TaskCreate  # 实际开发中，建议定义单独的 TaskUpdate 模型
):
    """更新任务"""
    task = crud.get_task(session, task_id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return crud.update_task(session=session, db_task=task, task_update=task_in)

@router.delete("/{task_id}")
def delete_task(
    *,
    session: Session = Depends(get_session),
    task_id: int
):
    """删除任务"""
    success = crud.delete_task(session, task_id=task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"ok": True, "message": f"Task {task_id} deleted successfully"}