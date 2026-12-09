import urllib.parse
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="رابطہ نکاح | Rabta Nikah",
    page_icon="💍",
    layout="wide",
)

# آپ کا واٹس ایپ نمبر (923077764432)
ADMIN_WHATSAPP = "923077764432"

# درست Sheet ID (چھوٹے 'e' کے ساتھ)
SHEET_ID = "1v48ZeX_vWhSM0bfg9MF3Cm9YOcDfIgVF7mh9M4lMr1o"
SHEET_GID = "1871470616"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&gid={SHEET_GID}"

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #fdfbf7 0%, #f3ece0 50%, #e9f2ee 100%);
        color: #1f2937;
    }
    .hero-box {
        background: linear-gradient(135deg, #064e3b 0%, #047857 100%);
        padding: 28px 20px;
        border-radius: 18px;
        text-align: center;
        color: #ffffff;
        box-shadow: 0 10px 25px rgba(6, 78, 59, 0.18);
        border: 2px solid #d4af37;
        margin-bottom: 22px;
    }
    .hero-box h1 {
        color: #fef3c7;
        font-size: 2.1rem;
        margin-bottom: 6px;
    }
    .hero-box p {
        color: #ecfdf5;
        font-size: 1.05rem;
        margin: 0;
    }
    .profile-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 18px;
        border-right: 6px solid #047857;
        border-top: 1px solid #e5e7eb;
        border-left: 1px solid #e5e7eb;
        border-bottom: 1px solid #e5e7eb;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.06);
        direction: rtl;
        text-align: right;
    }
    .code-badge {
        display: inline-block;
        background: #fef3c7;
        color: #92400e;
        border: 1px solid #f59e0b;
        padding: 4px 14px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.95rem;
        margin-bottom: 10px;
    }
    .info-line {
        font-size: 1.02rem;
        color: #1f2937;
        margin: 6px 0;
        line-height: 1.6;
    }
    .wa-btn {
        display: block;
        width: 100%;
        text-align: center;
        background: linear-gradient(90deg, #16a34a 0%, #15803d 100%);
        color: #ffffff !important;
        text-decoration: none !important;
        font-weight: 700;
        font-size: 1.02rem;
        padding: 12px 16px;
        border-radius: 12px;
        margin-top: 14px;
        box-shadow: 0 4px 12px rgba(22, 163, 74, 0.25);
    }
    .wa-btn:hover {
        background: #166534;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero-box">
    <h1>💍 رابطہ نکاح (Rabta Nikah)</h1>
    <p>مکمل رازداری، اعتماد اور خاندانی وقار کے ساتھ باوقار رشتوں کا آن لائن پورٹل</p>
</div>
""", unsafe_allow_html=True)

@st.cache_data(ttl=60)
def load_profiles(url: str) -> pd.DataFrame:
    df = pd.read_csv(url)
    df.columns = [str(c).strip() for c in df.columns]
    if "Code" not in df.columns:
        return pd.DataFrame()
    df["Code"] = df["Code"].astype(str).str.strip()
    df = df[df["Code"].notna() & (df["Code"] != "") & (df["Code"].str.lower() != "nan")]
    return df

try:
    data = load_profiles(CSV_URL)
except Exception:
    st.error("گوگل شیٹ سے رابطہ نہیں ہو سکا۔ براہِ کرم یقینی بنائیں کہ شیٹ میں Share -> Anyone with the link (Viewer) محفوظ ہے۔")
    st.stop()

if data.empty:
    st.warning("ابھی تک کسی پروفائل کے سامنے Code درج نہیں ملا۔")
    st.stop()

gender_col = "رشتہ کس کے لیے درکار ہے؟"
edu_col = "تعلیم اور پیشہ / کاروبار"
age_city_col = "عمر اور موجودہ شہر"
caste_col = "ذات / برادری اور مسلک"
req_col = "مطلوبہ رشتے کی شرائط"

col1, col2 = st.columns(2)
with col1:
    if gender_col in data.columns:
        options = ["تمام رشتے"] + sorted(data[gender_col].dropna().astype(str).unique().tolist())
        selected_gender = st.selectbox("🔍 رشتہ کس کے لیے درکار ہے؟", options)
    else:
        selected_gender = "تمام رشتے"

with col2:
    search_text = st.text_input("🏙️ شہر، عمر، تعلیم یا ذات لکھ کر تلاش کریں", placeholder="مثلاً: Faisalabad, Karachi, Doctor, Gujjar")

filtered = data.copy()
if selected_gender != "تمام رشتے" and gender_col in filtered.columns:
    filtered = filtered[filtered[gender_col].astype(str) == selected_gender]

if search_text.strip():
    q = search_text.strip().lower()
    check_cols = [c for c in [edu_col, age_city_col, caste_col, req_col, "Code"] if c in filtered.columns]
    mask = pd.Series(False, index=filtered.index)
    for c in check_cols:
        mask = mask | filtered[c].astype(str).str.lower().str.contains(q, na=False)
    filtered = filtered[mask]

st.markdown(f"<p style='text-align:right; font-weight:bold; color:#065f46;'>دستیاب پروفائلز: {len(filtered)}</p>", unsafe_allow_html=True)

for _, row in filtered.iterrows():
    code_val = str(row.get("Code", "N/A")).strip()
    gender_val = row.get(gender_col, "") if gender_col in row and pd.notna(row[gender_col]) else "درج نہیں"
    age_city_val = row.get(age_city_col, "") if age_city_col in row and pd.notna(row[age_city_col]) else "درج نہیں"
    edu_val = row.get(edu_col, "") if edu_col in row and pd.notna(row[edu_col]) else "درج نہیں"
    caste_val = row.get(caste_col, "") if caste_col in row and pd.notna(row[caste_col]) else "درج نہیں"
    req_val = row.get(req_col, "") if req_col in row and pd.notna(row[req_col]) else "عام مناسب رشتہ"

    wa_msg = f"السلام علیکم! مجھے رابطہ نکاح پورٹل پر پروفائل کوڈ {code_val} کی تفصیلات درکار ہیں۔"
    wa_url = f"https://wa.me/{ADMIN_WHATSAPP}?text={urllib.parse.quote(wa_msg)}"

    st.markdown(f"""
    <div class="profile-card">
        <div class="code-badge">پروفائل کوڈ: {code_val}</div>
        <div class="info-line"><strong>👤 نوعیت:</strong> {gender_val}</div>
        <div class="info-line"><strong>📍 عمر اور شہر:</strong> {age_city_val}</div>
        <div class="info-line"><strong>🎓 تعلیم / پیشہ:</strong> {edu_val}</div>
        <div class="info-line"><strong>🕌 ذات / مسلک:</strong> {caste_val}</div>
        <div class="info-line"><strong>📝 شرائط:</strong> {req_val}</div>
        <a class="wa-btn" href="{wa_url}" target="_blank">📲 کوڈ {code_val} کے لیے واٹس ایپ پر رابطہ کریں</a>
    </div>
    """, unsafe_allow_html=True)
