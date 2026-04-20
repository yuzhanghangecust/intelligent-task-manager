import re
from typing import Dict, Any, List  # 添加 List 导入

class PriorityClassifier:
    def __init__(self):
        # 优先级特征词典
        self.features = {
            'high': {
                'keywords': ['紧急', '重要', '尽快', '立即', '马上', '赶快', 'urgent', 'critical', 'asap'],
                'time_words': ['今天', '立刻', '马上', '立即', 'now'],
                'importance_words': ['必须', '务必', '一定', 'critical', 'vital']
            },
            'medium': {
                'keywords': ['一般', '正常', '常规', '普通', '中等'],
                'time_words': ['本周', '这几天', '近期'],
                'importance_words': ['可以', '需要', '应该']
            },
            'low': {
                'keywords': ['不紧急', '有空', '随便', 'optional', 'low'],
                'time_words': ['以后', '将来', '有时间', 'later'],
                'importance_words': ['可能', '或许', 'maybe']
            }
        }
        
        # 权重配置
        self.weights = {
            'keyword_match': 0.4,
            'time_urgency': 0.3,
            'importance_level': 0.3
        }
    
    def predict(self, title: str, description: str = None, tags: List[str] = None) -> str:
        """预测任务优先级"""
        text = title
        if description:
            text += " " + description
        
        # 计算各优先级的得分
        scores = {priority: 0.0 for priority in ['high', 'medium', 'low']}
        
        for priority in scores.keys():
            # 1. 关键词匹配
            keyword_score = self._calculate_keyword_score(text, priority)
            
            # 2. 时间紧迫性（简单实现）
            time_score = self._calculate_time_score(text, priority)
            
            # 3. 重要性词汇
            importance_score = self._calculate_importance_score(text, priority)
            
            # 4. 标签影响
            tag_score = 0.0
            if tags:
                tag_score = self._calculate_tag_score(tags, priority)
            
            # 加权计算总分
            scores[priority] = (
                keyword_score * self.weights['keyword_match'] +
                time_score * self.weights['time_urgency'] +
                importance_score * self.weights['importance_level']
            ) + tag_score * 0.1  # 标签权重较低
        
        # 返回得分最高的优先级
        return max(scores.items(), key=lambda x: x[1])[0]
    
    def _calculate_keyword_score(self, text: str, priority: str) -> float:
        """计算关键词匹配得分"""
        score = 0.0
        text_lower = text.lower()
        
        for keyword in self.features[priority]['keywords']:
            if keyword in text or keyword.lower() in text_lower:
                score += 1.0
        
        # 归一化到0-1范围
        max_keywords = len(self.features[priority]['keywords'])
        return min(score / max(max_keywords, 1), 1.0)
    
    def _calculate_time_score(self, text: str, priority: str) -> float:
        """计算时间紧迫性得分"""
        # 检测时间相关词汇
        time_indicators = {
            'high': ['今天', '立刻', '马上', '立即', 'now', 'today', 'asap'],
            'medium': ['本周', '这几天', '近期', 'this week'],
            'low': ['以后', '将来', '以后再说', 'later', 'future']
        }
        
        text_lower = text.lower()
        for indicator in time_indicators[priority]:
            if indicator in text or indicator in text_lower:
                return 1.0
        
        return 0.0
    
    def _calculate_importance_score(self, text: str, priority: str) -> float:
        """计算重要性词汇得分"""
        score = 0.0
        text_lower = text.lower()
        
        for word in self.features[priority]['importance_words']:
            if word in text or word.lower() in text_lower:
                score += 1.0
        
        max_words = len(self.features[priority]['importance_words'])
        return min(score / max(max_words, 1), 1.0)
    
    def _calculate_tag_score(self, tags: List[str], priority: str) -> float:
        """根据标签计算得分"""
        tag_priority_map = {
            'high': ['紧急', '重要', 'critical'],
            'low': ['休闲', 'optional', '低优先级']
        }
        
        if priority in tag_priority_map:
            for tag in tags:
                if tag in tag_priority_map[priority]:
                    return 1.0
        
        return 0.0
