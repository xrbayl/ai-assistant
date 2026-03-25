# 🤖 AI 智能助手 – 基于 LangChain 和 DeepSeek

一个支持天气查询、时间查询、多轮对话的 AI 助手，通过 Streamlit 提供 Web 界面。

## ✨ 功能
- 🌤️ **实时天气查询**：调用高德地图 API，返回温度、湿度、最高/最低温度
- 🕒 **当前时间获取**：一键获取系统时间
- 🧠 **多轮对话记忆**：记住上下文，支持连续追问（例如“那上海呢”）
- ⚡ **快速响应**：平均响应时间 < 5 秒

## 🛠️ 技术栈
- Python 3.10+
- LangChain / LangGraph – Agent 构建与状态管理
- DeepSeek API – 大语言模型（`deepseek-chat`）
- 高德地图 API – 天气数据
- Streamlit – Web 界面

## 🚀 如何运行

1. **克隆仓库**
   ```bash
   git clone https://github.com/你的用户名/ai-assistant.git
   cd ai-assistant
