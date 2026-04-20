from typing import List
import jieba.analyse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class TagRecommender:
    def __init__(self):
        # 预定义的标签库（可以根据需要扩展）
        self.common_tags = [
            '工作', '学习', '个人', '健康', '财务',
            '会议', '文档', '代码', '测试', '设计',
            '购物', '旅行', '家庭', '朋友', '娱乐',
            '紧急', '重要', '长期', '短期', '日常'
        ]
        
        # 标签的描述（用于相似性匹配）
        self.tag_descriptions = {
            '工作': '与职业、项目、任务相关',
            '学习': '教育、培训、技能提升',
            '个人': '个人事务、自我发展',
            '健康': '健身、医疗、心理健康',
            '财务': '账单、投资、预算',
            '会议': '讨论、沟通、协作',
            '文档': '写作、编辑、报告',
            '代码': '编程、开发、调试',
            '测试': '验证、质量保证',
            '设计': '创意、规划、原型',
            '购物': '购买商品、服务',
            '旅行': '出行、旅游、交通',
            '家庭': '家人、家务、家庭事务',
            '朋友': '社交、聚会、人际关系',
            '娱乐': '休闲、爱好、放松',
            '紧急': '需要立即处理',
            '重要': '有高价值或高影响',
            '长期': '持续时间较长',
            '短期': '很快可以完成',
            '日常': '常规、重复性任务'
        }
    
    def recommend_tags(self, title: str, description: str = None, num_tags: int = 3) -> List[str]:
        """推荐标签"""
        # 合并文本
        text = title
        if description:
            text += " " + description
        
        # 方法1：使用TF-IDF提取关键词
        tags_tfidf = self._extract_with_tfidf(text, num_tags)
        
        # 方法2：基于预定义标签的相似性推荐
        tags_similar = self._recommend_by_similarity(text, num_tags)
        
        # 合并结果，去重
        all_tags = list(set(tags_tfidf + tags_similar))
        
        # 如果标签不够，补充一些通用标签
        if len(all_tags) < num_tags:
            generic_tags = ['任务', '待办', '事项']
            all_tags.extend(generic_tags)
        
        return all_tags[:num_tags]
    
    def _extract_with_tfidf(self, text: str, num_tags: int) -> List[str]:
        """使用TF-IDF提取关键词"""
        try:
            # 使用jieba的TF-IDF提取
            tags = jieba.analyse.extract_tags(
                text, 
                topK=num_tags,
                withWeight=False,
                allowPOS=('n', 'vn', 'v')  # 名词、动名词、动词
            )
            return tags
        except:
            return []
    
    def _recommend_by_similarity(self, text: str, num_tags: int) -> List[str]:
        """基于文本相似性推荐预定义标签"""
        # 简单实现：检查文本中是否包含标签关键词
        recommended = []
        text_lower = text.lower()
        
        for tag in self.common_tags:
            if tag in text or tag in text_lower:
                recommended.append(tag)
                if len(recommended) >= num_tags:
                    break
        
        return recommended
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似性（简化版）"""
        # 这里可以替换为更复杂的相似度计算
        words1 = set(jieba.lcut(text1))
        words2 = set(jieba.lcut(text2))
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0.0