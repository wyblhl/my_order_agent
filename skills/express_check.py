# 快递查询技能（优化版）
# 负责：快递物流信息查询（支持模拟和真实 API）
import os
from datetime import datetime, timedelta
import random

# ============================================================
# 配置
# ============================================================
USE_MOCK_DATA = True  # True=使用模拟数据，False=调用真实 API

# 真实 API 配置（后续可接入）
EXPRESS_API_KEY = os.getenv("EXPRESS_API_KEY", "")
EXPRESS_API_URL = "https://api.express.com/query"  # 示例 URL


# ============================================================
# 主函数：查询快递
# ============================================================
def check_express(order_id: str) -> str:
    """
    快递查询技能
    :param order_id: 用户的订单号
    :return: 物流信息
    """
    if not order_id:
        return "未获取到有效订单号，无法查询物流"
    
    if USE_MOCK_DATA:
        return _mock_express_query(order_id)
    else:
        return _real_express_query(order_id)


# ============================================================
# 模拟数据查询（测试用）
# ============================================================
def _mock_express_query(order_id: str) -> str:
    """
    模拟快递查询结果
    :param order_id: 订单号
    :return: 物流信息
    """
    # 根据订单号尾数生成不同的物流状态
    last_digit = int(order_id[-1]) if order_id[-1].isdigit() else 0
    
    # 物流状态模板
    status_templates = [
        {
            "status": "已签收",
            "detail": "【XX 快递】{time} 已签收，签收人：本人",
            "progress": 100
        },
        {
            "status": "运输中",
            "detail": "【XX 快递】{time} 包裹已到达{location}，预计明日送达",
            "progress": 75
        },
        {
            "status": "运输中",
            "detail": "【XX 快递】{time} 包裹已从{location}发出，正在运输中",
            "progress": 50
        },
        {
            "status": "已发货",
            "detail": "【XX 快递】{time} 商家已发货，包裹正在揽收中",
            "progress": 25
        },
        {
            "status": "待发货",
            "detail": "订单已确认，等待商家发货",
            "progress": 0
        }
    ]
    
    # 根据订单号选择一个状态
    template = status_templates[last_digit % len(status_templates)]
    
    # 生成时间
    now = datetime.now()
    if template["progress"] == 100:
        time_str = (now - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M")
    elif template["progress"] >= 50:
        time_str = now.strftime("%Y-%m-%d %H:%M")
    else:
        time_str = (now - timedelta(hours=6)).strftime("%Y-%m-%d %H:%M")
    
    # 生成地点
    locations = ["北京顺义集散中心", "上海浦东转运中心", "广州白云分拣中心", 
                 "郑州新郑集散中心", "武汉江汉转运中心", "成都双流分拣中心"]
    location = locations[last_digit % len(locations)]
    
    # 填充模板
    detail = template["detail"].format(time=time_str, location=location)
    
    # 生成完整物流信息
    mock_info = f"""
订单号：{order_id}
物流状态：{template["status"]}
物流详情：{detail}
发货时间：{(now - timedelta(days=1)).strftime("%Y-%m-%d %H:%M")}
预计送达：{(now + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")} 前
"""
    
    return mock_info


# ============================================================
# 真实 API 查询（预留）
# ============================================================
def _real_express_query(order_id: str) -> str:
    """
    调用真实快递 API 查询
    :param order_id: 订单号
    :return: 物流信息
    """
    import requests
    
    try:
        # 示例：快递 100 API
        params = {
            "key": EXPRESS_API_KEY,
            "number": order_id,
            "type": "auto",  # 自动识别快递公司
            "phone": ""  # 可选：手机号后四位
        }
        
        response = requests.get(EXPRESS_API_URL, params=params, timeout=10)
        result = response.json()
        
        if result.get("status") == 200:
            data = result.get("data", {})
            status = data.get("status", "未知")
            traces = data.get("traces", [])
            
            if traces:
                latest = traces[0]
                return f"""
订单号：{order_id}
物流状态：{status}
物流详情：{latest.get('desc', '无详情')}
更新时间：{latest.get('time', '未知')}
"""
            else:
                return f"订单号：{order_id}\n物流状态：暂无物流信息"
        else:
            return f"订单号：{order_id}\n物流状态：查询失败，{result.get('message', '未知错误')}"
            
    except Exception as e:
        return f"订单号：{order_id}\n物流状态：查询异常，{str(e)}"


# ============================================================
# 辅助函数
# ============================================================
def get_express_company(order_id: str) -> str:
    """
    根据订单号识别快递公司
    :param order_id: 订单号
    :return: 快递公司名称
    """
    # 简单规则匹配（实际应该调用 API 识别）
    if order_id.startswith("SF"):
        return "顺丰速运"
    elif order_id.startswith("YT"):
        return "圆通速递"
    elif order_id.startswith("ST"):
        return "申通快递"
    elif order_id.startswith("ZT"):
        return "中通快递"
    else:
        return "未知快递"


def parse_express_status(raw_info: str) -> dict:
    """
    解析物流信息
    :param raw_info: 原始物流信息
    :return: 结构化数据
    """
    result = {
        "order_id": "",
        "status": "",
        "detail": "",
        "ship_time": "",
        "estimated_delivery": ""
    }
    
    # 简单解析（进阶可以用正则或大模型）
    lines = raw_info.strip().split("\n")
    for line in lines:
        if "订单号" in line:
            result["order_id"] = line.split("：")[-1].strip()
        elif "状态" in line:
            result["status"] = line.split("：")[-1].strip()
        elif "详情" in line:
            result["detail"] = line.split("：")[-1].strip()
        elif "发货" in line:
            result["ship_time"] = line.split("：")[-1].strip()
        elif "预计" in line:
            result["estimated_delivery"] = line.split("：")[-1].strip()
    
    return result
