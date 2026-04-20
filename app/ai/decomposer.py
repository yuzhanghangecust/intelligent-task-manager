import re
from typing import List, Dict, Any
from datetime import datetime, timedelta

class TaskDecomposer:
    def __init__(self):
        # 常见任务类型的分解模板
        self.task_templates = {
            "project": [
                "需求分析和规划",
                "设计和原型制作",
                "开发和编码",
                "测试和调试",
                "部署和上线",
                "文档编写"
            ],
            "meeting": [
                "准备会议议程",
                "邀请参会人员",
                "准备演示材料",
                "进行会议",
                "编写会议纪要",
                "跟进行动计划"
            ],
            "report": [
                "收集相关数据和资料",
                "分析数据和信息",
                "撰写报告草稿",
                "审阅和修改报告",
                "格式化和美化",
                "提交或发布报告"
            ],
            "study": [
                "预习相关材料",
                "参加课程或学习",
                "完成练习和作业",
            ],
            "shopping": [
                "制定购物清单",
                "比较商品和价格",
                "前往商店或在线下单",
                "收货和检查",
                "处理退换货（如需要）"
            ],
            "travel": [
                "确定目的地和行程",
                "预订交通和住宿",
                "准备行李和证件",
                "安排行程活动",
                "处理旅行后事宜"
            ]
        }
    
    def decompose_task(self, title: str, description: str = None, task_type: str = None) -> List[Dict[str, Any]]:
        """将复杂任务分解为子任务"""
        # 1. 确定任务类型
        detected_type = self._detect_task_type(title, description, task_type)
        
        # 2. 获取对应的分解模板
        subtask_templates = self._get_subtask_templates(detected_type, title, description)
        
        # 3. 生成具体的子任务
        subtasks = []
        for i, template in enumerate(subtask_templates):
            subtask = {
                "title": f"{title}: {template}",
                "description": self._generate_subtask_description(title, template, i+1, len(subtask_templates)),
                "priority": self._determine_subtask_priority(i, len(subtask_templates)),
                "estimated_hours": self._estimate_hours(template, i, len(subtask_templates))
            }
            subtasks.append(subtask)
        
        return subtasks
    
    def _detect_task_type(self, title: str, description: str = None, task_type: str = None) -> str:
        """检测任务类型"""
        if task_type and task_type in self.task_templates:
            return task_type
        
        text = title.lower()
        if description:
            text += " " + description.lower()
        
        type_indicators = {
            "project": ["项目", "系统", "应用", "开发", "project", "develop", "build"],
            "meeting": ["会议", "讨论", "汇报", "meeting", "discuss", "present"],
            "report": ["报告", "文档", "总结", "report", "document", "summary"],
            "study": ["学习", "课程", "培训", "study", "learn", "course"],
            "shopping": ["购物", "购买", "买", "shop", "buy", "purchase"],
            "travel": ["旅行", "旅游", "出差", "travel", "trip", "journey"]
        }
        
        for task_type, indicators in type_indicators.items():
            for indicator in indicators:
                if indicator in text:
                    return task_type
        
        # 默认返回项目类型
        return "project"
    
    def _get_subtask_templates(self, task_type: str, title: str, description: str = None) -> List[str]:
        """获取子任务模板"""
        if task_type in self.task_templates:
            return self.task_templates[task_type]
        
        # 通用分解模板
        return [
            "规划和准备阶段",
            "执行和实现阶段",
            "测试和验证阶段",
            "完成和总结阶段"
        ]
    
    def _generate_subtask_description(self, parent_title: str, template: str, step: int, total_steps: int) -> str:
        """生成子任务描述"""
        descriptions = {
            1: f"这是完成'{parent_title}'的第{step}步，共{total_steps}步。{template}是整个过程的关键开始。",
            "middle": f"这是完成'{parent_title}'的第{step}步，共{total_steps}步。{template}是任务的核心执行环节。",
            "last": f"这是完成'{parent_title}'的最后一步，共{total_steps}步。{template}标志着任务的完成。"
        }
        
        if step == 1:
            return descriptions[1]
        elif step == total_steps:
            return descriptions["last"]
        else:
            return descriptions["middle"]
    
    def _determine_subtask_priority(self, step: int, total_steps: int) -> str:
        """确定子任务优先级"""
        if step == 1:
            return "high"  # 第一步通常最重要
        elif step == total_steps:
            return "medium"  # 最后一步中等
        else:
            return "low"  # 中间步骤优先级较低
    
    def _estimate_hours(self, template: str, step: int, total_steps: int) -> float:
        """估计子任务所需时间（小时）"""
        # 基于模板关键词估计时间
        time_estimates = {
            "规划": 2.0,
            "设计": 4.0,
            "开发": 8.0,
            "测试": 3.0,
            "部署": 2.0,
            "文档": 2.0,
            "会议": 1.0,
            "准备": 1.5,
            "分析": 3.0,
            "学习": 4.0
        }
        
        for keyword, hours in time_estimates.items():
            if keyword in template:
                return hours
        
        # 默认估计
        return 2.0
    
    def decompose_with_llm(self, title: str, description: str = None) -> List[Dict[str, Any]]:
        """使用规则+模板的方法分解任务（模拟LLM）"""
        # 识别任务中的动词和名词
        import jieba.posseg as pseg
        
        text = title
        if description:
            text += " " + description
        
        # 简单的规则：通过关键词识别步骤
        steps = []
        
        # 检测时间顺序词
        time_words = ["首先", "然后", "接着", "最后", "第一步", "第二步", "第三步"]
        found_steps = []
        
        for word in time_words:
            if word in text:
                # 提取这个步骤的内容
                pattern = rf"{word}，?(.+?)(?=(其次|然后|接着|最后|$))"
                matches = re.findall(pattern, text)
                for match in matches:
                    if match[0] and len(match[0]) > 2:
                        found_steps.append(match[0].strip())
        
        if found_steps:
            for i, step in enumerate(found_steps):
                steps.append({
                    "title": f"步骤{i+1}: {step[:30]}...",
                    "description": f"这是完成'{title}'的第{i+1}个步骤: {step}",
                    "priority": "medium" if i == 0 else "low",
                    "estimated_hours": 2.0
                })
        
        # 如果没有找到时间顺序词，使用默认分解
        if not steps:
            return self.decompose_task(title, description)
        
        return steps