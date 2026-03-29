# 知识库检索技能（优化版）
# 负责：从知识库中检索信息（支持关键词匹配）
import os
import re
from typing import List, Dict

# 知识库文件路径
KB_FILE_PATH = os.path.join(os.path.dirname(__file__), "../knowledge_base/客服回复规范.txt")

# ============================================================
# 关键词匹配检索（轻量级 RAG 前置版本）
# ============================================================
def search_kb(query: str) -> str:
    """
    知识库检索（支持关键词匹配）
    :param query: 用户的问题
    :return: 相关知识库内容
    """
    if not os.path.exists(KB_FILE_PATH):
        return "暂无客服规范文档"
    
    # 读取规范文档
    with open(KB_FILE_PATH, "r", encoding="utf-8") as f:
        kb_content = f.read()
    
    # 简单关键词提取（从用户问题中提取关键词）
    keywords = extract_keywords(query)
    
    # 如果有知识库索引，进行智能检索
    index_path = KB_FILE_PATH.replace(".txt", "_index.json")
    if os.path.exists(index_path):
        # 未来可以升级为向量检索
        pass
    
    # 返回完整知识库（当前简化版）
    # 进阶：只返回与关键词相关的片段
    return kb_content


def extract_keywords(query: str) -> List[str]:
    """
    从用户问题中提取关键词
    :param query: 用户问题
    :return: 关键词列表
    """
    # 停用词列表
    stop_words = ['的', '了', '吗', '呢', '啊', '呀', '哦', '嗯', '请问', '一下', '什么', '怎么', '如何', '为什么']
    
    # 简单分词（中文按字符分割，进阶可以用 jieba）
    words = re.findall(r'[\u4e00-\u9fa5]{2,}', query)
    
    # 过滤停用词
    keywords = [word for word in words if word not in stop_words]
    
    return keywords[:5]  # 最多返回 5 个关键词


def search_kb_by_topic(topic: str) -> str:
    """
    按主题检索知识库
    :param topic: 主题（物流/退款/订单/投诉）
    :return: 相关知识库内容
    """
    topic_keywords = {
        "物流": ["物流", "快递", "运输", "配送", "发货", "收货", "包裹"],
        "退款": ["退款", "退货", "退钱", "退款申请"],
        "订单": ["订单", "下单", "修改", "地址", "电话"],
        "投诉": ["投诉", "举报", "不满", "建议"]
    }
    
    if topic not in topic_keywords:
        return search_kb("")
    
    # 读取知识库
    if not os.path.exists(KB_FILE_PATH):
        return "暂无客服规范文档"
    
    with open(KB_FILE_PATH, "r", encoding="utf-8") as f:
        kb_content = f.read()
    
    # 返回完整内容（进阶可以按段落匹配）
    return kb_content
