#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 coding.dashscope.aliyuncs.com 端点（OpenClaw 使用的）
"""
import requests
import json

API_KEY = "sk-sp-b950cba7953f40df80c9ab749e8a6315"
API_URL = "https://coding.dashscope.aliyuncs.com/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

data = {
    "model": "qwen3.5-plus",
    "max_tokens": 100,
    "messages": [
        {"role": "user", "content": "你好，请回复测试成功"}
    ]
}

print("测试 coding.dashscope.aliyuncs.com 端点...")
print(f"URL: {API_URL}")

try:
    response = requests.post(API_URL, headers=headers, json=data, timeout=30)
    print(f"\n状态码：{response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n✅ API 调用成功！")
        print(f"完整响应：{json.dumps(result, ensure_ascii=False, indent=2)}")
        
        if "choices" in result:
            content = result["choices"][0]["message"]["content"]
            print(f"\nAI 回复：{content}")
    else:
        print(f"\n❌ 失败：{response.text[:500]}")
        
except Exception as e:
    print(f"\n❌ 错误：{e}")
