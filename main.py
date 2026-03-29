#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
订单处理智能体 - 主入口
=====================
启动后，智能体将：
1. 加载用户记忆
2. 初始化核心调度
3. 监听用户请求
4. 调用对应技能处理
"""

from workflow.order_workflow import order_agent_workflow
from core.agent_core import init_agent
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    handlers=[
        logging.FileHandler('logs/agent.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def main():
    print("===== 订单客服智能体 v2.0 已启动 =====")
    print("输入 exit 即可退出对话")
    print("")
    
    # 初始化智能体
    init_agent()
    
    # 测试用的用户 ID
    TEST_USER_ID = "123456"

    while True:
        try:
            # 获取用户输入
            user_question = input("\n您：")
            
            # 退出条件
            if user_question.lower() == "exit":
                print("智能体已退出，感谢使用")
                break
            
            # 调用智能体工作流，获取回答
            agent_answer = order_agent_workflow(TEST_USER_ID, user_question)
            
            # 输出回答
            print(f"智能体：{agent_answer}")
            
        except KeyboardInterrupt:
            print("\n\n智能体已退出，感谢使用")
            break
        except Exception as e:
            logger.error(f"主循环错误：{e}", exc_info=True)
            print(f"智能体：抱歉，系统遇到一些问题，请您稍后重试~")

if __name__ == "__main__":
    main()
