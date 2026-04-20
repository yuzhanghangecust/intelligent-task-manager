import re
import jieba.posseg as pseg
from typing import Dict, Any, List
from datetime import datetime, timedelta
import dateparser

class NaturalLanguageParser:
    def __init__(self):
        # 初始化关键词词典
        self.priority_keywords = {
            'high': ['重要', '紧急', '赶紧', '立刻', '马上', '尽快', '优先', '高优先级', 'urgent', 'important'],
            'medium': ['一般', '普通', '中等', '常规'],
            'low': ['不紧急', '有空做', '低优先级', '随便', 'low']
        }
        
        self.status_keywords = {
            'pending': ['待办', '要做', '计划'],
            'in_progress': ['进行中', '正在做', '处理中'],
            'completed': ['完成', '做完', '结束', '搞定']
        }
        
        # 时间关键词
        self.time_keywords = {
            '今天': 0,
            '明天': 1,
            '后天': 2,
            '大后天': 3,
            '本周': 'week',
            '下周': 'next_week',
            '本月': 'month'
        }
    
    def parse(self, text: str) -> Dict[str, Any]:
        """解析自然语言输入，返回结构化任务信息"""
        result = {
            'title': '',
            'description': '',
            'priority': 'medium',  # 默认
            'status': 'pending',   # 默认
            'tags': [],
            'due_date': None
        }
        
        # 1. 提取标题（取前20个字符或第一个句子）
        sentences = re.split(r'[。！？；;]', text)
        if sentences and len(sentences[0]) > 0:
            result['title'] = sentences[0].strip()[:50]  # 限制长度
        
        # 2. 提取描述（剩余部分）
        if len(sentences) > 1:
            result['description'] = '。'.join(sentences[1:]).strip()[:500]
        
        # 3. 分析优先级
        result['priority'] = self._detect_priority(text)
        
        # 4. 分析状态
        result['status'] = self._detect_status(text)
        
        # 5. 提取标签（从文本中提取名词作为标签）
        result['tags'] = self._extract_tags(text)
        
        # 6. 提取截止日期
        result['due_date'] = self._extract_due_date(text)
        
        return result
    
    def _detect_priority(self, text: str) -> str:
        """检测优先级"""
        text_lower = text.lower()
        
        for priority, keywords in self.priority_keywords.items():
            for keyword in keywords:
                if keyword in text or keyword in text_lower:
                    return priority
        return 'medium'
    
    def _detect_status(self, text: str) -> str:
        """检测状态"""
        for status, keywords in self.status_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    return status
        return 'pending'
    
    def _extract_tags(self, text: str) -> List[str]:
        """从文本中提取名词作为标签"""
        # 使用jieba进行分词和词性标注
        words = pseg.cut(text)
        tags = []
        
        # 提取名词和专有名词
        for word, flag in words:
            if flag.startswith('n'):  # 名词
                if len(word) > 1 and word not in tags:  # 避免单字和重复
                    tags.append(word)
            
            # 也可以提取一些特定的动词
            elif flag.startswith('v') and word in ['会议', '讨论', '评审', '测试']:
                if word not in tags:
                    tags.append(word)
        
        # 限制标签数量
        return tags[:5]
    
    def _extract_due_date(self, text: str) -> str:
        """提取截止日期（简单实现）"""
        # 使用正则表达式匹配常见的时间表达
        patterns = [
            r'(\d+)月(\d+)日',
            r'(\d+)[\-/](\d+)[\-/](\d+)',  # 2024-12-31
            r'(\d+):(\d+)',  # 时间
        ]
        
        # 这里可以使用更复杂的日期解析库如dateparser
        # 为简化，这里只做简单匹配
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                # 这里应该解析为实际的日期，简化处理返回匹配的字符串
                return match.group(0)
        
        return None