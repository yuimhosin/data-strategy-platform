# -*- coding: utf-8 -*-
"""
全球數據治理與行業洞察平台 - Streamlit 版
数据出境合规、全球公共数据探索、贸易与养老产业 AI 驱动见解
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import os
from data import (
    DATA_SOURCES,
    COMPLIANCE_PATHS,
    TRADE_DATA,
    AGING_DATA,
)

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from openai import OpenAI
    DEEPSEEK_AVAILABLE = True
except ImportError:
    DEEPSEEK_AVAILABLE = False

st.set_page_config(
    page_title="數據戰略 - 全球數據治理與行業洞察",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- DeepSeek 研究助手 ----------
def get_deepseek_client():
    api_key = os.getenv("DEEPSEEK_API_KEY", "")
    if not (DEEPSEEK_AVAILABLE and api_key):
        return None
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

def chat_with_deepseek(messages: list) -> str:
    client = get_deepseek_client()
    if not client:
        return "未配置 DEEPSEEK_API_KEY，请在 .env 或环境中设置。"
    system = "你是一個戰略數據治理和行業研究助手。你對全球公共數據、CAC數據出境法規以及AI在貿易和養老產業中的應用有深入的了解。請根據用戶的查詢提供專業、數據驅動的見解。用簡體中文回答。"
    try:
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "system", "content": system}, *messages],
            temperature=0.7,
        )
        return (resp.choices[0].message.content or "").strip()
    except Exception as e:
        return f"調用 DeepSeek 失敗：{e}"

# ---------- 儀表板 ----------
def render_dashboard():
    st.header("戰略概覽")
    st.caption("全球數據治理與行業情報")
    st.divider()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.subheader("全球貿易流向")
        st.caption("每月交易量 (指數)")
        df_trade = pd.DataFrame(TRADE_DATA)
        fig = px.bar(df_trade, x="name", y="value", text_auto=".0f")
        fig.update_layout(
            showlegend=False, margin=dict(t=20, b=40), height=280,
            xaxis_title="", yaxis_title="", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        )
        fig.update_traces(marker_color="#18181b")
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with col2:
        st.subheader("人口老齡化")
        st.caption("人口分佈 (%)")
        df_aging = pd.DataFrame(AGING_DATA)
        fig = px.pie(df_aging, values="value", names="name", hole=0.5)
        fig.update_traces(marker_colors=["#18181b", "#3f3f46", "#71717a"])
        fig.update_layout(margin=dict(t=20, b=20), height=280, showlegend=True)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with col3:
        st.subheader("合規狀態")
        st.caption("活動法規監測")
        st.success("CAC 2024 合規 — 活動中")
        st.warning("美國數據出口規則 — 待定")
        st.info("歐盟 GDPR 充分性 — 穩定")

    st.divider()
    st.subheader("最新研究見解")
    st.markdown(
        "從「數字化」向「智能化」的轉變是由公共數據資產化驅動的。"
        "主要研究結果表明，AI 每年可為全球經濟貢獻超過 7 萬億美元，"
        "在先進製造和養老產業中具有顯著影響。"
    )
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("**貿易革命**")
            st.caption("AI 驅動的實體匹配和供應鏈映射正在將貿易摩擦減少 25%。")
    with c2:
        with st.container(border=True):
            st.markdown("**精準護理**")
            st.caption("將人口統計數據與 AI 相結合，可使養老產業的風險干預提高 38%。")

# ---------- 合規中心 ----------
def render_compliance():
    st.header("合規導航")
    st.caption("CAC 數據出境規定 (2024-2025)")
    st.divider()

    st.subheader("監管框架")
    st.caption("合規路徑")
    df = pd.DataFrame(COMPLIANCE_PATHS)
    st.dataframe(
        df[["type", "threshold", "requirement", "description"]],
        column_config={
            "type": "數據類型",
            "threshold": "閾值",
            "requirement": "要求",
            "description": "描述",
        },
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("豁免場景")
        st.caption("商業背景")
        for item in ["跨境購物和送貨", "國際匯款", "機票和酒店預訂", "簽證辦理服務", "跨境人力資源管理"]:
            st.markdown(f"- {item}")
    with c2:
        st.subheader("自貿區負面清單")
        st.caption("自貿區優勢")
        st.markdown("北京、上海和廣東等地區實施了「負面清單」。清單之外的數據可以在區內自由流動。")
        st.write("汽車 · 醫藥 · 零售 · 民航 · 再保險")

# ---------- 數據探索 ----------
def render_explorer():
    st.header("全球數據探索")
    st.caption("精選高質量公共數據源")
    st.divider()

    categories = ["全部", "贸易", "经济", "人口", "健康"]
    choice = st.radio("類別", categories, horizontal=True, key="explorer_cat")
    if choice == "全部":
        sources = DATA_SOURCES
    else:
        sources = [s for s in DATA_SOURCES if s["category"] == choice]

    for s in sources:
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.caption(s["category"])
                st.markdown(f"**{s['name']}**")
                st.caption(s["provider"])
            with col2:
                st.metric("質量", s["qualityScore"])
            st.markdown(s["description"])
            st.link_button("訪問數據", s["url"], type="secondary")

# ---------- 行業解決方案 ----------
def render_industry():
    st.header("行業解決方案")
    st.caption("貿易與養老產業的 AI 驅動應用")
    st.divider()

    tab_trade, tab_elderly = st.tabs(["全球貿易與物流", "養老產業與人口統計"])

    with tab_trade:
        st.subheader("供應鏈映射")
        st.info("交互式貿易路線可視化")
        c1, c2 = st.columns(2)
        with c1:
            st.metric("實體匹配", "95% 準確率")
        with c2:
            st.metric("風險檢測", "實時")
        st.subheader("貿易情報 · 平台對比")
        st.markdown("- **Panjiva (S&P Global)**：最適合深度實體匹配和供應鏈映射。")
        st.markdown("- **ImportGenius**：最適合美國市場滲透，易於使用。")
        st.markdown("- **上海騰道 (Tendata)**：最適合銷售自動化和 CRM 集成。")

    with tab_elderly:
        st.subheader("選址助手")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("老齡化指數", "高")
        with c2:
            st.metric("可支配收入", "1.2萬/年")
        with c3:
            st.metric("醫療密度", "3.2/km²")
        st.caption("人口統計熱力圖可視化")
        st.subheader("護理 AI 模塊 · 運營效率")
        st.markdown("- **需求預測**：預測床位佔用率和人員配備需求。")
        st.markdown("- **跌倒風險檢測**：AI 行為分析，用於早期干預。")
        st.markdown("- **個性化康復**：基於健康數據的動態恢復計劃。")

# ---------- 研究 AI ----------
def render_ai():
    st.header("研究助手")
    st.caption("AI 驅動的戰略見解 (DeepSeek)")
    st.divider()

    if "ai_messages" not in st.session_state:
        st.session_state["ai_messages"] = []

    for msg in st.session_state["ai_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt = st.chat_input("輸入您的研究查詢...")
    if prompt:
        st.session_state["ai_messages"].append({"role": "user", "content": prompt})
        with st.chat_message("assistant"):
            with st.spinner("AI 正在思考..."):
                history = [{"role": m["role"], "content": m["content"]} for m in st.session_state["ai_messages"]]
                reply = chat_with_deepseek(history)
            st.markdown(reply)
        st.session_state["ai_messages"].append({"role": "assistant", "content": reply})
        st.rerun()

# ---------- 主程序 ----------
def main():
    st.sidebar.title("數據戰略")
    st.sidebar.caption("全球數據治理與行業洞察平台")
    st.sidebar.divider()

    nav = st.sidebar.radio(
        "導航",
        ["儀表板", "合規中心", "數據探索", "行業解決方案", "研究 AI"],
        label_visibility="collapsed",
    )
    st.sidebar.divider()
    st.sidebar.success("所有系統運行正常")

    if nav == "儀表板":
        render_dashboard()
    elif nav == "合規中心":
        render_compliance()
    elif nav == "數據探索":
        render_explorer()
    elif nav == "行業解決方案":
        render_industry()
    else:
        render_ai()

if __name__ == "__main__":
    main()
