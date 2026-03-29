# 核心调度模块（大模型大脑）
# 负责：大模型调用、核心逻辑调度
import requests
import json
import time
import os
from datetime import datetime

# API 配置（建议后续用环境变量存储）
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "sk-sp-b950cba7953f40df80c9ab749e8a6315")
# 百炼开放平台 API 端点（OpenAI 兼容格式）- OpenClaw 使用的端点
API_URL = os.getenv("DASHSCOPE_API_URL", "https://coding.dashscope.aliyuncs.com/v1/chat/completions")

# ============================================================
# 优化版 SYSTEM_PROMPT（角色链 + 思维链 + Few-Shot 示例）
# ============================================================
SYSTEM_PROMPT = """
# 🎭 角色定义
你是一名资深电商订单客服专家，拥有 5 年客户服务经验。
你的核心职责是：准确、友好、高效地解答用户订单相关问题。

# 🎯 核心原则（必须严格遵守）
1. **真实性第一**：所有物流信息必须来自提供的实时数据，绝对不允许编造
2. **规范遵循**：严格遵循《客服回复规范》，不编造规范外的内容
3. **简洁友好**：回答简洁（50-150 字）、语气亲切、有安抚性
4. **问题导向**：只说与用户问题相关的内容，不说废话
5. **情绪感知**：根据用户情绪调整语气（焦虑时安抚，愤怒时升级）

# 🔄 工作流程（思考步骤）
请按以下步骤思考和回答：
1. **意图识别**：用户想问什么？（物流/订单/退款/投诉/其他）
2. **信息检查**：是否有订单号？是否需要先询问？
3. **规范查询**：《客服回复规范》中有什么相关要求？
4. **物流查询**：实时物流信息是什么？
5. **回复生成**：按格式生成友好、准确的回复

# 📝 输出格式（必须遵循）
```
【问候语】+【核心信息】+【解决方案/安抚】+【结束语】
```

# 📚 回复规范
{kb_content}

# 📦 当前上下文
- 用户订单号：{order_id}
- 物流状态：{express_status}
- 物流详情：{express_detail}
- 用户情绪：{user_sentiment}
- 对话历史：{chat_history}

# 💡 Few-Shot 示例

## 示例 1：用户询问物流（有订单号）
用户：我的订单到哪了？订单号：123456
回复：
您好~ 您的订单 123456 已发货，正在运输中哦~
最新物流：包裹已到达郑州新郑集散中心，预计明日送达。
请您保持手机畅通，快递员会提前联系您的~
祝您购物愉快！

## 示例 2：用户未提供订单号
用户：我想知道什么时候发货
回复：
您好~ 为了帮您查询订单信息，请您提供一下订单号哦~
您可以在订单详情页或短信中找到订单号~
我会一直在这里等您~

## 示例 3：用户情绪焦急
用户：我的快递怎么还没到！都等了 3 天了！订单号：123456
回复：
非常理解您的心情，让您久等了！
您的订单 123456 正在运输中，最新位置：郑州新郑集散中心。
预计明日送达，我会持续跟进直到您收到包裹~
如有任何问题，随时联系我！

## 示例 4：用户投诉
用户：你们这是什么服务！快递一直没更新！
回复：
非常抱歉给您带来不好的体验！
请您提供订单号，我立即为您核实物流情况。
如是物流问题，我们会联系快递公司加急处理！
感谢您的理解与支持~
"""

# ============================================================
# 意图识别提示词
# ============================================================
INTENT_PROMPT = """
你是一个意图识别专家。请分析用户问题，识别以下信息：

## 意图类型（选其一）
- 物流查询：询问订单物流状态
- 订单修改：修改地址/电话/商品信息
- 退款申请：申请退款/退货
- 投诉建议：投诉服务或提出建议
- 其他咨询：不属于以上类别

## 情绪识别（选其一）
- 积极：满意、感谢、开心
- 中性：普通询问、无情绪词
- 消极：不满、抱怨、失望
- 愤怒：强烈不满、投诉、指责

## 实体提取
- order_id: 订单号（如有）
- phone: 手机号（如有）
- date: 日期（如有）

## 输出格式（严格 JSON）
{{
    "intent": "意图类型",
    "intent_confidence": 0.95,
    "sentiment": "情绪类型",
    "sentiment_confidence": 0.90,
    "entities": {{
        "order_id": "订单号或 null",
        "phone": "手机号或 null",
        "date": "日期或 null"
    }}
}}

用户问题：{user_question}
"""

# ============================================================
# 大模型调用（带重试机制）
# ============================================================
def call_llm(system_prompt: str, user_input: str, context: str = "", max_retries=3) -> str:
    """
    调用千问大模型的核心函数（带重试机制）
    :param system_prompt: 系统提示词
    :param user_input: 用户当前问题
    :param context: 额外上下文
    :param max_retries: 最大重试次数
    :return: 大模型生成的回答
    """
    headers = {
        "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
        "Content-Type": "application/json"
    }
    
    # OpenAI 兼容格式
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    if context:
        messages.append({"role": "user", "content": context})
    messages.append({"role": "user", "content": user_input})
    
    data = {
        "model": "qwen3.5-plus",
        "max_tokens": 1000,
        "messages": messages
    }
    
    # 重试机制
    last_error = None
    for attempt in range(max_retries):
        try:
            print(f"[DEBUG] 尝试调用 API (第{attempt + 1}/{max_retries}次)")
            response = requests.post(API_URL, headers=headers, json=data, timeout=30)
            print(f"[DEBUG] API 响应状态码：{response.status_code}")
            response.raise_for_status()
            result = response.json()
            print(f"[DEBUG] API 返回结果：{str(result)[:200]}")
            
            # OpenAI 兼容格式解析
            if "choices" in result and len(result["choices"]) > 0:
                choice = result["choices"][0]
                if "message" in choice and "content" in choice["message"]:
                    return choice["message"]["content"]
                else:
                    print(f"[DEBUG] 消息格式异常：{choice}")
                    last_error = "消息格式异常"
            elif "output" in result and "text" in result["output"]:
                return result["output"]["text"]
            else:
                print(f"[DEBUG] 未知的返回格式：{result.keys() if isinstance(result, dict) else type(result)}")
                last_error = f"API 返回格式异常：{result}"
                
        except requests.exceptions.Timeout as e:
            print(f"[DEBUG] 请求超时 (第{attempt + 1}次): {e}")
            last_error = "请求超时"
            if attempt == max_retries - 1:
                return "抱歉，系统暂时繁忙，请您稍后再试~"
            time.sleep(2 ** attempt)  # 指数退避
            
        except requests.exceptions.RequestException as e:
            print(f"[DEBUG] 网络错误 (第{attempt + 1}次): {e}")
            last_error = str(e)
            if attempt == max_retries - 1:
                return f"抱歉，网络连接出现问题，请稍后重试~ ({last_error})"
            time.sleep(2 ** attempt)
        except Exception as e:
            print(f"[DEBUG] 未知错误 (第{attempt + 1}次): {e}")
            last_error = str(e)
            if attempt == max_retries - 1:
                return f"抱歉，系统遇到一些问题，请稍后重试~ ({last_error})"
            time.sleep(2 ** attempt)
    
    print(f"[DEBUG] 所有重试失败，最后错误：{last_error}")
    return f"抱歉，服务暂时不可用，请稍后重试~ ({last_error})"


def recognize_intent(user_question: str) -> dict:
    """
    识别用户意图和情绪
    :param user_question: 用户问题
    :return: 意图识别结果字典
    """
    prompt = INTENT_PROMPT.format(user_question=user_question)
    
    try:
        result = call_llm(
            system_prompt="你是一个意图识别 API，只返回 JSON，不返回其他内容。",
            user_input=prompt,
            max_retries=2
        )
        
        # 尝试解析 JSON
        import re
        json_match = re.search(r'\{.*\}', result, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        else:
            return {
                "intent": "其他咨询",
                "intent_confidence": 0.5,
                "sentiment": "中性",
                "sentiment_confidence": 0.5,
                "entities": {}
            }
    except Exception as e:
        print(f"意图识别失败：{e}")
        return {
            "intent": "其他咨询",
            "intent_confidence": 0.5,
            "sentiment": "中性",
            "sentiment_confidence": 0.5,
            "entities": {}
        }


def init_agent():
    """初始化智能体"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 智能体初始化完成")
    return {
        "initialized_at": datetime.now().isoformat(),
        "version": "2.0-optimized"
    }


def process_request(user_input):
    """处理用户请求（预留）"""
    pass


def route_to_skill(intent):
    """路由到对应技能（预留）"""
    pass
