from typing import List, Dict, Any
from datetime import datetime, date, timedelta
from enum import Enum

class SummaryPeriod(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"

class TaskSummarizer:
    def __init__(self):
        # 总结模板
        self.summary_templates = {
            "daily": {
                "productive": "今天是高效的一天！您完成了{completed_count}个任务，还有{pending_count}个待办。{highlight}",
                "balanced": "今天工作生活平衡得很好。完成了{completed_count}个任务，{in_progress_count}个进行中。{highlight}",
                "challenging": "今天有些挑战，但您处理得很好。完成了{completed_count}个任务，还有{high_priority_count}个高优先级任务待处理。{highlight}"
            },
            "weekly": {
                "productive": "这是高效的一周！总共完成了{total_completed}个任务，平均每天{avg_daily}个。{highlight}",
                "improving": "本周效率有所提升，后几天比前几天完成了更多任务。{highlight}",
                "consistent": "本周表现稳定，每天都有稳定的产出。{highlight}"
            }
        }
    
    def generate_summary(self, tasks: List[Dict[str, Any]], period: SummaryPeriod = SummaryPeriod.DAILY, 
                        start_date: date = None, end_date: date = None) -> Dict[str, Any]:
        """生成任务总结"""
        if not tasks:
            return self._generate_empty_summary(period)
        
        # 计算统计信息
        stats = self._calculate_statistics(tasks, period)
        
        # 生成自然语言总结
        text_summary = self._generate_text_summary(stats, period)
        
        # 生成洞察和建议
        insights = self._generate_insights(stats, period)
        
        # 生成亮点
        highlights = self._generate_highlights(tasks, stats, period)
        
        return {
            "period": period,
            "date_range": {
                "start": start_date or date.today(),
                "end": end_date or date.today()
            },
            "statistics": stats,
            "text_summary": text_summary,
            "insights": insights,
            "highlights": highlights,
            "recommendations": self._generate_recommendations(stats, period)
        }
    
    def _calculate_statistics(self, tasks: List[Dict[str, Any]], period: SummaryPeriod) -> Dict[str, Any]:
        """计算任务统计信息"""
        total = len(tasks)
        completed = sum(1 for task in tasks if task.get("status") == "completed")
        in_progress = sum(1 for task in tasks if task.get("status") == "in_progress")
        pending = sum(1 for task in tasks if task.get("status") == "pending")
        
        high_priority = sum(1 for task in tasks if task.get("priority") == "high")
        medium_priority = sum(1 for task in tasks if task.get("priority") == "medium")
        low_priority = sum(1 for task in tasks if task.get("priority") == "low")
        
        # 按标签统计
        tag_stats = {}
        for task in tasks:
            for tag in task.get("tags", []):
                tag_stats[tag] = tag_stats.get(tag, 0) + 1
        
        # 最常用的标签
        top_tags = sorted(tag_stats.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # 计算完成率
        completion_rate = (completed / total * 100) if total > 0 else 0
        
        return {
            "total_tasks": total,
            "completed": completed,
            "in_progress": in_progress,
            "pending": pending,
            "high_priority": high_priority,
            "medium_priority": medium_priority,
            "low_priority": low_priority,
            "completion_rate": round(completion_rate, 1),
            "top_tags": [{"tag": tag, "count": count} for tag, count in top_tags]
        }
    
    def _generate_text_summary(self, stats: Dict[str, Any], period: SummaryPeriod) -> str:
        """生成自然语言文本总结"""
        if period == SummaryPeriod.DAILY:
            if stats["completion_rate"] > 70:
                template_type = "productive"
            elif stats["completion_rate"] > 40:
                template_type = "balanced"
            else:
                template_type = "challenging"
            
            template = self.summary_templates["daily"][template_type]
            
            # 生成亮点
            highlight = ""
            if stats["completed"] > 0:
                if stats["high_priority"] > 0 and any(task.get("priority") == "high" for task in []):  # 这里需要实际的高优先级任务
                    highlight = f"特别值得称赞的是完成了{stats['high_priority']}个高优先级任务。"
                elif stats["completed"] >= 5:
                    highlight = "完成了大量任务，效率很高！"
                else:
                    highlight = "稳步推进了各项任务。"
            
            return template.format(
                completed_count=stats["completed"],
                pending_count=stats["pending"],
                in_progress_count=stats["in_progress"],
                high_priority_count=stats["high_priority"],
                highlight=highlight
            )
        
        elif period == SummaryPeriod.WEEKLY:
            avg_daily = round(stats["total_tasks"] / 7, 1) if period == SummaryPeriod.WEEKLY else stats["total_tasks"]
            
            if stats["completion_rate"] > 70:
                template_type = "productive"
            elif stats["completion_rate"] > 50:
                template_type = "improving"
            else:
                template_type = "consistent"
            
            template = self.summary_templates["weekly"][template_type]
            
            highlight = ""
            if stats["completed"] > 20:
                highlight = "完成了超过20个任务，这是非常出色的一周！"
            elif stats["high_priority"] > 5:
                highlight = f"处理了{stats['high_priority']}个高优先级任务，展现了优秀的优先级管理能力。"
            else:
                highlight = "本周的工作为后续进展奠定了良好基础。"
            
            return template.format(
                total_completed=stats["completed"],
                avg_daily=avg_daily,
                highlight=highlight
            )
        
        return f"在{period}期间，您有{stats['total_tasks']}个任务，完成了{stats['completed']}个，完成率为{stats['completion_rate']}%。"
    
    def _generate_insights(self, stats: Dict[str, Any], period: SummaryPeriod) -> List[str]:
        """生成数据洞察"""
        insights = []
        
        # 基于完成率的洞察
        if stats["completion_rate"] > 80:
            insights.append("您的任务完成率非常高，效率管理做得很好！")
        elif stats["completion_rate"] < 30:
            insights.append("任务完成率较低，可能需要重新评估任务量或优先级。")
        
        # 基于优先级的洞察
        if stats["pending"] > 0 and stats["high_priority"] > 0:
            insights.append(f"有{stats['high_priority']}个高优先级任务待处理，建议优先安排。")
        
        # 基于标签的洞察
        if stats.get("top_tags"):
            top_tag = stats["top_tags"][0]["tag"]
            insights.append(f"您最常处理的任务类型是'{top_tag}'相关任务。")
        
        # 时间管理洞察
        if period == SummaryPeriod.WEEKLY and stats["total_tasks"] > 20:
            insights.append("本周任务量较大，注意合理安排工作和休息时间。")
        
        return insights
    
    def _generate_highlights(self, tasks: List[Dict[str, Any]], stats: Dict[str, Any], period: SummaryPeriod) -> List[str]:
        """生成任务亮点"""
        highlights = []
        
        # 找到最早完成的任务
        completed_tasks = [task for task in tasks if task.get("status") == "completed"]
        if completed_tasks:
            earliest_completed = min(completed_tasks, 
                                   key=lambda x: x.get("completed_at", datetime.now()), 
                                   default=None)
            if earliest_completed:
                highlights.append(f"最早完成的任务: {earliest_completed.get('title', '未知')}")
        
        # 找到耗时最长的任务
        if "created_at" in tasks[0] and "updated_at" in tasks[0]:
            longest_task = max(tasks, 
                             key=lambda x: (x.get("updated_at", datetime.now()) - x.get("created_at", datetime.now())).total_seconds(),
                             default=None)
            if longest_task:
                highlights.append(f"耗时最长的任务: {longest_task.get('title', '未知')}")
        
        # 高优先级完成情况
        high_priority_completed = sum(1 for task in tasks 
                                    if task.get("priority") == "high" and task.get("status") == "completed")
        if high_priority_completed > 0:
            highlights.append(f"完成了{high_priority_completed}个高优先级任务")
        
        return highlights[:3]  # 最多返回3个亮点
    
    def _generate_recommendations(self, stats: Dict[str, Any], period: SummaryPeriod) -> List[str]:
        """生成改进建议"""
        recommendations = []
        
        if stats["pending"] > 5:
            recommendations.append("待办任务较多，建议将大任务分解为小任务，逐个击破。")
        
        if stats["high_priority"] > 3:
            recommendations.append("高优先级任务堆积，建议集中时间处理这些任务。")
        
        if stats["completion_rate"] < 50:
            recommendations.append("任务完成率有待提高，可以考虑重新评估任务优先级或寻求帮助。")
        
        if period == SummaryPeriod.DAILY and stats["completed"] == 0:
            recommendations.append("今天没有完成任务，明天可以从最简单或最紧急的任务开始。")
        
        return recommendations
    
    def _generate_empty_summary(self, period: SummaryPeriod) -> Dict[str, Any]:
        """生成空任务总结"""
        empty_message = {
            SummaryPeriod.DAILY: "今天没有任务记录，是休息的一天，或者可以考虑规划明天的任务。",
            SummaryPeriod.WEEKLY: "本周没有任务记录，可能是休假周，或者是时候开始规划下一周了。",
            SummaryPeriod.MONTHLY: "本月没有任务记录。"
        }
        
        return {
            "period": period,
            "date_range": {
                "start": date.today(),
                "end": date.today()
            },
            "statistics": {
                "total_tasks": 0,
                "completed": 0,
                "in_progress": 0,
                "pending": 0,
                "completion_rate": 0
            },
            "text_summary": empty_message.get(period, "没有任务记录"),
            "insights": ["这是一个新的开始，可以规划未来的任务。"],
            "highlights": [],
            "recommendations": ["添加一些任务开始您的计划吧！"]
        }