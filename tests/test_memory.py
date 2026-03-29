# 单元测试 - 记忆模块
import pytest
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from memory.user_memory import (
    get_user_memory,
    update_user_memory,
    add_chat_history,
    create_default_memory,
    init_db,
    DB_PATH
)


class TestUserMemory:
    """测试用户记忆模块"""

    @pytest.fixture
    def test_user_id(self):
        """测试用户 ID"""
        return "test_user_001"

    @pytest.fixture(autouse=True)
    def setup_db(self):
        """每个测试前初始化数据库"""
        init_db()
        yield
        # 清理测试数据
        if os.path.exists(DB_PATH):
            os.remove(DB_PATH)

    def test_create_default_memory(self, test_user_id):
        """测试创建默认记忆"""
        memory = create_default_memory(test_user_id)

        assert memory["user_id"] == test_user_id
        assert memory["version"] == "3.0"
        assert memory["profile"]["order_id"] == ""
        assert memory["chat_history"] == []
        assert memory["metadata"]["total_chats"] == 0

    def test_get_user_memory_new_user(self, test_user_id):
        """测试获取新用户记忆"""
        memory = get_user_memory(test_user_id)

        assert memory["user_id"] == test_user_id
        assert memory["profile"]["order_id"] == ""
        assert len(memory["chat_history"]) == 0

    def test_add_chat_history(self, test_user_id):
        """测试添加对话历史"""
        # 添加 3 条对话
        for i in range(3):
            add_chat_history(
                test_user_id,
                f"问题 {i}",
                f"回答 {i}",
                intent="物流查询",
                sentiment="中性"
            )

        memory = get_user_memory(test_user_id)

        assert len(memory["chat_history"]) == 3
        assert memory["chat_history"][0]["user_question"] == "问题 0"
        assert memory["metadata"]["total_chats"] == 3

    def test_chat_history_limit(self, test_user_id):
        """测试对话历史数量限制"""
        # 添加 10 条对话（超过限制 5 条）
        for i in range(10):
            add_chat_history(
                test_user_id,
                f"问题 {i}",
                f"回答 {i}"
            )

        memory = get_user_memory(test_user_id)

        # 应该只保留最近 5 条
        assert len(memory["chat_history"]) == 5
        assert memory["chat_history"][0]["user_question"] == "问题 5"

    def test_update_user_profile(self, test_user_id):
        """测试更新用户信息"""
        update_user_memory(test_user_id, {
            "profile": {
                "order_id": "JD123456",
                "phone": "13800138000"
            }
        })

        memory = get_user_memory(test_user_id)

        assert memory["profile"]["order_id"] == "JD123456"
        assert memory["profile"]["phone"] == "13800138000"

    def test_concurrent_users(self):
        """测试多用户并发"""
        user_ids = ["user_a", "user_b", "user_c"]

        # 为每个用户创建记忆
        for uid in user_ids:
            memory = get_user_memory(uid)
            memory["profile"]["order_id"] = f"ORDER_{uid}"
            update_user_memory(uid, memory)

        # 验证每个用户数据独立
        for uid in user_ids:
            memory = get_user_memory(uid)
            assert memory["profile"]["order_id"] == f"ORDER_{uid}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
