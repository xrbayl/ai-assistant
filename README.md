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

### 1. 克隆仓库
```bash
git clone https://github.com/xrbayl/ai-assistant.git
cd ai-assistant

### 2. 安装依赖
bash
pip install -r requirements.txt

### 3. 配置API密钥
在项目根目录创建 .streamlit/secrets.toml，填入你的密钥：
toml
DEEPSEEK_API_KEY = "sk-xxx"
AMAP_API_KEY = "你的高德Key"

### 4. 运行应用
bash
streamlit run agent_web_ds.py

🎯 项目亮点
优化响应速度：通过将 DeepSeek 模型从 deepseek-reasoner 切换为 deepseek-chat，并合并高德 API 调用，响应时间从 20 秒降至 5 秒以内。

上下文理解：用正则表达式处理“那XX呢”的连续追问，提升用户体验。

工具调用：封装高德天气 API 和系统时间，Agent 可自动选择工具并返回结构化数据。
