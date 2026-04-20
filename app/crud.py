from sqlmodel import Session, select
from typing import List, Optional
from . import models

# CREATE
def create_task(session: Session, task_create: models.TaskCreate) -> models.Task:
    db_task = models.Task.from_orm(task_create)
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task

# READ (Single)
def get_task(session: Session, task_id: int) -> Optional[models.Task]:
    return session.get(models.Task, task_id)

# READ (Multiple)
def get_tasks(
    session: Session,
    skip: int = 0,
    limit: int = 100
) -> List[models.Task]:
    statement = select(models.Task).offset(skip).limit(limit)
    results = session.exec(statement)
    return results.all()

# UPDATE
def update_task(
    session: Session,
    db_task: models.Task,
    task_update: models.TaskCreate  # 或使用专门的 TaskUpdate 模型
) -> models.Task:
    # 排除未设置的字段（如果使用 dict(exclude_unset=True)）
    task_data = task_update.dict(exclude_unset=True)
    for key, value in task_data.items():
        setattr(db_task, key, value)
    db_task.update_timestamp()  # 触发更新时间戳
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task

# DELETE
def delete_task(session: Session, task_id: int) -> bool:
    db_task = session.get(models.Task, task_id)
    if not db_task:
        return False
    session.delete(db_task)
    session.commit()
    return True