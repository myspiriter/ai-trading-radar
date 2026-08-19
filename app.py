
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

st.set_page_config(page_title="AI 操盤雷達 V1", layout="wide")

# -----------------------------
# Demo / starter data
# Replace this loader with your own API/database later.
# -----------------------------
@st.cache_data
def load_demo_data():
    np.random.seed(42)
    symbols = [
        ("2376", "技嘉"), ("2330", "台積電"), ("2382", "廣達"),
        ("3231", "緯創"), ("6669", "緯穎"), ("3017", "奇鋐"),
        ("2383", "台光電"), ("3661", "世芯-KY"), ("2454", "聯發科"),
        ("2317", "鴻海"), ("2345", "智邦"), ("3037", "欣興")
    ]
    rows = []
    for code, name in symbols:
        tech = np.random.randint(45, 96)
        chip = np.random.randint(40, 96)
        inst = np.random.randint(35, 96)
        whale = np.random.randint(35, 96)
        event = np.random.randint(30, 98)
        heat = np.random.randint(20, 96)
        trend = np.random.randint(35, 96)
        market = np.random.randint(50, 91)
        similarity = np.random.randint(45, 76)
        three_k_2d = round(np.random.uniform(-25, 35), 2)
        down_days = np.random.randint(0, 6)
        volume_ratio = round(np.random.uniform(0.6, 4.2), 2)
        change = round(np.random.uniform(-7, 7), 2)
        turnover = np.random.choice(["正常", "籌碼換手", "疑似大戶倒貨", "吸籌", "短線過熱"])
        event_reason = np.random.choice([
            "法人買盤與量價同步", "重大題材/法說前後", "爆量突破區間",
            "跌深反彈條件成形", "籌碼集中度改善", "尚無明顯事件"
        ])
        raw_score = (
            tech*0.17 + chip*0.16 + inst*0.12 + whale*0.12 +
            event*0.18 + trend*0.10 + market*0.08 + similarity*0.07
        )
        heat_penalty = max(0, heat - 75) * 0.35
        score = max(0, min(100, raw_score - heat_penalty))
        rows.append({
            "代號": code, "股票": name, "漲跌幅%": change,
            "AI總分": round(score, 1), "技術面": tech, "籌碼面": chip,
            "法人": inst, "大戶": whale, "事件": event, "趨勢": trend,
            "市場環境": market, "過熱度": heat, "歷史相似勝率%": similarity,
            "3K-2D": three_k_2d, "連跌天數": down_days,
            "量比": volume_ratio, "籌碼事件判定": turnover, "事件型機會原因": event_reason
        })
    df = pd.DataFrame(rows)

    def action(row):
        if row["過熱度"] >= 88:
            return "🔴 過熱避開"
        if row["AI總分"] >= 85 and row["歷史相似勝率%"] >= 60:
            return "🟢 模擬買進"
        if row["AI總分"] >= 75:
            return "🟡 重點觀察"
        if row["AI總分"] < 55:
            return "⚪ 暫不操作"
        return "🟠 一般觀察"

    df["AI動作"] = df.apply(action, axis=1)
    return df.sort_values("AI總分", ascending=False).reset_index(drop=True)

def risk_reward(row):
    # Starter heuristic only; replace with ATR/volatility model in production.
    score = row["AI總分"]
    win = max(48, min(78, row["歷史相似勝率%"] + (score-70)*0.2))
    expected_gain = max(2.0, (score-55)*0.20)
    expected_loss = max(1.5, 4.8 - (score-55)*0.04)
    rr = expected_gain / expected_loss
    return round(win,1), round(expected_gain,1), round(expected_loss,1), round(rr,2)

df = load_demo_data()
rr = df.apply(risk_reward, axis=1, result_type="expand")
rr.columns = ["估計勝率%","預期上漲%","預期風險%","報酬風險比"]
df = pd.concat([df, rr], axis=1)

st.title("📡 AI 操盤雷達 V1")
st.caption("模擬交易 / 模型驗證版｜目前使用示範資料，之後可串接台股即時行情、法人籌碼與券商 API")

# Sidebar
st.sidebar.header("雷達條件")
min_score = st.sidebar.slider("最低 AI 分數", 0, 100, 70)
max_heat = st.sidebar.slider("最高過熱度", 0, 100, 85)
min_win = st.sidebar.slider("最低歷史相似勝率", 0, 100, 55)
only_event = st.sidebar.checkbox("只看事件型機會", False)
show_trade = st.sidebar.checkbox("只看可模擬交易", False)

filtered = df[
    (df["AI總分"] >= min_score) &
    (df["過熱度"] <= max_heat) &
    (df["歷史相似勝率%"] >= min_win)
].copy()
if only_event:
    filtered = filtered[filtered["事件"] >= 80]
if show_trade:
    filtered = filtered[filtered["AI動作"] == "🟢 模擬買進"]

# Market summary cards
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("雷達掃描", f"{len(df)} 檔")
c2.metric("80分以上", f"{(df['AI總分']>=80).sum()} 檔")
c3.metric("事件型機會", f"{(df['事件']>=80).sum()} 檔")
c4.metric("過熱警示", f"{(df['過熱度']>=85).sum()} 檔")
c5.metric("模擬買進", f"{(df['AI動作']=='🟢 模擬買進').sum()} 檔")

tabs = st.tabs([
    "🔥 今日機會榜", "⚡ 事件型機會", "🌡️ 過熱雷達",
    "📉 連跌＋3K-2D", "💰 模擬帳戶", "📈 昨日推薦驗證",
    "🧠 AI 錯誤分析", "⚙️ 評分邏輯"
])

with tabs[0]:
    st.subheader("今日 AI 機會排行")
    display_cols = [
        "代號","股票","漲跌幅%","AI總分","估計勝率%","報酬風險比",
        "技術面","籌碼面","法人","大戶","事件","過熱度",
        "歷史相似勝率%","AI動作"
    ]
    st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)

with tabs[1]:
    st.subheader("事件型機會")
    event_df = df[df["事件"] >= 75].copy()
    st.dataframe(
        event_df[[
            "代號","股票","AI總分","事件","事件型機會原因",
            "量比","籌碼事件判定","法人","大戶","過熱度","AI動作"
        ]],
        use_container_width=True, hide_index=True
    )

with tabs[2]:
    st.subheader("過熱雷達")
    heat_df = df.sort_values("過熱度", ascending=False)
    st.dataframe(
        heat_df[[
            "代號","股票","AI總分","過熱度","漲跌幅%","量比",
            "技術面","事件","籌碼事件判定","AI動作"
        ]],
        use_container_width=True, hide_index=True
    )
    st.info("建議：過熱度 ≥ 85 不追價；若同時出現爆量 + 大戶/法人轉弱，列為高風險。")

with tabs[3]:
    st.subheader("連跌 3 日以上 + 3K-2D 低檔雷達")
    kd_df = df[(df["連跌天數"] >= 3) & (df["3K-2D"] < 0)].copy()
    kd_df = kd_df.sort_values(["AI總分","3K-2D"], ascending=[False, True])
    st.dataframe(
        kd_df[[
            "代號","股票","連跌天數","3K-2D","AI總分","技術面",
            "籌碼面","法人","大戶","事件","AI動作"
        ]],
        use_container_width=True, hide_index=True
    )

with tabs[4]:
    st.subheader("AI 模擬帳戶")
    capital = 10_000_000
    candidates = df[df["AI動作"]=="🟢 模擬買進"].head(5).copy()
    if len(candidates) == 0:
        st.warning("目前沒有符合模擬買進條件的股票。")
    else:
        position_pct = min(0.05, 0.25/max(1,len(candidates)))
        candidates["建議部位%"] = round(position_pct*100,1)
        candidates["模擬投入金額"] = int(capital * position_pct)
        invested = candidates["模擬投入金額"].sum()
        m1,m2,m3,m4 = st.columns(4)
        m1.metric("模擬資金", f"${capital:,.0f}")
        m2.metric("預計投入", f"${invested:,.0f}")
        m3.metric("現金部位", f"${capital-invested:,.0f}")
        m4.metric("持倉檔數", len(candidates))
        st.dataframe(
            candidates[[
                "代號","股票","AI總分","估計勝率%","報酬風險比",
                "建議部位%","模擬投入金額","AI動作"
            ]],
            use_container_width=True, hide_index=True
        )

with tabs[5]:
    st.subheader("昨日推薦 vs 今日驗證（示範）")
    y = df.head(6).copy()
    np.random.seed(7)
    y["昨日AI分數"] = (y["AI總分"] + np.random.uniform(-5,5,len(y))).round(1)
    y["今日報酬%"] = np.random.uniform(-4,6,len(y)).round(2)
    y["符合值%"] = np.where(
        y["今日報酬%"] > 0,
        np.minimum(100, 50 + y["今日報酬%"]*8),
        np.maximum(0, 50 + y["今日報酬%"]*8)
    ).round(1)
    y["驗證結果"] = np.where(y["今日報酬%"]>0, "✅ 正確", "❌ 錯誤")
    st.dataframe(
        y[["代號","股票","昨日AI分數","今日報酬%","符合值%","驗證結果"]],
        use_container_width=True, hide_index=True
    )

with tabs[6]:
    st.subheader("AI 錯誤分析（示範規則）")
    mistakes = []
    for _, r in df.iterrows():
        if r["AI總分"] >= 78 and r["過熱度"] >= 80:
            mistakes.append({
                "代號": r["代號"],
                "股票": r["股票"],
                "可能問題": "高分但過熱度偏高",
                "修正建議": "提高過熱懲罰、降低事件追價權重"
            })
        elif r["事件"] >= 85 and r["法人"] < 50:
            mistakes.append({
                "代號": r["代號"],
                "股票": r["股票"],
                "可能問題": "事件強但法人未確認",
                "修正建議": "事件型訊號需法人/籌碼至少一項確認"
            })
    if mistakes:
        st.dataframe(pd.DataFrame(mistakes), use_container_width=True, hide_index=True)
    else:
        st.success("今日暫無明顯模型矛盾訊號。")

with tabs[7]:
    st.subheader("V1 評分邏輯")
    st.markdown("""
**AI 總分（V1）**
- 技術面：17%
- 籌碼面：16%
- 法人：12%
- 大戶：12%
- 事件：18%
- 趨勢：10%
- 市場環境：8%
- 歷史相似案例：7%
- 過熱度：超過 75 後額外扣分

**模擬買進基本門檻**
- AI 總分 ≥ 85
- 歷史相似勝率 ≥ 60%
- 過熱度 < 88

> 下一版可加入 ATR 停損、真實成交成本、滑價、不同盤勢權重、SQLite 歷史資料庫與 API 自動更新。
    """)

st.divider()
st.caption("⚠️ 本工具為策略研究與模擬交易用途，不構成投資建議。示範資料並非即時市場行情。")
