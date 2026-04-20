from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from typing import List, Dict, Any

from app.database import get_session
from app.services.ai_service import AIService
from app import crud, models

router = APIRouter()
ai_service = AIService()

@router.post("/parse", response_model=Dict[str, Any])
def parse_natural_language(
    natural_language: str
):
    """
    解析自然语言为任务结构
    
    示例输入："明天上午10点记得和团队开周会，这很重要，可以打上'工作'和'会议'标签"
    """
    try:
        parsed_task = ai_service.parse_natural_language(natural_language)
        return parsed_task
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解析失败: {str(e)}")

@router.post("/parse-and-create", response_model=models.TaskRead)
def parse_and_create_task(
    *,
    session: Session = Depends(get_session),
    natural_language: str
):
    """解析自然语言并直接创建任务"""
    try:
        # 1. 解析自然语言
        parsed_data = ai_service.parse_natural_language(natural_language)
        
        # 2. 转换为TaskCreate对象
        task_create = models.TaskCreate(**parsed_data)
        
        # 3. 创建任务
        task = crud.create_task(session=session, task_create=task_create)
        
        return task
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建失败: {str(e)}")

@router.post("/{task_id}/recommend-tags")
def recommend_tags_for_task(
    task_id: int,
    session: Session = Depends(get_session)
):
    """为已有任务推荐标签"""
    task = crud.get_task(session, task_id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    recommended_tags = ai_service.recommend_tags(
        title=task.title,
        description=task.description
    )
    
    return {
        "task_id": task_id,
        "current_tags": task.tags,
        "recommended_tags": recommended_tags
    }

@router.post("/{task_id}/recommend-priority")
def recommend_priority_for_task(
    task_id: int,
    session: Session = Depends(get_session)
):
    """为已有任务推荐优先级"""
    task = crud.get_task(session, task_id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    recommended_priority = ai_service.recommend_priority(
        title=task.title,
        description=task.description,
        tags=task.tags
    )
    
    return {
        "task_id": task_id,
        "current_priority": task.priority,
        "recommended_priority": recommended_priority
    }