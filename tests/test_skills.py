# 单元测试 - 快递查询技能
import pytest
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from skills.express_check import check_express, get_express_company, parse_express_status


class TestExpressCheck:
    """测试快递查询技能"""

    def test_check_express_with_valid_order(self):
        """测试有效订单号查询"""
        result = check_express("JD123456789")

        assert "订单号" in result
        assert "JD123456789" in result
        assert "物流状态" in result or "已发货" in result

    def test_check_express_with_empty_order(self):
        """测试空订单号"""
        result = check_express("")

        assert "未获取到有效订单号" in result or "无法查询" in result

    def test_check_express_with_none_order(self):
        """测试 None 订单号"""
        result = check_express(None)

        assert "未获取到有效订单号" in result or "无法查询" in result

    def test_get_express_company(self):
        """测试快递公司识别"""
        assert get_express_company("SF123456") == "顺丰速运"
        assert get_express_company("YT123456") == "圆通速递"
        assert get_express_company("ST123456") == "申通快递"
        assert get_express_company("ZT123456") == "中通快递"

    def test_parse_express_status(self):
        """测试物流信息解析"""
        raw_info = """
订单号：JD123456
物流状态：运输中
物流详情：包裹已到达北京
发货时间：2024-01-01
预计送达：2024-01-03
"""
        result = parse_express_status(raw_info)

        assert result["order_id"] == "JD123456"
        assert result["status"] == "运输中"
        assert result["detail"] == "包裹已到达北京"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
