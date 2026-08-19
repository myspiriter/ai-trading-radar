
# AI 操盤雷達 V1

這是一個可執行的 Streamlit 模擬交易介面，先用示範資料驗證 UI、評分與流程。

## 功能
- 今日 AI 機會排行
- 事件型機會
- 法人 / 大戶 / 籌碼評分
- 大戶倒貨 vs 籌碼換手欄位
- 過熱雷達
- 連跌 3 日以上 + 3K-2D < 0
- AI 模擬帳戶
- 昨日推薦 vs 今日驗證
- AI 錯誤分析
- V1 評分權重

## 執行方式

1. 安裝 Python 3.10+
2. 在資料夾內執行：

```bash
pip install -r requirements.txt
streamlit run app.py
```

3. 瀏覽器會開啟 AI 操盤雷達。

## 目前狀態
目前使用示範資料，目的是先建立完整 V1 操作介面。
下一階段應串接：
- 台股 OHLCV 即時/歷史行情
- 三大法人
- 大戶/籌碼集中度
- 新聞與事件資料
- SQLite/PostgreSQL 歷史推薦資料庫
- 真實回測引擎
- Paper Trading API
- 券商 API（最後階段）

## 建議升級順序
V1：模擬資料 + UI + 評分  
V1.1：真實台股資料  
V1.2：歷史資料庫 + 1/3/5/10/20 日驗證  
V1.3：回測 + 最大回撤 + Profit Factor  
V2：Paper Trading  
V3：半自動下單  
V4：全自動交易（需嚴格風控）
