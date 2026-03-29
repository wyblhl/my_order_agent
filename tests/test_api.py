# 单元测试 - API 接口
import pytest
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from main import app


@pytest.fixture
def client():
    """测试客户端"""
    return TestClient(app)


class TestChatAPI:
    """测试聊天接口"""

    def test_root(self, client):
        """测试根路径"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "欢迎" in data["message"]

    def test_health_check(self, client):
        """测试健康检查"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data

    def test_chat_valid_request(self, client):
        """测试有效聊天请求"""
        response = client.post("/chat", json={
            "user_id": "test123",
            "message": "你好"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "message" in data
        assert data["user_id"] == "test123"

    def test_chat_missing_user_id(self, client):
        """测试缺少 user_id"""
        response = client.post("/chat", json={
            "message": "你好"
        })
        assert response.status_code == 422  # 验证错误

    def test_chat_missing_message(self, client):
        """测试缺少 message"""
        response = client.post("/chat", json={
            "user_id": "test123"
        })
        assert response.status_code == 422


class TestMemoryAPI:
    """测试记忆接口"""

    def test_get_memory(self, client):
        """测试获取用户记忆"""
        user_id = "memory_test_user"

        # 先发送一条消息创建记忆
        client.post("/chat", json={
            "user_id": user_id,
            "message": "测试消息"
        })

        # 获取记忆
        response = client.get(f"/memory/{user_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["user_id"] == user_id

    def test_get_user_profile(self, client):
        """测试获取用户画像"""
        user_id = "profile_test_user"

        response = client.get(f"/users/{user_id}/profile")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["user_id"] == user_id


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
