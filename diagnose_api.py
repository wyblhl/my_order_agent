#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
诊断 API 配置，找到正确的端点
"""
import requests
import json

API_KEY = "sk-sp-b950cba7953f40df80c9ab749e8a6315"

# 测试不同的 API 端点
endpoints = [
    {
        "name": "百炼 Anthropic 兼容",
        "url": "https://coding.dashscope.aliyuncs.com/apps/anthropic/v1/messages",
        "format": "anthropic"
    },
    {
        "name": "通义千问标准",
        "url": "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation",
        "format": "dashscope"
    },
    {
        "name": "OpenAI 兼容",
        "url": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
        "format": "openai"
    }
]

headers_common = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

print("=" * 60)
print("API 端点诊断工具")
print("=" * 60)

for endpoint in endpoints:
    print(f"\n测试：{endpoint['name']}")
    print(f"URL: {endpoint['url']}")
    
    # 根据格式构造请求
    if endpoint["format"] == "anthropic":
        data = {
            "model": "qwen3.5-plus",
            "max_tokens": 50,
            "system": "测试",
            "messages": [{"role": "user", "content": "你好"}]
        }
        headers = {**headers_common, "anthropic-version": "2023-06-01"}
    elif endpoint["format"] == "openai":
        data = {
            "model": "qwen3.5-plus",
            "max_tokens": 50,
            "messages": [{"role": "user", "content": "你好"}]
        }
        headers = headers_common
    else:  # dashscope
        data = {
            "model": "qwen3.5-plus",
            "input": {"messages": [{"role": "user", "content": "你好"}]},
            "parameters": {"max_tokens": 50}
        }
        headers = headers_common
    
    try:
        response = requests.post(endpoint["url"], headers=headers, json=data, timeout=10)
        print(f"状态码：{response.status_code}")
        
        if response.status_code == 200:
            print(f"✅ 成功！推荐使用此端点")
            print(f"响应预览：{str(response.json())[:200]}")
            print("\n" + "=" * 60)
            print(f"请在 agent_core.py 中配置:")
            print(f"API_URL = \"{endpoint['url']}\"")
            print(f"API_FORMAT = \"{endpoint['format']}\"")
            print("=" * 60)
            break
        else:
            error = response.json() if response.text else "无响应内容"
            print(f"❌ 失败：{error}")
            
    except Exception as e:
        print(f"❌ 异常：{e}")

print("\n诊断完成！")
