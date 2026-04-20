from sqlmodel import SQLModel, create_engine, Session
import os
from dotenv import load_dotenv

load_dotenv()  # 从 .env 文件加载环境变量

# 数据库URL，优先从环境变量读取，默认使用 SQLite
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./taskmanager.db")

engine = create_engine(DATABASE_URL, echo=True)  # echo=True 用于开发时查看SQL日志

def get_session():
    """依赖项，为每个请求提供独立的数据库会话"""
    with Session(engine) as session:
        yield session

def create_db_and_tables():
    """创建数据库和所有表（应在应用启动时调用）"""
    SQLModel.metadata.create_all(engine)