# AI 智能助手 – 基于 LangChain 和 DeepSeek

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![LangChain](https://img.shields.io/badge/LangChain-0.3+-green.svg)](https://python.langchain.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-red.svg)](https://streamlit.io/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

一个开箱即用的智能助手，支持**天气查询**、**时间获取**和**多轮对话**。基于 LangChain 构建，接入 DeepSeek 大模型和高德地图 API，通过 Streamlit 提供简洁的 Web 界面。

---

## 快速开始

### 1. 克隆仓库

git clone https://github.com/xrbayl/ai-assistant.git
cd ai-assistant

### 2. 安装依赖

pip install -r requirements.txt

### 3. 配置 API 密钥
在项目根目录创建 `.streamlit/secrets.toml`，填入你的密钥：

DEEPSEEK_API_KEY = "sk-xxx"
AMAP_API_KEY = "你的高德Key"

### 4. 启动应用

streamlit run agent_web_ds.py

浏览器会自动打开 `http://localhost:8501`，即可开始对话。

## 核心功能
🌤️ 实时天气
调用高德地图 API，返回当前温度、湿度、天气状况，以及当天的最高/最低温度。

🕒 当前时间
一键获取系统本地时间。

🧠 多轮对话记忆
记住上下文，支持连续追问。例如问完“深圳天气”，接着说“那上海呢”，助手会自动理解并查询上海天气。

⚡ 快速响应
通过模型优化和接口合并，平均响应时间从 20 秒降至 5 秒以内。

## 技术栈
组件	说明
Python 3.10+	开发语言
LangChain	Agent 框架，实现工具调用与对话管理
LangGraph	状态图编排，支持多轮工具循环
DeepSeek	大语言模型（deepseek-chat）
高德地图 API	天气数据来源
Streamlit	Web 界面，侧边栏实时统计响应时间
## 运行截图
（此处可放一张对话截图，建议上传后替换路径）

## 项目亮点
模型选型优化：从 deepseek-reasoner 切换为 deepseek-chat，减少不必要的内部推理，响应速度提升 75%。

接口合并：高德天气 API 一次请求同时获取实时和预报数据，减少网络开销。

上下文理解：用正则表达式处理“那XX呢”的简略追问，无需模型额外推理，交互更自然。

缓存机制：使用 functools.lru_cache 缓存同一城市的天气查询结果，避免重复请求。

安全配置：API Key 通过 st.secrets 或 .env 管理，不提交到仓库。

## 如何添加新工具
项目已预留工具扩展接口，只需三步：

在 tools 列表中添加工具定义（参照 get_weather 的格式）。

实现对应的函数（使用 @tool 装饰器）。

在系统提示中说明新工具的用途。

详细示例可参考 agent_web_ds.py 中的天气工具实现。
