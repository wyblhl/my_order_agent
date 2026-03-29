#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试大模型 API 连接（OpenAI 兼容格式）
"""
import requests
import json

API_KEY = "sk-sp-b950cba7953f40df80c9ab749e8a6315"
# OpenAI 兼容格式端点
API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# OpenAI 兼容格式
data = {
    "model": "qwen3.5-plus",
    "max_tokens": 100,
    "messages": [
        {"role": "system", "content": "你是一个测试助手。"},
        {"role": "user", "content": "你好，请回复测试成功。"}
    ]
}

print("正在测试大模型 API（OpenAI 兼容格式）...")
print(f"API URL: {API_URL}")
print(f"API Key: {API_KEY[:20]}...")

try:
    response = requests.post(API_URL, headers=headers, json=data, timeout=30)
    print(f"\n响应状态码：{response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"完整响应：{json.dumps(result, ensure_ascii=False, indent=2)}")
        
        # 解析结果
        if "choices" in result and len(result["choices"]) > 0:
            content = result["choices"][0]["message"]["content"]
            print(f"\n✅ API 调用成功！")
            print(f"AI 回复：{content}")
        else:
            print(f"\n⚠️ 响应格式异常：{result}")
    else:
        print(f"\n❌ API 调用失败：{response.status_code}")
        print(f"错误信息：{response.text}")
        
except requests.exceptions.Timeout:
    print("\n❌ 请求超时（30 秒）")
except requests.exceptions.ConnectionError as e:
    print(f"\n❌ 连接错误：{e}")
except Exception as e:
    print(f"\n❌ 未知错误：{e}")
