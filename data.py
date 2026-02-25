# -*- coding: utf-8 -*-
"""数据战略平台 - 静态数据"""

DATA_SOURCES = [
    {
        "id": "un-comtrade",
        "name": "UN Comtrade (联合国商品贸易数据库)",
        "provider": "联合国",
        "category": "贸易",
        "description": "全球商品贸易分析的黄金标准，拥有超过 10 亿条记录。",
        "url": "https://comtrade.un.org/",
        "qualityScore": 98,
    },
    {
        "id": "wb-open-data",
        "name": "世界银行开放数据",
        "provider": "世界银行",
        "category": "经济",
        "description": "涵盖教育、健康、环境和基础设施的长期序列数据。",
        "url": "https://data.worldbank.org/",
        "qualityScore": 95,
    },
    {
        "id": "imf-data",
        "name": "IMF 数据",
        "provider": "国际货币基金组织",
        "category": "经济",
        "description": "具有高透明度和国际可比性的宏观经济数据。",
        "url": "https://www.imf.org/en/Data",
        "qualityScore": 96,
    },
    {
        "id": "un-population",
        "name": "联合国人口司",
        "provider": "联合国",
        "category": "人口",
        "description": "用于社会政策研究的详细生育率、死亡率和迁移数据。",
        "url": "https://population.un.org/wpp/",
        "qualityScore": 94,
    },
]

COMPLIANCE_PATHS = [
    {"id": "important-data", "type": "重要数据", "threshold": "任何数量", "requirement": "安全评估", "description": "必须申报安全评估。由相关部门定义。"},
    {"id": "sensitive-personal", "type": "敏感个人信息", "threshold": ">= 10,000 人", "requirement": "安全评估", "description": "如果达到阈值，需要进行全面的安全评估。"},
    {"id": "standard-personal", "type": "个人信息", "threshold": "10万 - 100万人", "requirement": "标准合同", "description": "签署标准合同或获得认证。"},
    {"id": "exempt-personal", "type": "个人信息", "threshold": "< 100,000 人", "requirement": "豁免", "description": "非关键信息基础设施运营者（非CIIO）豁免安全评估和标准合同。"},
]

TRADE_DATA = [
    {"name": "1月", "value": 400},
    {"name": "2月", "value": 300},
    {"name": "3月", "value": 600},
    {"name": "4月", "value": 800},
    {"name": "5月", "value": 500},
    {"name": "6月", "value": 900},
]

AGING_DATA = [
    {"name": "60-70岁", "value": 45},
    {"name": "70-80岁", "value": 30},
    {"name": "80岁以上", "value": 25},
]
