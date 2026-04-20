# app/services/ai_service.py
from typing import Dict, Any, List, Optional
from datetime import date, datetime, timedelta
from app.ai.parser import NaturalLanguageParser
from app.ai.tagger import TagRecommender
from app.ai.classifier import PriorityClassifier
from app.ai.decomposer import TaskDecomposer
from app.ai.summarizer import TaskSummarizer, SummaryPeriod


class AIService:
    def __init__(self):
        self.parser = NaturalLanguageParser()
        self.tagger = TagRecommender()
        self.classifier = PriorityClassifier()
        self.decomposer = TaskDecomposer()
        self.summarizer = TaskSummarizer()
    
    def parse_natural_language(self, natural_language: str) -> Dict[str, Any]:
        """解析自然语言输入为任务结构"""
        # 使用解析器
        parsed_task = self.parser.parse(natural_language)
        
        # 如果标签为空，使用标签推荐器
        if not parsed_task.get('tags'):
            parsed_task['tags'] = self.tagger.recommend_tags(
                parsed_task.get('title', ''),
                parsed_task.get('description', ''),
                num_tags=3
            )
        
        # 如果优先级需要调整，使用分类器重新评估
        if parsed_task.get('title'):
            recommended_priority = self.classifier.predict(
                parsed_task.get('title', ''),
                parsed_task.get('description', ''),
                parsed_task.get('tags', [])
            )
            parsed_task['priority'] = recommended_priority
        
        return parsed_task
    
    def recommend_tags(self, title: str, description: str = None) -> List[str]:
        """为任务推荐标签"""
        return self.tagger.recommend_tags(title, description)
    
    def recommend_priority(self, title: str, description: str = None, tags: List[str] = None) -> str:
        """为任务推荐优先级"""
        return self.classifier.predict(title, description, tags or [])
    
    def decompose_task(self, title: str, description: str = None, task_type: str = None) -> List[Dict[str, Any]]:
        """分解复杂任务为子任务"""
        return self.decomposer.decompose_task(title, description, task_type)
    
    def decompose_with_llm(self, title: str, description: str = None) -> List[Dict[str, Any]]:
        """使用智能方法分解任务"""
        return self.decomposer.decompose_with_llm(title, description)
    
    def generate_summary(self, tasks: List[Dict[str, Any]], period: SummaryPeriod = SummaryPeriod.DAILY,
                        start_date: date = None, end_date: date = None) -> Dict[str, Any]:
        """生成任务总结"""
        return self.summarizer.generate_summary(tasks, period, start_date, end_date)
    
    def generate_daily_summary(self, tasks: List[Dict[str, Any]], summary_date: date = None) -> Dict[str, Any]:
        """生成每日总结"""
        if summary_date is None:
            summary_date = date.today()
        return self.generate_summary(tasks, SummaryPeriod.DAILY, summary_date, summary_date)
    
    def generate_weekly_summary(self, tasks: List[Dict[str, Any]], start_date: date = None) -> Dict[str, Any]:
        """生成每周总结"""
        if start_date is None:
            # 默认本周一
            start_date = date.today() - timedelta(days=date.today().weekday())
        end_date = start_date + timedelta(days=6)
        return self.generate_summary(tasks, SummaryPeriod.WEEKLY, start_date, end_date)