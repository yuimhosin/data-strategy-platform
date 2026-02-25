# -*- coding: utf-8 -*-
"""
全球数据治理与行业洞察平台 - Streamlit 版
数据出境合规、全球公共数据探索、贸易与养老产业 AI 驱动见解
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import os
import time
from data import (
    DATA_SOURCES,
    COMPLIANCE_PATHS,
    TRADE_DATA,
    AGING_DATA,
)
from live_data import get_live_news, get_live_datasets, get_map_data_aging, get_map_data_trade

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
    page_title="数据战略 - 全球数据治理与行业洞察",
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
    system = "你是一个战略数据治理和行业研究助手。你对全球公共数据、CAC数据出境法规以及AI在贸易和养老产业中的应用有深入的了解。请根据用户的查询提供专业、数据驱动的见解。用简体中文回答。"
    try:
        resp = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "system", "content": system}, *messages],
            temperature=0.7,
        )
        return (resp.choices[0].message.content or "").strip()
    except Exception as e:
        return f"调用 DeepSeek 失败：{e}"

# ---------- 仪表板 ----------
def render_dashboard():
    st.header("战略概览")
    st.caption("全球数据治理与行业情报")
    st.divider()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.subheader("全球贸易流向")
        st.caption("每月交易量 (指数)")
        df_trade = pd.DataFrame(TRADE_DATA)
        fig = px.bar(df_trade, x="name", y="value", text_auto=".0f")
        fig.update_layout(
            showlegend=False, margin=dict(t=20, b=40), height=280,
            xaxis_title="", yaxis_title="", plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        )
        fig.update_traces(marker_color="#18181b")
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with col2:
        st.subheader("人口老龄化")
        st.caption("人口分布 (%)")
        df_aging = pd.DataFrame(AGING_DATA)
        fig = px.pie(df_aging, values="value", names="name", hole=0.5)
        fig.update_traces(marker_colors=["#18181b", "#3f3f46", "#71717a"])
        fig.update_layout(margin=dict(t=20, b=20), height=280, showlegend=True)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with col3:
        st.subheader("合规状态")
        st.caption("活动法规监测")
        st.success("CAC 2024 合规 — 活动中")
        st.warning("美国数据出口规则 — 待定")
        st.info("欧盟 GDPR 充分性 — 稳定")

    st.divider()
    st.subheader("最新研究见解")
    st.markdown(
        "从「数字化」向「智能化」的转变是由公共数据资产化驱动的。"
        "主要研究结果表明，AI 每年可为全球经济贡献超过 7 万亿美元，"
        "在先进制造和养老产业中具有显著影响。"
    )
    c1, c2 = st.columns(2)
    with c1:
        with st.container(border=True):
            st.markdown("**贸易革命**")
            st.caption("AI 驱动的实体匹配和供应链映射正在将贸易摩擦减少 25%。")
    with c2:
        with st.container(border=True):
            st.markdown("**精准护理**")
            st.caption("将人口统计数据与 AI 相结合，可使养老产业的风险干预提高 38%。")

    # ---------- 实时新闻与数据集 ----------
    st.divider()
    st.subheader("📰 实时数据新闻")
    st.caption("来自开放数据与数据治理相关 RSS，约 5 分钟更新一次")
    try:
        news = st.cache_data(ttl=300)(get_live_news)(12)
        if news:
            for i, n in enumerate(news[:8]):
                with st.container(border=True):
                    st.markdown(f"**[{n['title']}]({n['link']})**")
                    st.caption(f"{n['source']} · {n.get('published', '')[:16]}")
                    if n.get("summary"):
                        st.write(n["summary"][:150] + ("…" if len(n.get("summary", "")) > 150 else ""))
        else:
            st.info("暂无新闻，请稍后刷新或检查网络。")
    except Exception as e:
        st.warning(f"加载新闻时出错：{e}")

    st.divider()
    st.subheader("📦 最新数据集")
    st.caption("来自 data.gov 与世界银行开放数据，约 5 分钟更新一次")
    try:
        dg_list, wb_list = st.cache_data(ttl=300)(get_live_datasets)(6, 6)
        col_dg, col_wb = st.columns(2)
        with col_dg:
            st.markdown("**data.gov**")
            if dg_list:
                for d in dg_list[:6]:
                    st.markdown(f"- [{d['title']}]({d['url']})")
                    st.caption(f"{d.get('organization', '')} · 更新 {d.get('metadata_modified', '')}")
            else:
                st.caption("暂无")
        with col_wb:
            st.markdown("**世界银行数据源**")
            if wb_list:
                for d in wb_list[:6]:
                    st.markdown(f"- **{d['title']}** ({d.get('code', '')})")
                    st.caption(f"更新 {d.get('metadata_modified', '')}")
            else:
                st.caption("暂无")
    except Exception as e:
        st.warning(f"加载数据集时出错：{e}")

# ---------- 合规中心 ----------
def render_compliance():
    st.header("合规导航")
    st.caption("CAC 数据出境规定 (2024-2025)")
    st.divider()

    st.subheader("监管框架")
    st.caption("合规路径")
    df = pd.DataFrame(COMPLIANCE_PATHS)
    st.dataframe(
        df[["type", "threshold", "requirement", "description"]],
        column_config={
            "type": "数据类型",
            "threshold": "阈值",
            "requirement": "要求",
            "description": "描述",
        },
        use_container_width=True,
        hide_index=True,
    )

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("豁免场景")
        st.caption("商业背景")
        for item in ["跨境购物和送货", "国际汇款", "机票和酒店预订", "签证办理服务", "跨境人力资源管理"]:
            st.markdown(f"- {item}")
    with c2:
        st.subheader("自贸区负面清单")
        st.caption("自贸区优势")
        st.markdown("北京、上海和广东等地区实施了「负面清单」。清单之外的数据可以在区内自由流动。")
        st.write("汽车 · 医药 · 零售 · 民航 · 再保险")

# ---------- 数据探索 ----------
def render_explorer():
    st.header("全球数据探索")
    st.caption("精选高质量公共数据源")
    st.divider()

    categories = ["全部", "贸易", "经济", "人口", "健康"]
    choice = st.radio("类别", categories, horizontal=True, key="explorer_cat")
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
                st.metric("质量", s["qualityScore"])
            st.markdown(s["description"])
            st.link_button("访问数据", s["url"], type="secondary")

# ---------- 行业解决方案 ----------
def _draw_choropleth(df_map: pd.DataFrame, z_col: str, title: str, colorbar_title: str, color_scale: str = "Blues"):
    """绘制世界地图 choropleth（ISO3）。"""
    if df_map is None or df_map.empty:
        return
    fig = go.Figure(data=go.Choropleth(
        locations=df_map["iso3"],
        z=df_map[z_col],
        text=df_map["country"],
        hovertemplate="%{text}<br>%{z:.1f}<extra></extra>",
        colorscale=color_scale,
        autocolorscale=False,
        showscale=True,
        colorbar_title=colorbar_title,
    ))
    fig.update_layout(
        title=title,
        geo=dict(showframe=False, showcoastlines=True, projection_type="natural earth"),
        margin=dict(l=0, r=0, t=40, b=0),
        height=420,
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def render_industry():
    st.header("行业解决方案")
    st.caption("贸易与养老产业的 AI 驱动应用（地图数据默认从网络获取）")
    st.divider()

    tab_trade, tab_elderly = st.tabs(["全球贸易与物流", "养老产业与人口统计"])

    with tab_trade:
        st.subheader("供应链映射 · 出口占 GDP 分布")
        st.caption("数据来源：世界银行 API（NE.EXP.GNFS.ZS），约 1 小时更新；网络不可用时显示示例数据")
        try:
            trade_map = get_map_data_trade()
            if trade_map:
                df_trade = pd.DataFrame(trade_map)
                _draw_choropleth(
                    df_trade, "value",
                    "各国商品与服务出口占 GDP 比重（2023）",
                    "出口占GDP(%)",
                    color_scale="Greens",
                )
            else:
                st.warning("暂未获取到贸易地图数据，请检查网络或稍后刷新。")
        except Exception as e:
            st.warning(f"加载贸易地图数据失败：{e}")
        st.subheader("贸易情报 · 平台对比")
        c1, c2 = st.columns(2)
        with c1:
            st.metric("实体匹配", "95% 准确率")
        with c2:
            st.metric("风险检测", "实时")
        st.markdown("- **Panjiva (S&P Global)**：最适合深度实体匹配和供应链映射。")
        st.markdown("- **ImportGenius**：最适合美国市场渗透，易于使用。")
        st.markdown("- **上海腾道 (Tendata)**：最适合销售自动化和 CRM 集成。")

    with tab_elderly:
        st.subheader("选址助手 · 人口老龄化分布")
        st.caption("数据来源：世界银行 API（65 岁及以上人口占比），约 1 小时更新；网络不可用时显示示例数据")
        try:
            aging_map = get_map_data_aging()
            if aging_map:
                df_aging = pd.DataFrame(aging_map)
                _draw_choropleth(
                    df_aging, "value",
                    "各国 65 岁及以上人口占比（2023）",
                    "65岁+人口占比(%)",
                    color_scale="Reds",
                )
            else:
                st.warning("暂未获取到老龄化地图数据，请检查网络或稍后刷新。")
        except Exception as e:
            st.warning(f"加载老龄化地图数据失败：{e}。请刷新页面重试。")
        st.subheader("选址指标示例")
        st.caption("养老项目选址常用指标及参考区间，可根据目标城市/区域填报或从统计年鉴、卫健委数据获取。")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("老龄化指数", "高", help="65岁及以上人口占比或老年抚养比")
            st.caption("**说明**：65岁+人口/总人口；≥14% 为高龄化，≥20% 为深度老龄化。")
            st.caption("**参考**：一线城市 14–18%，部分地市 18–22%。")
        with c2:
            st.metric("可支配收入", "1.2万/年", help="城镇居民人均可支配收入")
            st.caption("**说明**：年人均可支配收入（万元），影响支付能力。")
            st.caption("**参考**：目标区域 ≥ 当地城镇人均 1.0–1.2 倍更宜高端项目。")
        with c3:
            st.metric("医疗密度", "3.2/km²", help="每平方公里医疗机构/床位数")
            st.caption("**说明**：三甲/二甲医院、社区卫生中心覆盖与车程。")
            st.caption("**参考**：15 分钟车程内有二级以上医院更利于医养结合。")
        st.markdown("---")
        st.markdown("**更多选址相关指标**")
        col_a, col_b = st.columns(2)
        with col_a:
            with st.container(border=True):
                st.markdown("""
| 指标 | 含义 | 参考区间 |
|------|------|----------|
| 老年抚养比 | 65+人口/劳动年龄人口 | 15%–25% 适宜布局 |
| 人均养老床位数 | 每千名老人床位数 | 35–50 张/千老人 |
| 护理人员密度 | 持证护理员/百床 | ≥2 人/百床 |
""")
        with col_b:
            with st.container(border=True):
                st.markdown("""
| 指标 | 含义 | 参考区间 |
|------|------|----------|
| 交通便利度 | 地铁/公交站点 1km 内 | 有轨交或主干道 |
| 土地/租金成本 | 楼面地价或年租金 | 按城市等级评估 |
| 政策支持 | 养老用地/补贴/医保对接 | 查当地民政、卫健 |
""")
        st.subheader("护理 AI 模块 · 运营效率")
        st.markdown("- **需求预测**：预测床位占用率和人员配备需求。")
        st.markdown("- **跌倒风险检测**：AI 行为分析，用于早期干预。")
        st.markdown("- **个性化康复**：基于健康数据的动态恢复计划。")

# ---------- 研究 AI ----------
def render_ai():
    st.header("研究助手")
    st.caption("AI 驱动的战略见解 (DeepSeek)")
    st.divider()

    if "ai_messages" not in st.session_state:
        st.session_state["ai_messages"] = []

    for msg in st.session_state["ai_messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt = st.chat_input("输入您的研究查询...")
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
    st.sidebar.title("数据战略")
    st.sidebar.caption("全球数据治理与行业洞察平台")
    st.sidebar.divider()

    nav = st.sidebar.radio(
        "导航",
        ["仪表板", "合规中心", "数据探索", "行业解决方案", "研究 AI"],
        label_visibility="collapsed",
    )
    st.sidebar.divider()
    st.sidebar.success("所有系统运行正常")

    # 实时更新：自动刷新
    auto_refresh = st.sidebar.checkbox("启用自动刷新", value=False, help="开启后页面将按间隔自动重新加载，以显示最新数据")
    refresh_interval = 30
    if auto_refresh:
        refresh_interval = st.sidebar.selectbox(
            "刷新间隔",
            [10, 30, 60, 120],
            format_func=lambda x: f"{x} 秒" if x < 60 else f"{x // 60} 分钟",
            index=1,
        )
        st.sidebar.caption(f"每 {refresh_interval} 秒刷新一次")

    if nav == "仪表板":
        render_dashboard()
    elif nav == "合规中心":
        render_compliance()
    elif nav == "数据探索":
        render_explorer()
    elif nav == "行业解决方案":
        render_industry()
    else:
        render_ai()

    # 若开启自动刷新，等待后重新运行以更新页面
    if auto_refresh and refresh_interval > 0:
        st.sidebar.caption(f"⏱ {refresh_interval} 秒后自动刷新…")
        time.sleep(refresh_interval)
        st.rerun()

if __name__ == "__main__":
    main()
