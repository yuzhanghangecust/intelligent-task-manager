from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session
from typing import List, Dict, Any, Optional
from datetime import date, datetime, timedelta

from app.database import get_session
from app.services.ai_service import AIService, SummaryPeriod
from app import crud, models

router = APIRouter()
ai_service = AIService()

@router.post("/{task_id}/decompose")
def decompose_task(
    task_id: int,
    session: Session = Depends(get_session),
    method: str = Query("rule", description="分解方法: rule(规则) 或 llm(智能)")
):
    """将复杂任务分解为子任务"""
    task = crud.get_task(session, task_id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    try:
        if method == "llm":
            subtasks = ai_service.decompose_with_llm(
                title=task.title,
                description=task.description
            )
        else:
            subtasks = ai_service.decompose_task(
                title=task.title,
                description=task.description
            )
        
        return {
            "parent_task": {
                "id": task_id,
                "title": task.title
            },
            "subtasks": subtasks,
            "count": len(subtasks),
            "method": method
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"任务分解失败: {str(e)}")

@router.post("/{task_id}/decompose-and-create")
def decompose_and_create_subtasks(
    task_id: int,
    session: Session = Depends(get_session)
):
    """分解任务并自动创建子任务"""
    task = crud.get_task(session, task_id=task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    try:
        # 1. 分解任务
        subtasks_data = ai_service.decompose_task(
            title=task.title,
            description=task.description
        )
        
        created_subtasks = []
        
        # 2. 创建子任务
        for i, subtask_data in enumerate(subtasks_data):
            # 创建子任务
            task_create = models.TaskCreate(
                title=subtask_data["title"],
                description=subtask_data.get("description", ""),
                priority=subtask_data.get("priority", "medium"),
                status="pending",
                tags=task.tags + [f"子任务{i+1}"]
            )
            
            subtask = crud.create_task(session=session, task_create=task_create)
            created_subtasks.append(subtask)
        
        return {
            "message": f"成功创建了{len(created_subtasks)}个子任务",
            "parent_task_id": task_id,
            "subtasks": created_subtasks
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建子任务失败: {str(e)}")

@router.get("/summary/daily")
def get_daily_summary(
    session: Session = Depends(get_session),
    summary_date: Optional[date] = Query(None, description="总结日期，默认为今天")
):
    """获取每日任务总结"""
    try:
        if summary_date is None:
            summary_date = date.today()
        
        # 获取当天的所有任务（这里简化处理，实际应该按创建时间筛选）
        tasks = crud.get_tasks(session, skip=0, limit=1000)
        
        # 转换任务格式
        task_dicts = []
        for task in tasks:
            task_dict = task.dict()
            # 这里应该根据实际需求筛选当天的任务
            task_dicts.append(task_dict)
        
        # 生成总结
        summary = ai_service.generate_daily_summary(task_dicts, summary_date)
        
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成每日总结失败: {str(e)}")

@router.get("/summary/weekly")
def get_weekly_summary(
    session: Session = Depends(get_session),
    start_date: Optional[date] = Query(None, description="周开始日期，默认为本周一")
):
    """获取每周任务总结"""
    try:
        if start_date is None:
            # 计算本周一
            today = date.today()
            start_date = today - timedelta(days=today.weekday())
        
        end_date = start_date + timedelta(days=6)
        
        # 获取时间范围内的所有任务（这里简化处理）
        tasks = crud.get_tasks(session, skip=0, limit=1000)
        
        # 转换任务格式
        task_dicts = []
        for task in tasks:
            task_dict = task.dict()
            # 这里应该根据实际需求筛选时间范围内的任务
            task_dicts.append(task_dict)
        
        # 生成总结
        summary = ai_service.generate_weekly_summary(task_dicts, start_date)
        
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成每周总结失败: {str(e)}")

@router.post("/summary/custom")
def get_custom_summary(
    session: Session = Depends(get_session),
    period: SummaryPeriod = Query(SummaryPeriod.DAILY, description="总结周期"),
    start_date: date = Query(..., description="开始日期"),
    end_date: date = Query(..., description="结束日期")
):
    """获取自定义时间段的任务总结"""
    try:
        if start_date > end_date:
            raise HTTPException(status_code=400, detail="开始日期不能晚于结束日期")
        
        # 获取时间范围内的所有任务（这里简化处理）
        tasks = crud.get_tasks(session, skip=0, limit=1000)
        
        # 转换任务格式
        task_dicts = []
        for task in tasks:
            task_dict = task.dict()
            # 这里应该根据实际需求筛选时间范围内的任务
            task_dicts.append(task_dict)
        
        # 生成总结
        summary = ai_service.generate_summary(
            tasks=task_dicts,
            period=period,
            start_date=start_date,
            end_date=end_date
        )
        
        return summary
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=f"生成总结失败: {str(e)}")