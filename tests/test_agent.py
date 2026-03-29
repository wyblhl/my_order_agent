#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
订单客服智能体测试
"""
import unittest
from workflow.order_workflow import order_agent_workflow
from core.agent_core import recognize_intent

class TestOrderAgent(unittest.TestCase):
    """订单客服智能体测试"""
    
    def test_greeting(self):
        """测试问候"""
        result = order_agent_workflow("123456", "你好")
        self.assertIn("您好", result)
    
    def test_intent_recognition(self):
        """测试意图识别"""
        result = recognize_intent("我的订单到哪了？")
        self.assertEqual(result["intent"], "物流查询")
    
    def test_order_inquiry(self):
        """测试订单查询"""
        result = order_agent_workflow("123456", "我的订单到哪了？订单号：123456")
        self.assertIsNotNone(result)

if __name__ == "__main__":
    unittest.main()
