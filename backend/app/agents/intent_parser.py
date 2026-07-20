"""意图解析模块"""

import re
from typing import Dict, List, Optional


class IntentParser:
    """意图解析器"""

    # 关键词模式定义
    INTENT_PATTERNS = {
        "symptom": [
            r"症状", r"不舒服", r"难受", r"疼痛", r"发烧", r"咳嗽",
            r"头疼", r"肚子疼", r"头痛", r"发烧", r"恶心", r"呕吐",
            r"腹泻", r"便秘", r"头晕", r"乏力", r"没有力气", r"不舒服",
            r"感觉.*不对", r"哪里.*疼", r"身上.*难受",
        ],
        "drug": [
            r"药", r"吃药", r"服药", r"药物", r"药品", r"处方",
            r"剂量", r"副作用", r"禁忌", r"用药", r"服药",
            r"布洛芬", r"阿司匹林", r"头孢", r"感冒药", r"退烧药",
            r"这个药.*", r"能不能.*药", r"可以.*吃药",
        ],
        "report": [
            r"报告", r"体检报告", r"化验单", r"检查结果", r"血常规",
            r"尿检", r"B超", r"CT", r"核磁", r"X光", r"心电图",
            r"指标", r"数值", r"偏高", r"偏低", r"异常",
        ],
        "lifestyle": [
            r"健康", r"养生", r"运动", r"饮食", r"减肥", r"增重",
            r"睡眠", r"作息", r"习惯", r"生活方式", r"锻炼",
            r"吃什么", r"怎么吃", r"运动.*好处", r"怎么减肥",
        ],
    }

    # 默认咨询类型
    DEFAULT_INTENT = "knowledge"

    def classify_intent(self, message: str) -> str:
        """
        根据消息内容分类意图
        
        Args:
            message: 用户消息
            
        Returns:
            咨询类型: symptom, drug, report, lifestyle, knowledge
        """
        message_lower = message.lower()
        
        # 统计每个类型的匹配次数
        scores = {}
        for intent, patterns in self.INTENT_PATTERNS.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, message_lower):
                    score += 1
            if score > 0:
                scores[intent] = score
        
        # 返回得分最高的类型
        if scores:
            return max(scores, key=scores.get)
        
        return self.DEFAULT_INTENT

    def extract_keywords(self, message: str) -> List[str]:
        """
        提取关键词
        
        Args:
            message: 用户消息
            
        Returns:
            关键词列表
        """
        # 移除标点符号
        text = re.sub(r"[^\w\s]", " ", message)
        
        # 分词
        words = text.split()
        
        # 常见停用词
        stop_words = {
            "的", "了", "在", "是", "我", "有", "和", "就", "不", "人",
            "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去",
            "你", "会", "着", "没有", "看", "好", "自己", "这", "那", "么",
            "什么", "怎么", "为什么", "可以", "能", "想", "请问", "一下",
        }
        
        # 过滤停用词
        keywords = [w for w in words if w not in stop_words and len(w) > 1]
        
        return list(set(keywords))

    def parse_symptom_details(self, message: str) -> Dict[str, str]:
        """
        解析症状详情
        
        Args:
            message: 用户消息
            
        Returns:
            症状详情字典
        """
        details = {}
        
        # 症状位置
        location_patterns = [
            r"(?:头|脑袋|额头|太阳穴|后脑勺).*?(?:疼|痛|不舒服)",
            r"(?:肚子|胃|腹部).*?(?:疼|痛|不舒服)",
            r"(?:胸口|心脏|心口).*?(?:疼|痛|不舒服)",
            r"(?:背|腰部|后背).*?(?:疼|痛|不舒服)",
        ]
        
        # 症状持续时间
        duration_patterns = [
            r"(?:持续|已经|有了)([一二三四五六七八九十\d]+)(?:天|小时|周|个月|年)",
            r"最近?([一二三四五六七八九十\d]+)(?:天|小时|周|个月|年)",
        ]
        
        # 伴随症状
        associated_patterns = [
            r"伴有?(.+?)[，,]",
            r"并且(.+?)[，,]",
            r"还有(.+?)[，。]",
        ]
        
        return details

    def is_urgent(self, message: str) -> bool:
        """
        判断是否为紧急情况
        
        Args:
            message: 用户消息
            
        Returns:
            是否紧急
        """
        urgent_keywords = [
            "急诊", "抢救", "休克", "大量出血", "呼吸困难",
            "胸口剧痛", "意识模糊", "昏迷", "中毒",
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in urgent_keywords)
