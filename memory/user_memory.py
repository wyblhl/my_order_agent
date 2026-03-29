# 记忆模块（企业版）
# 负责：用户记忆的读写、对话历史管理（SQLite 存储）
import sqlite3
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from contextlib import contextmanager

# ============================================================
# 配置
# ============================================================
# 数据库路径（从环境变量读取或默认值）
DB_PATH = os.getenv("DATABASE_PATH", os.path.join(os.path.dirname(__file__), "../data/agent.db"))
MAX_CHAT_HISTORY = 5  # 保留最近 N 轮对话
MEMORY_VERSION = "3.0"  # 记忆格式版本

# 确保数据库目录存在
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# ============================================================
# 数据库初始化
# ============================================================
def init_db():
    """初始化数据库表结构"""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # 用户表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            order_id TEXT DEFAULT '',
            phone TEXT DEFAULT '',
            address TEXT DEFAULT '',
            preferences TEXT DEFAULT '{}',
            summary TEXT DEFAULT ''
        )
        """)

        # 对话历史表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            user_question TEXT NOT NULL,
            agent_answer TEXT NOT NULL,
            intent TEXT DEFAULT '其他咨询',
            sentiment TEXT DEFAULT '中性',
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
        """)

        # 元数据表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_metadata (
            user_id TEXT PRIMARY KEY,
            total_chats INTEGER DEFAULT 0,
            last_chat_at TEXT,
            common_issues TEXT DEFAULT '[]',
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
        """)

        # 创建索引
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_chat_user ON chat_history(user_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_chat_timestamp ON chat_history(timestamp)")

        conn.commit()


@contextmanager
def get_db_connection():
    """获取数据库连接（上下文管理器）"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 支持字典访问
    try:
        yield conn
    finally:
        conn.close()


# 初始化数据库
init_db()


# ============================================================
# 核心函数
# ============================================================
def get_user_memory(user_id: str) -> dict:
    """
    获取用户的记忆数据
    :param user_id: 用户唯一 ID
    :return: 用户的记忆字典
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # 查询用户信息
        cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        user_row = cursor.fetchone()

        # 如果没有用户，创建默认用户
        if not user_row:
            return create_default_memory(user_id)

        # 查询对话历史
        cursor.execute("""
            SELECT user_question, agent_answer, timestamp, intent, sentiment
            FROM chat_history
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        """, (user_id, MAX_CHAT_HISTORY))
        chat_rows = cursor.fetchall()

        # 查询元数据
        cursor.execute("SELECT * FROM user_metadata WHERE user_id = ?", (user_id,))
        metadata_row = cursor.fetchone()

        # 组装记忆字典
        memory = {
            "version": MEMORY_VERSION,
            "user_id": user_id,
            "profile": {
                "order_id": user_row["order_id"] or "",
                "phone": user_row["phone"] or "",
                "address": user_row["address"] or "",
                "preferences": json.loads(user_row["preferences"] or "{}")
            },
            "chat_history": [
                {
                    "user_question": row["user_question"],
                    "agent_answer": row["agent_answer"],
                    "timestamp": row["timestamp"],
                    "intent": row["intent"],
                    "sentiment": row["sentiment"]
                }
                for row in reversed(chat_rows)  # 恢复时间顺序
            ],
            "summary": user_row["summary"] or "",
            "metadata": {
                "total_chats": metadata_row["total_chats"] if metadata_row else 0,
                "last_chat_at": metadata_row["last_chat_at"] if metadata_row else None,
                "common_issues": json.loads(metadata_row["common_issues"] or "[]") if metadata_row else []
            }
        }

        return memory


def create_default_memory(user_id: str) -> dict:
    """
    创建默认记忆结构
    :param user_id: 用户 ID
    :return: 默认记忆字典
    """
    now = datetime.now().isoformat()

    with get_db_connection() as conn:
        cursor = conn.cursor()

        # 插入用户记录
        cursor.execute("""
            INSERT INTO users (user_id, created_at, updated_at, order_id, phone, address, preferences, summary)
            VALUES (?, ?, ?, '', '', '', '{}', '')
        """, (user_id, now, now))

        # 插入元数据记录
        cursor.execute("""
            INSERT INTO user_metadata (user_id, total_chats, last_chat_at, common_issues)
            VALUES (?, 0, NULL, '[]')
        """, (user_id,))

        conn.commit()

    return {
        "version": MEMORY_VERSION,
        "user_id": user_id,
        "created_at": now,
        "updated_at": now,
        "profile": {
            "order_id": "",
            "phone": "",
            "address": "",
            "preferences": {}
        },
        "chat_history": [],
        "summary": "",
        "metadata": {
            "total_chats": 0,
            "last_chat_at": None,
            "common_issues": []
        }
    }


def update_user_memory(user_id: str, new_memory: dict) -> None:
    """
    更新用户的记忆数据
    :param user_id: 用户 ID
    :param new_memory: 要更新的记忆内容
    """
    now = datetime.now().isoformat()

    with get_db_connection() as conn:
        cursor = conn.cursor()

        # 更新用户表
        if "profile" in new_memory:
            profile = new_memory["profile"]
            cursor.execute("""
                UPDATE users
                SET order_id = ?, phone = ?, address = ?, preferences = ?, updated_at = ?
                WHERE user_id = ?
            """, (
                profile.get("order_id", ""),
                profile.get("phone", ""),
                profile.get("address", ""),
                json.dumps(profile.get("preferences", {})),
                now,
                user_id
            ))

        # 更新摘要
        if "summary" in new_memory:
            cursor.execute("UPDATE users SET summary = ?, updated_at = ? WHERE user_id = ?",
                          (new_memory["summary"], now, user_id))

        conn.commit()


def add_chat_history(user_id: str, user_question: str, agent_answer: str,
                     intent: str = "其他咨询", sentiment: str = "中性") -> None:
    """
    新增对话历史到记忆里
    :param user_id: 用户 ID
    :param user_question: 用户问题
    :param agent_answer: 客服回答
    :param intent: 意图类型
    :param sentiment: 情绪类型
    """
    now = datetime.now().isoformat()

    with get_db_connection() as conn:
        cursor = conn.cursor()

        # 插入对话记录
        cursor.execute("""
            INSERT INTO chat_history (user_id, timestamp, user_question, agent_answer, intent, sentiment)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, now, user_question, agent_answer, intent, sentiment))

        # 清理旧记录，保留最近 N 条
        cursor.execute("""
            DELETE FROM chat_history
            WHERE user_id = ? AND id NOT IN (
                SELECT id FROM chat_history
                WHERE user_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            )
        """, (user_id, user_id, MAX_CHAT_HISTORY))

        # 更新元数据
        cursor.execute("""
            INSERT OR REPLACE INTO user_metadata (user_id, total_chats, last_chat_at, common_issues)
            VALUES (
                ?,
                COALESCE((SELECT total_chats FROM user_metadata WHERE user_id = ?), 0) + 1,
                ?,
                COALESCE((SELECT common_issues FROM user_metadata WHERE user_id = ?), '[]')
            )
        """, (user_id, user_id, now, user_id))

        conn.commit()


# ============================================================
# 高级功能
# ============================================================
def get_chat_summary(user_id: str) -> str:
    """获取对话摘要"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT summary FROM users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        return row["summary"] if row else ""


def update_chat_summary(user_id: str, summary: str) -> None:
    """更新对话摘要"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET summary = ? WHERE user_id = ?", (summary, user_id))
        conn.commit()


def get_user_profile(user_id: str) -> dict:
    """获取用户画像"""
    memory = get_user_memory(user_id)
    return memory.get("profile", {})


def add_user_preference(user_id: str, key: str, value: str) -> None:
    """添加用户偏好"""
    memory = get_user_memory(user_id)
    memory["profile"]["preferences"][key] = value
    update_user_memory(user_id, memory)


def get_common_issues(user_id: str) -> List[str]:
    """获取用户常见问题类型"""
    memory = get_user_memory(user_id)
    return memory.get("metadata", {}).get("common_issues", [])


def add_common_issue(user_id: str, issue_type: str) -> None:
    """添加常见问题类型"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO user_metadata (user_id, common_issues)
            VALUES (?, json_insert(COALESCE(
                (SELECT common_issues FROM user_metadata WHERE user_id = ?), '[]'), '$[#], ?'))
        """, (user_id, user_id, issue_type))
        conn.commit()


# ============================================================
# 别名（向后兼容）
# ============================================================
def load_memory(user_id: str) -> dict:
    """加载用户记忆（别名）"""
    return get_user_memory(user_id)


def save_memory(user_id: str, data: dict) -> None:
    """保存用户记忆（别名）"""
    update_user_memory(user_id, data)
