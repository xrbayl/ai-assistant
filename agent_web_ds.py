from functools import lru_cache
import streamlit as st
import os
import time
from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek   # 需要先安装 langchain-deepseek
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from datetime import datetime
import requests
import langchain
import re

#配置常量
TEMPERATURE = 0.7
MAX_TOKENS = 256
# 加载环境变量
langchain.debug = False
load_dotenv()
# 使用新的 DeepSeek API Key 环境变量（建议在 .env 中设置 DEEPSEEK_API_KEY）
deepseek_api_key = os.getenv("DEEPSEEK_API_KEY")   # 换成你的 DeepSeek Key 环境变量名
# DeepSeek 官方 API 地址固定，无需从环境变量读取
deepseek_base_url = "https://api.deepseek.com"

# ---------- 工具定义 ----------
@tool(description="获取指定城市的天气，包括实时温度、天气状况，以及当天的最高/最低温度。")
@lru_cache(maxsize=20)
def get_weather(city: str) -> str:
    start_total = time.time()
    amap_key = st.secrets["AMAP_API_KEY"]
    max_retries = 2
    for attempt in range(max_retries + 1):
        try:
            # 实时接口
            realtime_url = f"https://restapi.amap.com/v3/weather/weatherInfo?key={amap_key}&city={city}&extensions=base"
            realtime_resp = requests.get(realtime_url, timeout=10).json()
            # 预报接口
            forecast_url = f"https://restapi.amap.com/v3/weather/weatherInfo?key={amap_key}&city={city}&extensions=all"
            forecast_resp = requests.get(forecast_url, timeout=10).json()

            # 检查状态
            if realtime_resp.get("status") != "1":
                return f"无法获取 {city} 的实时天气，请稍后再试。"
            if forecast_resp.get("status") != "1":
                return f"无法获取 {city} 的天气预报，请稍后再试。"

            # 安全取实时数据
            live = realtime_resp.get("lives", [{}])[0]
            if not live:
                return f"无法解析 {city} 的实时天气数据。"
            weather = live.get('weather', '未知')
            temp = live.get('temperature', '?')
            humidity = live.get('humidity', '?')

            # 安全取预报数据（当天）
            forecasts = forecast_resp.get("forecasts", [{}])[0].get("casts", [{}])
            if not forecasts:
                return f"无法解析 {city} 的天气预报数据。"
            forecast = forecasts[0]
            max_temp = forecast.get('daytemp', '?')
            min_temp = forecast.get('nighttemp', '?')

            result = (f"{city}：当前天气{weather}，温度{temp}℃，湿度{humidity}%，"
                      f"最高温度{max_temp}℃，最低温度{min_temp}℃")
            print(f"工具总耗时: {time.time() - start_total:.2f}秒")
            return result

        except Exception as e:
            if attempt < max_retries:
                time.sleep(1)
                continue
            else:
                print(f"高德API错误: {e}")
                return "天气查询服务暂时不可用，请稍后再试。"

@tool
def get_current_time() -> str:
    """获取当前时间。"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# 系统提示
SYSTEM_PROMPT = """你是一个工具助手。用户问天气就调用get_weather并原样返回结果；问时间就调用get_current_time并原样返回结果。

上下文理解规则：
- 如果用户刚刚问过天气，然后说“那XX呢”，那么XX应该理解为城市名，你应该继续调用get_weather。
- 如果用户刚刚问过时间，然后说“那XX呢”，那么XX应该理解为城市名，但时间查询不需要城市，所以你应该询问用户具体想问什么。

示例：
用户：深圳天气怎么样
助手：深圳：当前天气多云...
用户：那东莞呢
助手：（此时应该调用get_weather("东莞")）

禁止自行回答，禁止修改数据。"""

# ---------- 初始化模型（DeepSeek 官方版本）----------
llm =  ChatDeepSeek(
    model="deepseek-chat",          # 使用 DeepSeek V3 模型
    api_key=deepseek_api_key,
    api_base=deepseek_base_url,
    temperature=TEMPERATURE,                 # 根据官方文档，通用对话建议 1.3
    max_tokens=MAX_TOKENS                   # 可选，控制回答长度
)

# 创建记忆检查点
checkpointer = InMemorySaver()

# 创建 Agent
agent = create_agent(
    model=llm,
    system_prompt=SYSTEM_PROMPT,
    tools=[get_weather, get_current_time],
    checkpointer=checkpointer
)

# ---------- Streamlit 界面 ----------
try:
    st.set_page_config(page_title="我的 AI 助手", page_icon="🤖")
    st.title("🤖 我的 AI 助手")

    # 初始化 Session State
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.thread_id = "web_user"
    if "response_times" not in st.session_state:
        st.session_state.response_times = []

    # ---------- 侧边栏统计 ----------
    st.sidebar.title("📈 性能统计")
    avg_metric = st.sidebar.empty()
    count_metric = st.sidebar.empty()

    def update_stat_display():
        if st.session_state.response_times:
            avg_time = sum(st.session_state.response_times) / len(st.session_state.response_times)
            count = len(st.session_state.response_times)
            avg_metric.metric("平均响应时间", f"{avg_time:.2f} 秒")
            count_metric.metric("对话次数", count)
        else:
            avg_metric.metric("平均响应时间", "无数据")
            count_metric.metric("对话次数", 0)

    update_stat_display()

    # 显示历史消息
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("你有什么问题？", key="main_chat_input"):
        # 上下文处理：如果上一轮是天气查询，且当前输入是“那XX呢”，自动补全为“XX天气怎么样”
        if st.session_state.messages:
            last_msg = st.session_state.messages[-1]
            # 检查上一轮是否是助手回复了天气信息
            if last_msg.get("role") == "assistant" and "天气" in last_msg.get("content", ""):
                import re

                match = re.match(r"^那(.+?)呢$", prompt)
                if match:
                    city = match.group(1).strip()
                    prompt = f"{city}天气怎么样"
        # 在调用 agent 之前，先检查是否是跨城市时间查询
        if re.search(r"时间$", prompt) and not re.search(r"现在|当前|本地", prompt):
            # 简单判断：如果问“XX时间”且不是“现在时间”，就拦截
            with st.chat_message("assistant"):
                st.markdown("抱歉，我目前只能获取本地时间，无法查询其他城市的时间。")
            st.session_state.messages.append(
                {"role": "assistant", "content": "抱歉，我目前只能获取本地时间，无法查询其他城市的时间。"})
            st.stop()
        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("assistant"):
            with st.spinner("思考中..."):
                start_time = time.time()
                response = agent.invoke(
                    {"messages": [{"role": "user", "content": prompt}]},
                    config={"configurable": {"thread_id": st.session_state.thread_id}}
                )
                end_time = time.time()
                elapsed = end_time - start_time
                st.session_state.response_times.append(elapsed)

                answer = response['messages'][-1].content
                st.markdown(answer)
                st.caption(f"⏱️ 响应时间：{elapsed:.2f} 秒")

        st.session_state.messages.append({"role": "assistant", "content": answer})
        update_stat_display()
except Exception as e:
    st.error(f"程序出错了:{e}")
    st.stop