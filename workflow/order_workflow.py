# 工作流模块
# 负责：订单处理固定 SOP 流程（优化版）
from core.agent_core import call_llm, recognize_intent, SYSTEM_PROMPT
from memory.user_memory import get_user_memory, update_user_memory, add_chat_history
from skills.kb_search import search_kb
from skills.express_check import check_express
from datetime import datetime
import logging

# ============================================================
# 日志配置
# ============================================================
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    handlers=[
        logging.FileHandler('logs/agent_workflow.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ============================================================
# 情感分析（轻量级规则版）
# ============================================================
def analyze_sentiment_simple(user_question: str) -> str:
    """
    基于关键词的轻量级情感分析
    :param user_question: 用户问题
    :return: 情绪类型（积极/中性/消极/愤怒）
    """
    anger_words = ['投诉', '举报', '垃圾', '骗子', '滚', 'fuck', 'shit', '气死', '愤怒', '太差']
    negative_words = ['不满', '失望', '糟糕', '不行', '太差', '慢', '等了好久', '还没到']
    positive_words = ['谢谢', '很好', '满意', '不错', '赞', '好评', '感谢']
    
    question_lower = user_question.lower()
    
    # 检查愤怒情绪
    if any(word in question_lower for word in anger_words):
        return "愤怒"
    
    # 检查消极情绪
    if any(word in question_lower for word in negative_words):
        return "消极"
    
    # 检查积极情绪
    if any(word in question_lower for word in positive_words):
        return "积极"
    
    # 默认中性
    return "中性"


# ============================================================
# 主工作流（优化版）
# ============================================================
def order_agent_workflow(user_id: str, user_question: str) -> str:
    """
    订单客服智能体的固定工作流（优化版）
    :param user_id: 用户唯一 ID
    :param user_question: 用户当前问题
    :return: 智能体的最终回答
    """
    start_time = datetime.now()
    logger.info(f"用户 {user_id} 提问：{user_question}")
    
    try:
        # ========== 第一步：意图识别 ==========
        logger.info("Step 1: 意图识别")
        intent_result = recognize_intent(user_question)
        intent = intent_result.get("intent", "其他咨询")
        sentiment = intent_result.get("sentiment", "中性")
        entities = intent_result.get("entities", {})
        
        logger.info(f"意图：{intent}, 情绪：{sentiment}, 实体：{entities}")
        
        # ========== 第二步：获取用户记忆 ==========
        logger.info("Step 2: 获取用户记忆")
        user_memory = get_user_memory(user_id)
        order_id = user_memory.get("order_id", "")
        chat_history = user_memory.get("chat_history", [])
        
        # 如果意图识别提取到订单号，更新记忆
        if entities.get("order_id") and not order_id:
            order_id = entities["order_id"]
            update_user_memory(user_id, {"order_id": order_id})
            logger.info(f"从问题中提取订单号：{order_id}")
        
        # ========== 第三步：分支处理 ==========
        logger.info("Step 3: 分支处理")
        
        # 分支 1：用户没有订单号，且问题需要订单号
        if not order_id and intent in ["物流查询", "订单修改", "退款申请"]:
            answer = "您好~ 为了帮您查询订单相关信息，请您提供一下订单号哦~ 您可以在订单详情页或短信中找到订单号~"
            add_chat_history(user_id, user_question, answer)
            logger.info(f"回复（需订单号）: {answer}")
            return answer
        
        # 分支 2：用户提供了订单号，更新记忆
        if "订单号" in user_question and not order_id:
            new_order_id = user_question.split("订单号")[-1].strip().replace("：", "").replace(":", "").split()[0]
            update_user_memory(user_id, {"order_id": new_order_id})
            order_id = new_order_id
            logger.info(f"更新订单号：{order_id}")
        
        # ========== 第四步：调用技能模块 ==========
        logger.info("Step 4: 调用技能")
        
        # 查询知识库
        kb_content = search_kb(user_question)
        
        # 查询物流（仅当需要时）
        express_info = ""
        express_status = "未知"
        express_detail = "暂无物流信息"
        if intent == "物流查询" and order_id:
            express_info = check_express(order_id)
            # 解析物流信息
            if "已发货" in express_info:
                express_status = "运输中"
            elif "已签收" in express_info:
                express_status = "已签收"
            else:
                express_status = "未发货"
            express_detail = express_info
        
        # ========== 第五步：格式化上下文 ==========
        logger.info("Step 5: 构建上下文")
        full_context = SYSTEM_PROMPT.format(
            kb_content=kb_content,
            order_id=order_id or "用户未提供",
            express_status=express_status,
            express_detail=express_detail,
            user_sentiment=sentiment,
            chat_history="\n".join([f"用户：{h['user_question']}\n客服：{h['agent_answer']}" 
                                   for h in chat_history[-3:]]) if chat_history else "无历史对话"
        )
        
        # ========== 第六步：调用大模型生成回复 ==========
        logger.info("Step 6: 调用大模型")
        answer = call_llm(
            system_prompt="你是一个专业的订单客服，请严格按照系统提示词的格式和要求回复。",
            user_input=user_question,
            context=full_context,
            max_retries=3
        )
        
        # ========== 第七步：特殊情况处理 ==========
        
        # 如果用户情绪愤怒，添加安抚语
        if sentiment == "愤怒":
            answer = "非常抱歉给您带来不好的体验！" + answer + " 我会持续跟进您的问题，确保得到满意解决！"
            logger.info("检测到愤怒情绪，添加安抚语")
        
        # 如果意图是投诉，建议转人工
        if intent == "投诉建议":
            answer = answer + "\n\n如您需要，我可以为您转接人工客服进一步处理~"
            logger.info("检测到投诉意图，建议转人工")
        
        # ========== 第八步：更新记忆 ==========
        logger.info("Step 8: 更新记忆")
        add_chat_history(user_id, user_question, answer)
        
        # ========== 第九步：记录日志 ==========
        elapsed_time = (datetime.now() - start_time).total_seconds()
        logger.info(f"处理完成，耗时：{elapsed_time:.2f}秒")
        
        return answer
        
    except Exception as e:
        logger.error(f"工作流执行失败：{e}", exc_info=True)
        return "抱歉，系统遇到了一些问题，请您稍后重试~ 如问题持续，请联系人工客服。"


# ============================================================
# 辅助函数
# ============================================================
def start_order_process(order_id):
    """开始订单处理流程"""
    logger.info(f"开始订单处理：{order_id}")
    pass


def validate_order(order_data):
    """验证订单信息"""
    logger.info(f"验证订单：{order_data}")
    pass


def complete_order(order_id):
    """完成订单"""
    logger.info(f"完成订单：{order_id}")
    pass
