# 🔑 API 配置指南

> 解决 401 认证失败问题

---

## ❌ 当前问题

```
401 Client Error: Unauthorized
Invalid API-key provided.
```

**原因：** API Key 无效或端点不正确

---

## ✅ 解决方案

### 步骤 1：登录百炼控制台

访问：https://bailian.console.aliyun.com/

### 步骤 2：获取 API 端点

#### 方式 A：使用已有应用

1. 进入 **应用管理** → **我的应用**
2. 找到你的应用（或创建一个新应用）
3. 点击 **API 调用** 或 **接入应用**
4. 复制 **API 端点 URL**，格式类似：
   ```
   https://dashscope.aliyuncs.com/api/v1/apps/a8d0c2e5-xxxx-xxxx-xxxx-xxxxxxxxxxxx/completion
   ```

#### 方式 B：直接使用模型 API

1. 进入 **模型广场** → 选择 **通义千问**
2. 点击 **立即调用**
3. 复制 API 端点：
   ```
   https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions
   ```

### 步骤 3：获取/创建 API Key

1. 进入 **API Key 管理**：https://bailian.console.aliyun.com/apiKey
2. 点击 **创建新的 API Key**
3. 确保权限包含：
   - ✅ 通义千问
   - ✅ 模型调用
4. 复制 API Key（格式：`sk-xxxxxxxxxxxxxxxx`）

### 步骤 4：更新配置

编辑 `core/agent_core.py`：

```python
# 替换为你从百炼控制台复制的 API Key
DASHSCOPE_API_KEY = "sk-你的新 API Key"

# 替换为你从百炼控制台复制的 API 端点
API_URL = "https://dashscope.aliyuncs.com/api/v1/apps/你的应用 ID/completion"
# 或者
API_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
```

### 步骤 5：测试

```bash
cd C:\Users\王岳斌\Desktop\my_order_agent
python test_api.py
```

**预期输出：**
```
✅ API 调用成功！
AI 回复：测试成功
```

---

## 🔍 常见问题

### Q1: 401 错误
**原因：** API Key 无效或过期  
**解决：** 重新创建 API Key

### Q2: 404 错误
**原因：** API 端点 URL 错误  
**解决：** 从百炼控制台复制正确的端点

### Q3: 超时错误
**原因：** 网络问题或端点不可达  
**解决：** 检查网络连接，或更换端点

### Q4: 权限不足
**原因：** API Key 没有对应模型权限  
**解决：** 在百炼控制台给 API Key 添加权限

---

## 📞 获取帮助

如遇到问题：
1. 查看百炼官方文档：https://help.aliyun.com/zh/model-studio/
2. 运行诊断工具：`python diagnose_api.py`
3. 查看日志：`logs/agent_workflow.log`

---

_最后更新：2026-03-29_
