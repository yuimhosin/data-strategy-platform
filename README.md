# 數據戰略平台 - Streamlit 版

全球數據治理與行業洞察平台的 Streamlit 重寫版，包含：

- **儀表板**：全球貿易流向、人口老齡化、合規狀態、研究見解
- **合規中心**：CAC 數據出境規定、豁免場景、自貿區負面清單
- **數據探索**：精選公共數據源（UN Comtrade、世界銀行、IMF、聯合國人口司等）
- **行業解決方案**：貿易與物流、養老產業與人口統計
- **研究 AI**：DeepSeek 驅動的戰略問答（需配置 API Key）

## 運行

```bash
cd datadashboard_streamlit
pip install -r requirements.txt
streamlit run app.py
```

瀏覽器打開 http://localhost:8501 。

## 環境變量（可選）

- `DEEPSEEK_API_KEY`：用於「研究 AI」對話，可在項目目錄創建 `.env` 或系統環境變量中設置。
