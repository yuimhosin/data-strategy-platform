from __future__ import annotations

"""
实时数据与地图数据模块

- get_live_news：获取与数据治理 / 开放数据相关的 RSS 新闻（失败时返回空列表）
- get_live_datasets：从 data.gov 与世界银行获取最新数据集列表（失败时返回空列表或静态示例）
- get_map_data_aging：获取各国 65 岁及以上人口占比（世界银行 API，失败时使用静态回退）
- get_map_data_trade：获取各国出口占 GDP 比重（世界银行 API，失败时使用静态回退）
"""

from typing import Any, Dict, List, Tuple
import json
import time
import xml.etree.ElementTree as ET
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError


# ---------- 通用 HTTP 工具 ----------

def _fetch_url(url: str, timeout: int = 10) -> str | None:
    """简单的 HTTP GET 封装，返回文本，失败时返回 None。"""
    try:
        req = Request(url, headers={"User-Agent": "Mozilla/5.0 (Streamlit App)"})
        with urlopen(req, timeout=timeout) as resp:
            charset = resp.headers.get_content_charset() or "utf-8"
            return resp.read().decode(charset, errors="ignore")
    except (URLError, HTTPError, TimeoutError):
        return None


# ---------- RSS 新闻 ----------

RSS_FEEDS: List[Tuple[str, str]] = [
    # (名称, URL) —— 若部分源不可用，会被忽略
    ("EU Open Data", "https://data.europa.eu/en/feed"),
    ("US Data.gov", "https://www.data.gov/app/themes/roots-nextdatagov/assets/data.gov/rss.xml"),
]


def _parse_rss(xml_text: str, source: str, max_items: int) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    try:
        root = ET.fromstring(xml_text)
        channel = root.find("channel")
        if channel is None:
            # 有些 RSS 使用默认命名空间
            for child in root:
                if child.tag.endswith("channel"):
                    channel = child
                    break
        if channel is None:
            return items
        for item in channel.findall("item"):
            title_el = item.find("title")
            link_el = item.find("link")
            desc_el = item.find("description")
            pub_el = item.find("pubDate")
            title = (title_el.text or "").strip() if title_el is not None else ""
            link = (link_el.text or "").strip() if link_el is not None else ""
            desc = (desc_el.text or "").strip() if desc_el is not None else ""
            pub = (pub_el.text or "").strip() if pub_el is not None else ""
            if not title:
                continue
            items.append(
                {
                    "title": title,
                    "link": link,
                    "summary": desc,
                    "published": pub,
                    "source": source,
                }
            )
            if len(items) >= max_items:
                break
    except Exception:
        return []
    return items


def get_live_news(max_items: int = 12) -> List[Dict[str, Any]]:
    """从若干开放数据 / 数据治理相关 RSS 源获取新闻。失败时返回空列表。"""
    all_items: List[Dict[str, Any]] = []
    per_feed = max(1, max_items // max(len(RSS_FEEDS), 1))
    for name, url in RSS_FEEDS:
        xml_text = _fetch_url(url)
        if not xml_text:
            continue
        items = _parse_rss(xml_text, name, per_feed)
        all_items.extend(items)
    # 按发布时间简单排序（如果有的话）
    return all_items[:max_items]


# ---------- 数据集列表（data.gov + 世界银行） ----------


def _get_datagov_datasets(max_items: int = 6) -> List[Dict[str, Any]]:
    """从 data.gov 获取公开数据集列表（使用 DEMO_KEY，失败时返回空列表）。"""
    url = (
        "https://api.gsa.gov/technology/datagov/v3/action/package_search"
        f"?q=data&rows={max_items}&api_key=DEMO_KEY"
    )
    raw = _fetch_url(url)
    if not raw:
        return []
    try:
        data = json.loads(raw)
        results = data.get("result", {}).get("results", [])
        out: List[Dict[str, Any]] = []
        for r in results:
            out.append(
                {
                    "title": r.get("title") or r.get("name") or "",
                    "url": r.get("url") or f"https://catalog.data.gov/dataset/{r.get('name', '')}",
                    "organization": (r.get("organization") or {}).get("title", ""),
                    "metadata_modified": r.get("metadata_modified", ""),
                }
            )
        return out
    except Exception:
        return []


def _get_worldbank_datasets(max_items: int = 6) -> List[Dict[str, Any]]:
    """
    获取世界银行常用指标列表（简单示例）。
    若 API 不可用，返回若干静态示例。
    """
    url = f"http://api.worldbank.org/v2/indicator?format=json&per_page={max_items}"
    raw = _fetch_url(url)
    if not raw:
        return [
            {
                "title": "GDP（现价美元）",
                "code": "NY.GDP.MKTP.CD",
                "metadata_modified": "",
            },
            {
                "title": "人口总数",
                "code": "SP.POP.TOTL",
                "metadata_modified": "",
            },
        ]
    try:
        data = json.loads(raw)
        if not isinstance(data, list) or len(data) < 2:
            return []
        items = data[1]
        out: List[Dict[str, Any]] = []
        for it in items[:max_items]:
            out.append(
                {
                    "title": it.get("name", ""),
                    "code": it.get("id", ""),
                    "metadata_modified": it.get("lastupdated", ""),
                }
            )
        return out
    except Exception:
        return []


def get_live_datasets(max_datagov: int = 6, max_worldbank: int = 6) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """返回 (data.gov 列表, 世界银行指标列表)。"""
    return _get_datagov_datasets(max_datagov), _get_worldbank_datasets(max_worldbank)


# ---------- 地图数据（世界银行 API + 静态回退）----------

# 网络不可用时使用的静态老龄化数据（65岁+人口占比%，部分国家）
FALLBACK_AGING: List[Dict[str, Any]] = [
    {"iso3": "CHN", "country": "中国", "value": 14.3, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "JPN", "country": "日本", "value": 29.6, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "USA", "country": "美国", "value": 17.2, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "DEU", "country": "德国", "value": 22.8, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "FRA", "country": "法国", "value": 21.7, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "GBR", "country": "英国", "value": 18.9, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "ITA", "country": "意大利", "value": 24.2, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "KOR", "country": "韩国", "value": 18.3, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "BRA", "country": "巴西", "value": 10.6, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "IND", "country": "印度", "value": 6.9, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "CAN", "country": "加拿大", "value": 19.4, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "AUS", "country": "澳大利亚", "value": 17.4, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "ESP", "country": "西班牙", "value": 20.5, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "RUS", "country": "俄罗斯", "value": 15.8, "indicator": "65岁以上人口占比(%)"},
    {"iso3": "IDN", "country": "印度尼西亚", "value": 7.0, "indicator": "65岁以上人口占比(%)"},
]


def fetch_map_aging_data() -> List[Dict[str, Any]]:
    """从世界银行获取各国 65 岁及以上人口占比；失败时返回静态回退数据。"""
    url = "https://api.worldbank.org/v2/country/all/indicator/SP.POP.65UP.TO.ZS?format=json&date=2023&per_page=300"
    try:
        raw = _fetch_url(url)
        if not raw:
            return FALLBACK_AGING.copy()
        data = json.loads(raw)
        if not isinstance(data, list) or len(data) < 2:
            return FALLBACK_AGING.copy()
        rows = data[1]
        out: List[Dict[str, Any]] = []
        for r in rows:
            c = r.get("country") or {}
            iso3 = (r.get("countryiso3code") or "").strip()
            val = r.get("value")
            if not iso3 or len(iso3) != 3 or val is None:
                continue
            cid = (c.get("id") or "")
            if len(cid) != 2:
                continue
            out.append(
                {
                    "iso3": iso3,
                    "country": c.get("value", ""),
                    "value": round(float(val), 2),
                    "indicator": "65岁以上人口占比(%)",
                }
            )
        return out if out else FALLBACK_AGING.copy()
    except Exception:
        return FALLBACK_AGING.copy()


# 网络不可用时使用的静态贸易数据（出口占 GDP%，部分国家）
FALLBACK_TRADE: List[Dict[str, Any]] = [
    {"iso3": "CHN", "country": "中国", "value": 20.4, "indicator": "出口占GDP(%)"},
    {"iso3": "USA", "country": "美国", "value": 10.1, "indicator": "出口占GDP(%)"},
    {"iso3": "DEU", "country": "德国", "value": 47.7, "indicator": "出口占GDP(%)"},
    {"iso3": "FRA", "country": "法国", "value": 31.5, "indicator": "出口占GDP(%)"},
    {"iso3": "GBR", "country": "英国", "value": 31.1, "indicator": "出口占GDP(%)"},
    {"iso3": "JPN", "country": "日本", "value": 18.9, "indicator": "出口占GDP(%)"},
    {"iso3": "KOR", "country": "韩国", "value": 40.0, "indicator": "出口占GDP(%)"},
    {"iso3": "MEX", "country": "墨西哥", "value": 39.2, "indicator": "出口占GDP(%)"},
    {"iso3": "VNM", "country": "越南", "value": 93.1, "indicator": "出口占GDP(%)"},
    {"iso3": "SGP", "country": "新加坡", "value": 174.0, "indicator": "出口占GDP(%)"},
]


def fetch_map_trade_data() -> List[Dict[str, Any]]:
    """从世界银行获取各国商品与服务出口占 GDP 比重；失败时返回静态回退数据。"""
    url = "https://api.worldbank.org/v2/country/all/indicator/NE.EXP.GNFS.ZS?format=json&date=2023&per_page=300"
    try:
        raw = _fetch_url(url)
        if not raw:
            return FALLBACK_TRADE.copy()
        data = json.loads(raw)
        if not isinstance(data, list) or len(data) < 2:
            return FALLBACK_TRADE.copy()
        rows = data[1]
        out: List[Dict[str, Any]] = []
        for r in rows:
            c = r.get("country") or {}
            iso3 = (r.get("countryiso3code") or "").strip()
            val = r.get("value")
            if not iso3 or len(iso3) != 3 or val is None:
                continue
            cid = (c.get("id") or "")
            if len(cid) != 2:
                continue
            out.append(
                {
                    "iso3": iso3,
                    "country": c.get("value", ""),
                    "value": round(float(val), 2),
                    "indicator": "出口占GDP(%)",
                }
            )
        return out if out else FALLBACK_TRADE.copy()
    except Exception:
        return FALLBACK_TRADE.copy()


# ---------- 对 Streamlit 暴露的简化接口 ----------

_AGING_CACHE: Dict[str, Any] = {"ts": 0.0, "data": FALLBACK_AGING.copy()}
_TRADE_CACHE: Dict[str, Any] = {"ts": 0.0, "data": FALLBACK_TRADE.copy()}
_CACHE_TTL = 60 * 60  # 1 小时


def get_map_data_aging() -> List[Dict[str, Any]]:
    """供 app 调用的老龄化地图数据接口（带简单缓存与回退）。"""
    now = time.time()
    if now - _AGING_CACHE["ts"] > _CACHE_TTL:
        data = fetch_map_aging_data()
        _AGING_CACHE["data"] = data
        _AGING_CACHE["ts"] = now
    return _AGING_CACHE["data"]


def get_map_data_trade() -> List[Dict[str, Any]]:
    """供 app 调用的贸易地图数据接口（带简单缓存与回退）。"""
    now = time.time()
    if now - _TRADE_CACHE["ts"] > _CACHE_TTL:
        data = fetch_map_trade_data()
        _TRADE_CACHE["data"] = data
        _TRADE_CACHE["ts"] = now
    return _TRADE_CACHE["data"]

