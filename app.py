import streamlit as st
import pandas as pd
import numpy as np
import json
import os
import math
from datetime import date, datetime
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# ─── CONFIG ───────────────────────────────────────────────
st.set_page_config(
    page_title="SME Manager",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_FILE = "data/transactions.json"
SETTINGS_FILE = "data/settings.json"

# ─── CSS ──────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sarabun:wght@400;500;600;700;800&family=Prompt:wght@600;700&display=swap');

/* ── Force Sarabun across ALL Streamlit elements ── */
html, body,
[class*="st-"], [class*="css"],
.stApp, .stMarkdown, .stText,
p, span, div, label, input, select, textarea, button,
h1, h2, h3, h4, h5, h6,
.stRadio label, .stSelectbox label,
.stNumberInput label, .stTextInput label,
[data-testid="stSidebar"] *,
[data-testid="stHeader"] *,
[data-baseweb="select"] *,
[data-baseweb="input"] * {
    font-family: 'Sarabun', 'Prompt', Tahoma, sans-serif !important;
    font-size: 15px;
    line-height: 1.7;
}

/* Headings */
h1, .stTitle  { font-family: 'Prompt', 'Sarabun', sans-serif !important; font-size: 1.9rem !important; font-weight: 700 !important; color: #1a1a2e !important; }
h2            { font-family: 'Prompt', 'Sarabun', sans-serif !important; font-size: 1.4rem !important; font-weight: 700 !important; color: #1a1a2e !important; }
h3            { font-family: 'Prompt', 'Sarabun', sans-serif !important; font-size: 1.15rem !important; font-weight: 600 !important; color: #1a1a2e !important; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: #1a1a2e !important;
}
[data-testid="stSidebar"] * {
    color: #eee !important;
    font-family: 'Sarabun', sans-serif !important;
    font-size: 15px !important;
}
[data-testid="stSidebar"] .stRadio label {
    font-size: 15px !important;
    font-weight: 600 !important;
    color: #f5c842 !important;
}

/* Metric widget */
[data-testid="stMetricLabel"]  { font-size: 14px !important; font-weight: 600 !important; color: #555 !important; font-family: 'Sarabun', sans-serif !important; }
[data-testid="stMetricValue"]  { font-size: 1.8rem !important; font-weight: 800 !important; font-family: 'Prompt', sans-serif !important; }
[data-testid="stMetricDelta"]  { font-size: 13px !important; font-family: 'Sarabun', sans-serif !important; }

/* Buttons */
.stButton > button {
    font-family: 'Sarabun', sans-serif !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    border-radius: 8px !important;
}

/* Dataframe */
[data-testid="stDataFrame"] * { font-family: 'Sarabun', sans-serif !important; font-size: 14px !important; }

/* Form labels */
.stTextInput label, .stNumberInput label,
.stSelectbox label, .stDateInput label,
.stSlider label, .stFileUploader label {
    font-size: 14px !important;
    font-weight: 600 !important;
    color: #333 !important;
    font-family: 'Sarabun', sans-serif !important;
}

/* Custom cards */
.metric-card {
    background: white;
    border-radius: 12px;
    padding: 20px;
    text-align: center;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    border-top: 4px solid #f5c842;
}
.metric-val { font-size: 1.8rem; font-weight: 800; margin: 4px 0; font-family: 'Prompt', sans-serif; }
.metric-lbl { font-size: 0.8rem; color: #666; font-weight: 700; text-transform: uppercase; letter-spacing: .5px; font-family: 'Sarabun', sans-serif; }

.theory-box {
    background: #1a1a2e;
    border-radius: 12px;
    padding: 20px 24px;
    color: #fff;
    margin-bottom: 20px;
}
.theory-box h3 { color: #f5c842 !important; margin: 0 0 8px; font-family: 'Prompt', sans-serif !important; font-size: 1.1rem !important; }
.theory-box p  { color: #ccc !important; font-size: 15px !important; font-family: 'Sarabun', sans-serif !important; line-height: 1.8 !important; }
.theory-box code { background: #ffffff20; padding: 3px 10px; border-radius: 5px; color: #f5c842; font-size: 0.95rem; font-family: monospace !important; }

.success-box { background:#f0fdf4; border-radius:8px; padding:14px 18px; color:#16a34a !important; font-weight:700; margin-top:12px; font-family:'Sarabun',sans-serif !important; font-size:15px !important; }
.warning-box { background:#fff7ed; border-radius:8px; padding:14px 18px; color:#c2410c !important; font-weight:700; margin-top:12px; font-family:'Sarabun',sans-serif !important; font-size:15px !important; }
</style>
""", unsafe_allow_html=True)

# ─── DATA HELPERS ─────────────────────────────────────────
os.makedirs("data", exist_ok=True)

DEFAULT_SETTINGS = {
    "business_name": "ร้านของฉัน",
    "currency": "฿",
    "fixed_cost": 30000,
    "price_per_unit": 500,
    "var_cost_per_unit": 200,
}

DEFAULT_TRANSACTIONS = [
    {"id": 1, "date": "2025-01-05", "type": "income",  "category": "ขายสินค้า",    "amount": 32000, "note": "ยอดขายมกราคม"},
    {"id": 2, "date": "2025-01-10", "type": "expense", "category": "ต้นทุนสินค้า",  "amount": 14000, "note": "ซื้อของเข้า"},
    {"id": 3, "date": "2025-02-03", "type": "income",  "category": "ขายสินค้า",    "amount": 28500, "note": "ยอดขายกุมภาพันธ์"},
    {"id": 4, "date": "2025-02-15", "type": "expense", "category": "ค่าเช่า",       "amount": 8000,  "note": "ค่าเช่าร้าน"},
    {"id": 5, "date": "2025-02-20", "type": "expense", "category": "ต้นทุนสินค้า",  "amount": 12000, "note": "ซื้อของเข้า"},
    {"id": 6, "date": "2025-03-08", "type": "income",  "category": "ขายสินค้า",    "amount": 41000, "note": "ยอดขายมีนาคม"},
    {"id": 7, "date": "2025-03-12", "type": "expense", "category": "ค่าแรง",        "amount": 9000,  "note": "เงินเดือนพนักงาน"},
    {"id": 8, "date": "2025-03-25", "type": "expense", "category": "ต้นทุนสินค้า",  "amount": 18000, "note": "ซื้อของเข้า"},
    {"id": 9, "date": "2025-04-02", "type": "income",  "category": "ขายสินค้า",    "amount": 37500, "note": "ยอดขายเมษายน"},
    {"id":10, "date": "2025-04-18", "type": "expense", "category": "ค่าเช่า",       "amount": 8000,  "note": "ค่าเช่าร้าน"},
    {"id":11, "date": "2025-05-05", "type": "income",  "category": "ขายสินค้า",    "amount": 44000, "note": "ยอดขายพฤษภาคม"},
    {"id":12, "date": "2025-05-20", "type": "expense", "category": "ต้นทุนสินค้า",  "amount": 19000, "note": "ซื้อของเข้า"},
    {"id":13, "date": "2025-06-07", "type": "income",  "category": "ขายสินค้า",    "amount": 39000, "note": "ยอดขายมิถุนายน"},
    {"id":14, "date": "2025-06-15", "type": "expense", "category": "ค่าแรง",        "amount": 9000,  "note": "เงินเดือนพนักงาน"},
]

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    save_data(DEFAULT_TRANSACTIONS)
    return DEFAULT_TRANSACTIONS

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    save_settings(DEFAULT_SETTINGS)
    return DEFAULT_SETTINGS.copy()

def save_settings(s):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)

# ─── MATH HELPERS ─────────────────────────────────────────
def linear_regression(xs, ys):
    n = len(xs)
    if n < 2: return None, None
    sx, sy, sxy, sx2 = sum(xs), sum(ys), sum(x*y for x,y in zip(xs,ys)), sum(x**2 for x in xs)
    denom = n*sx2 - sx**2
    if abs(denom) < 1e-12: return None, None
    a = (n*sxy - sx*sy) / denom
    b = (sy - a*sx) / n
    return a, b

def newton_raphson(P, C, F, x0=50, max_iter=20, tol=1e-6):
    """
    Find root of f(x) = P*ln(x+1) - C*x - F = 0
    f'(x) = P/(x+1) - C
    """
    f  = lambda x: P * math.log(x + 1) - C * x - F
    df = lambda x: P / (x + 1) - C

    steps = []
    x = max(float(x0), 0.01)
    for i in range(max_iter):
        fx  = f(x)
        dfx = df(x)
        if abs(dfx) < 1e-12:
            break
        x_new = x - fx / dfx
        err   = abs((x_new - x) / (abs(x_new) or 1)) * 100
        steps.append({
            "n":     i + 1,
            "x(n)":  round(x, 6),
            "f(x)":  round(fx, 6),
            "f'(x)": round(dfx, 6),
            "x(n+1)":round(x_new, 6),
            "Error%":round(err, 6),
        })
        x = max(x_new, 0.001)
        if err < tol:
            break
    return x, steps

# ─── SESSION STATE ────────────────────────────────────────
if "transactions" not in st.session_state:
    st.session_state.transactions = load_data()
if "settings" not in st.session_state:
    st.session_state.settings = load_settings()

# ─── SIDEBAR ──────────────────────────────────────────────
with st.sidebar:
    biz = st.session_state.settings.get("business_name", "ร้านของฉัน")
    st.markdown(f"## 💼 {biz}")
    st.markdown("---")
    page = st.radio("เมนู", [
        "📊 ภาพรวม",
        "📝 บันทึกรายการ",
        "🔮 พยากรณ์ยอดขาย",
        "🎯 จุดคุ้มทุน (Newton-Raphson)",
        "⚙️ ตั้งค่า",
    ])
    st.markdown("---")
    st.caption("SME Manager · Linear Algebra Edition")
    st.caption("Newton-Raphson + Linear Regression")

# ─── DATA FRAME ───────────────────────────────────────────
def get_df():
    df = pd.DataFrame(st.session_state.transactions)
    if df.empty: return df
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M")
    return df

INCOME_CATS  = ["ขายสินค้า", "ค่าบริการ", "รายได้อื่นๆ"]
EXPENSE_CATS = ["ต้นทุนสินค้า", "ค่าเช่า", "ค่าแรง", "ค่าสาธารณูปโภค", "การตลาด", "อื่นๆ"]

# ══════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ══════════════════════════════════════════════════════════
if page == "📊 ภาพรวม":
    st.title("📊 ภาพรวมธุรกิจ")
    df = get_df()

    if df.empty:
        st.info("ยังไม่มีข้อมูล — ไปเพิ่มรายการที่หน้า 'บันทึกรายการ' ก่อนนะครับ")
        st.stop()

    income  = df[df.type=="income"]["amount"].sum()
    expense = df[df.type=="expense"]["amount"].sum()
    profit  = income - expense
    margin  = (profit/income*100) if income > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    def metric(col, label, val, color):
        col.markdown(f"""
        <div class="metric-card" style="border-top-color:{color}">
            <div class="metric-lbl">{label}</div>
            <div class="metric-val" style="color:{color}">{val}</div>
        </div>""", unsafe_allow_html=True)

    metric(c1, "รายรับรวม",    f"฿{income:,.0f}",  "#22c55e")
    metric(c2, "รายจ่ายรวม",   f"฿{expense:,.0f}", "#ef4444")
    metric(c3, "กำไรสุทธิ",    f"฿{profit:,.0f}",  "#3b82f6" if profit>=0 else "#f97316")
    metric(c4, "Profit Margin", f"{margin:.1f}%",   "#8b5cf6")

    st.markdown("<br>", unsafe_allow_html=True)

    # Monthly aggregation
    monthly = df.groupby(["month","type"])["amount"].sum().unstack(fill_value=0).reset_index()
    monthly["month_str"] = monthly["month"].astype(str)
    if "income"  not in monthly.columns: monthly["income"]  = 0
    if "expense" not in monthly.columns: monthly["expense"] = 0
    monthly["profit"] = monthly["income"] - monthly["expense"]

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("รายรับ vs รายจ่ายรายเดือน")
        fig = go.Figure()
        fig.add_bar(x=monthly["month_str"], y=monthly["income"],  name="รายรับ",  marker_color="#22c55e")
        fig.add_bar(x=monthly["month_str"], y=monthly["expense"], name="รายจ่าย", marker_color="#ef4444")
        fig.update_layout(barmode="group", height=280, margin=dict(t=10,b=10), plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("กำไร/ขาดทุนรายเดือน")
        fig2 = go.Figure()
        fig2.add_scatter(x=monthly["month_str"], y=monthly["profit"], mode="lines+markers",
                         line=dict(color="#3b82f6", width=3), marker=dict(size=8))
        fig2.add_hline(y=0, line_dash="dash", line_color="gray")
        fig2.update_layout(height=280, margin=dict(t=10,b=10), plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig2, use_container_width=True)

    st.subheader("รายการล่าสุด 10 รายการ")
    latest = df.sort_values("date", ascending=False).head(10).copy()
    latest["date"] = latest["date"].dt.strftime("%Y-%m-%d")
    latest["type"] = latest["type"].map({"income":"💚 รายรับ","expense":"🔴 รายจ่าย"})
    latest["amount"] = latest["amount"].apply(lambda x: f"฿{x:,.0f}")
    st.dataframe(latest[["date","type","category","amount","note"]].rename(columns={
        "date":"วันที่","type":"ประเภท","category":"หมวดหมู่","amount":"จำนวน","note":"หมายเหตุ"
    }), use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════════════════
# PAGE: TRANSACTIONS
# ══════════════════════════════════════════════════════════
elif page == "📝 บันทึกรายการ":
    st.title("📝 บันทึกรายการรายรับ-รายจ่าย")

    with st.form("add_form", clear_on_submit=True):
        st.subheader("➕ เพิ่มรายการใหม่")
        c1, c2, c3 = st.columns(3)
        t_date  = c1.date_input("วันที่", value=date.today())
        t_type  = c2.selectbox("ประเภท", ["income","expense"], format_func=lambda x: "รายรับ" if x=="income" else "รายจ่าย")
        t_cats  = INCOME_CATS if t_type == "income" else EXPENSE_CATS
        t_cat   = c3.selectbox("หมวดหมู่", t_cats)

        c4, c5 = st.columns([1,2])
        t_amount = c4.number_input("จำนวนเงิน (฿)", min_value=0.0, step=100.0)
        t_note   = c5.text_input("หมายเหตุ")

        submitted = st.form_submit_button("💾 บันทึก", use_container_width=True)
        if submitted:
            if t_amount <= 0:
                st.error("กรุณากรอกจำนวนเงินให้ถูกต้อง")
            else:
                tx = st.session_state.transactions
                new_id = max((t["id"] for t in tx), default=0) + 1
                tx.append({
                    "id": new_id,
                    "date": t_date.strftime("%Y-%m-%d"),
                    "type": t_type,
                    "category": t_cat,
                    "amount": float(t_amount),
                    "note": t_note,
                })
                save_data(tx)
                st.success(f"✅ บันทึกแล้ว — {'รายรับ' if t_type=='income' else 'รายจ่าย'} ฿{t_amount:,.0f}")
                st.rerun()

    st.markdown("---")
    st.subheader("📋 รายการทั้งหมด")

    df = get_df()
    if df.empty:
        st.info("ยังไม่มีรายการ")
        st.stop()

    # Filter
    fc1, fc2, fc3 = st.columns(3)
    ftype = fc1.selectbox("กรองประเภท", ["ทั้งหมด","รายรับ","รายจ่าย"])
    all_cats = ["ทั้งหมด"] + INCOME_CATS + EXPENSE_CATS
    fcat  = fc2.selectbox("กรองหมวดหมู่", all_cats)
    sort_by = fc3.selectbox("เรียงตาม", ["วันที่ (ใหม่→เก่า)", "จำนวนมาก→น้อย"])

    filtered = df.copy()
    if ftype == "รายรับ":  filtered = filtered[filtered.type=="income"]
    if ftype == "รายจ่าย": filtered = filtered[filtered.type=="expense"]
    if fcat != "ทั้งหมด":  filtered = filtered[filtered.category==fcat]
    if sort_by.startswith("วันที่"): filtered = filtered.sort_values("date", ascending=False)
    else: filtered = filtered.sort_values("amount", ascending=False)

    # Display + delete
    display = filtered.copy()
    display["date"] = display["date"].dt.strftime("%Y-%m-%d")
    display["type_label"] = display["type"].map({"income":"💚 รายรับ","expense":"🔴 รายจ่าย"})
    display["amount_fmt"] = display["amount"].apply(lambda x: f"฿{x:,.0f}")

    for _, row in display.iterrows():
        with st.container():
            rc1, rc2, rc3, rc4, rc5, rc6 = st.columns([2,2,2,2,3,1])
            rc1.write(row["date"])
            rc2.write(row["type_label"])
            rc3.write(row["category"])
            rc4.write(row["amount_fmt"])
            rc5.write(row["note"] or "—")
            if rc6.button("✕", key=f"del_{row['id']}"):
                st.session_state.transactions = [t for t in st.session_state.transactions if t["id"] != row["id"]]
                save_data(st.session_state.transactions)
                st.rerun()

    st.markdown("---")
    # Export
    csv = filtered[["date","type","category","amount","note"]].copy()
    csv["date"] = csv["date"].dt.strftime("%Y-%m-%d")
    st.download_button("📥 ดาวน์โหลด CSV", csv.to_csv(index=False, encoding="utf-8-sig"), "transactions.csv", "text/csv")

# ══════════════════════════════════════════════════════════
# PAGE: FORECAST
# ══════════════════════════════════════════════════════════
elif page == "🔮 พยากรณ์ยอดขาย":
    st.title("🔮 พยากรณ์ยอดขาย — Linear Regression")

    st.markdown("""
    <div class="theory-box">
        <h3>🔢 Linear Regression · AX = B (Matrix)</h3>
        <p style="color:#ccc;margin:4px 0">สูตร: <code>ŷ = a·x + b</code> — แก้ด้วย Least Squares: <code>(AᵀA)β = Aᵀy</code></p>
        <p style="color:#888;font-size:0.85rem;margin:0">x = ลำดับเดือน, y = ยอดรายรับ, a = slope, b = intercept</p>
    </div>
    """, unsafe_allow_html=True)

    df = get_df()
    if df.empty or df[df.type=="income"].empty:
        st.info("ยังไม่มีข้อมูลรายรับ")
        st.stop()

    monthly_income = df[df.type=="income"].groupby("month")["amount"].sum().reset_index()
    monthly_income = monthly_income.sort_values("month")
    monthly_income["x"] = range(1, len(monthly_income)+1)
    monthly_income["month_str"] = monthly_income["month"].astype(str)

    xs = list(monthly_income["x"])
    ys = list(monthly_income["amount"])
    a, b = linear_regression(xs, ys)

    if a is None:
        st.warning("ข้อมูลไม่เพียงพอสำหรับการพยากรณ์ (ต้องการอย่างน้อย 2 เดือน)")
        st.stop()

    col1, col2, col3 = st.columns(3)
    col1.metric("Slope (a)", f"฿{a:,.0f}/เดือน")
    col2.metric("Intercept (b)", f"฿{b:,.0f}")
    trend = "📈 ขาขึ้น" if a > 0 else "📉 ขาลง"
    col3.metric("แนวโน้ม", trend)

    forecast_n = st.slider("พยากรณ์ล่วงหน้ากี่เดือน", 1, 12, 3)

    # Build chart data
    hist_x = monthly_income["month_str"].tolist()
    hist_y = ys

    future_labels = [f"เดือน+{i+1}" for i in range(forecast_n)]
    future_x_num  = [len(xs) + i + 1 for i in range(forecast_n)]
    future_y      = [max(0, a * xi + b) for xi in future_x_num]

    fig = go.Figure()
    fig.add_scatter(x=hist_x, y=hist_y, mode="lines+markers",
                    name="ยอดจริง", line=dict(color="#22c55e", width=3), marker=dict(size=8))
    fig.add_scatter(x=future_labels, y=future_y, mode="lines+markers",
                    name="พยากรณ์", line=dict(color="#f5c842", width=3, dash="dash"), marker=dict(size=8))
    fig.update_layout(height=350, plot_bgcolor="white", paper_bgcolor="white",
                      xaxis_title="เดือน", yaxis_title="ยอดรายรับ (฿)",
                      legend=dict(orientation="h", yanchor="bottom", y=1.02))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("ตารางพยากรณ์")
    rows = []
    for i, (xi, yi) in enumerate(zip(future_x_num, future_y)):
        prev = max(0, a*(xi-1)+b)
        rows.append({
            "เดือนที่": f"+{i+1}",
            "ยอดพยากรณ์": f"฿{yi:,.0f}",
            "เพิ่มขึ้น": f"฿{yi-prev:+,.0f}",
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    # Trend line on history
    st.subheader("Regression Line บนข้อมูลจริง")
    trend_y = [a*xi+b for xi in xs]
    fig2 = go.Figure()
    fig2.add_scatter(x=hist_x, y=hist_y, mode="markers", name="ข้อมูลจริง",
                     marker=dict(size=10, color="#22c55e"))
    fig2.add_scatter(x=hist_x, y=trend_y, mode="lines", name="Regression Line",
                     line=dict(color="#ef4444", width=2, dash="dot"))
    fig2.update_layout(height=300, plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig2, use_container_width=True)

# ══════════════════════════════════════════════════════════
# PAGE: BREAK-EVEN (NEWTON-RAPHSON)
# ══════════════════════════════════════════════════════════
elif page == "🎯 จุดคุ้มทุน (Newton-Raphson)":
    st.title("🎯 หาจุดคุ้มทุน — Newton-Raphson Method")

    st.markdown("""
    <div class="theory-box">
        <h3>🔢 Newton-Raphson Root Finding</h3>
        <p style="color:#ccc">สมการ: <code>f(x) = P·ln(x+1) − C·x − F = 0</code></p>
        <p style="color:#ccc">Derivative: <code>f′(x) = P/(x+1) − C</code></p>
        <p style="color:#ccc">สูตร: <code>x(n+1) = x(n) − f(x(n)) / f′(x(n))</code></p>
        <p style="color:#888;font-size:0.85rem;margin:4px 0 0">
            P = ราคาขายต่อหน่วย &nbsp;|&nbsp; C = ต้นทุนแปรผันต่อหน่วย &nbsp;|&nbsp; F = ต้นทุนคงที่ &nbsp;|&nbsp; x = จำนวนหน่วยที่ขาย
        </p>
    </div>
    """, unsafe_allow_html=True)

    s = st.session_state.settings
    st.subheader("⚙️ ตั้งค่าพารามิเตอร์")
    c1, c2, c3, c4 = st.columns(4)
    P  = c1.number_input("ราคาขาย P (฿/หน่วย)",         value=float(s.get("price_per_unit",500)),    min_value=1.0, step=10.0)
    C  = c2.number_input("ต้นทุนแปรผัน C (฿/หน่วย)",    value=float(s.get("var_cost_per_unit",200)), min_value=0.0, step=10.0)
    F  = c3.number_input("ต้นทุนคงที่ F (฿)",            value=float(s.get("fixed_cost",30000)),      min_value=0.0, step=1000.0)
    x0 = c4.number_input("ค่าเริ่มต้น x₀ (initial guess)", value=50.0, min_value=0.1, step=1.0)

    if P <= C:
        st.error("⚠️ ราคาขาย P ต้องมากกว่าต้นทุนแปรผัน C ไม่เช่นนั้น f'(x) < 0 ตลอด ไม่มีจุดคุ้มทุน")
        st.stop()

    if st.button("🚀 คำนวณ Newton-Raphson", use_container_width=True, type="primary"):
        root, steps = newton_raphson(P, C, F, x0)
        st.session_state.nr_root  = root
        st.session_state.nr_steps = steps
        st.session_state.nr_params = (P, C, F)

    if "nr_root" in st.session_state:
        root  = st.session_state.nr_root
        steps = st.session_state.nr_steps
        P2, C2, F2 = st.session_state.nr_params

        st.markdown("---")
        k1, k2, k3 = st.columns(3)
        k1.metric("จุดคุ้มทุน x*",      f"{math.ceil(root)} หน่วย", f"x* = {root:.4f}")
        k2.metric("จำนวน Iterations",   f"{len(steps)} รอบ",         "Quadratic Convergence")
        last_err = steps[-1]["Error%"] if steps else 0
        k3.metric("Error สุดท้าย",      f"{last_err:.2e}%",           "ลู่เข้าแล้ว ✅")

        # Graph
        st.subheader("📈 Revenue vs Total Cost")
        max_x = max(root * 2.5, 10)
        xs_plot = np.linspace(0.01, max_x, 200)
        rev  = P2 * np.log(xs_plot + 1)
        cost = C2 * xs_plot + F2

        fig = go.Figure()
        fig.add_scatter(x=xs_plot, y=rev,  mode="lines", name="Revenue P·ln(x+1)",
                        line=dict(color="#22c55e", width=3))
        fig.add_scatter(x=xs_plot, y=cost, mode="lines", name="Total Cost C·x+F",
                        line=dict(color="#ef4444", width=3))
        fig.add_vline(x=root, line_dash="dash", line_color="#3b82f6",
                      annotation_text=f"x* ≈ {math.ceil(root)} หน่วย",
                      annotation_position="top right")
        fig.update_layout(height=360, plot_bgcolor="white", paper_bgcolor="white",
                          xaxis_title="จำนวนหน่วย (x)", yaxis_title="มูลค่า (฿)",
                          legend=dict(orientation="h", yanchor="bottom", y=1.02))
        st.plotly_chart(fig, use_container_width=True)

        # Iteration convergence chart
        st.subheader("📉 การลู่เข้าของ Newton-Raphson")
        iter_df = pd.DataFrame(steps)
        fig2 = go.Figure()
        fig2.add_scatter(x=iter_df["n"], y=iter_df["Error%"], mode="lines+markers",
                         line=dict(color="#f5c842", width=3), marker=dict(size=8))
        fig2.update_layout(height=250, plot_bgcolor="white", paper_bgcolor="white",
                           xaxis_title="Iteration (n)", yaxis_title="Error (%)",
                           yaxis_type="log")
        st.plotly_chart(fig2, use_container_width=True)

        # Iteration table
        st.subheader("📋 ตาราง Iteration step-by-step")
        styled = iter_df.copy()
        styled.columns = ["n", "x(n)", "f(x(n))", "f′(x(n))", "x(n+1)", "Error(%)"]
        st.dataframe(styled, use_container_width=True, hide_index=True)

        st.markdown(f"""
        <div class="success-box">
            ✅ Newton-Raphson ลู่เข้าคำตอบใน <strong>{len(steps)} iterations</strong>
            &nbsp;·&nbsp; จุดคุ้มทุน x* ≈ {root:.4f} ≈ <strong>{math.ceil(root)} หน่วย</strong>
            &nbsp;·&nbsp; รายรับ ณ จุดคุ้มทุน = ฿{P2*math.log(root+1):,.0f}
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# PAGE: SETTINGS
# ══════════════════════════════════════════════════════════
elif page == "⚙️ ตั้งค่า":
    st.title("⚙️ ตั้งค่าธุรกิจ")
    s = st.session_state.settings

    with st.form("settings_form"):
        st.subheader("🏪 ข้อมูลธุรกิจ")
        biz_name = st.text_input("ชื่อธุรกิจ / ร้านค้า", value=s.get("business_name","ร้านของฉัน"))

        st.subheader("💰 ค่าเริ่มต้นสำหรับคำนวณจุดคุ้มทุน")
        c1, c2, c3 = st.columns(3)
        price    = c1.number_input("ราคาขาย P (฿/หน่วย)",       value=float(s.get("price_per_unit",500)),    min_value=1.0, step=10.0)
        var_cost = c2.number_input("ต้นทุนแปรผัน C (฿/หน่วย)",  value=float(s.get("var_cost_per_unit",200)), min_value=0.0, step=10.0)
        fixed    = c3.number_input("ต้นทุนคงที่ F (฿/เดือน)",   value=float(s.get("fixed_cost",30000)),      min_value=0.0, step=500.0)

        saved = st.form_submit_button("💾 บันทึกการตั้งค่า", use_container_width=True)
        if saved:
            new_settings = {
                "business_name": biz_name,
                "price_per_unit": price,
                "var_cost_per_unit": var_cost,
                "fixed_cost": fixed,
            }
            st.session_state.settings = new_settings
            save_settings(new_settings)
            st.success("✅ บันทึกการตั้งค่าเรียบร้อย")
            st.rerun()

    st.markdown("---")
    st.subheader("🗂️ จัดการข้อมูล")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**ส่งออก / นำเข้าข้อมูล**")
        export_json = json.dumps(st.session_state.transactions, ensure_ascii=False, indent=2)
        st.download_button("📥 Export รายการ (JSON)", export_json, "transactions_backup.json", "application/json")

        uploaded = st.file_uploader("📤 Import รายการ (JSON)", type="json")
        if uploaded:
            try:
                imported = json.loads(uploaded.read())
                st.session_state.transactions = imported
                save_data(imported)
                st.success(f"✅ Import สำเร็จ {len(imported)} รายการ")
                st.rerun()
            except Exception as e:
                st.error(f"ไฟล์ไม่ถูกต้อง: {e}")

    with col2:
        st.markdown("**ล้างข้อมูล**")
        st.warning("⚠️ การล้างข้อมูลไม่สามารถกู้คืนได้")
        if st.button("🗑️ ล้างรายการทั้งหมด", type="secondary"):
            st.session_state.transactions = []
            save_data([])
            st.success("ล้างข้อมูลแล้ว")
            st.rerun()