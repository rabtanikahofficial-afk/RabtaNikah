import pandas as pd
import streamlit as st

st.set_page_config(page_title="رابطہ نکاح - Rabta Nikah", layout="wide")

SHEET_ID = "1v48ZEx_vWhSM0bfg9MF3Cm9YOcDfIgVF7mh9M4lMr1o"
SHEET_GID = "1871470616"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={SHEET_GID}"

st.title("💍 رابطہ نکاح (Rabta Nikah) — میچنگ پورٹل")
st.caption("مکمل رازداری کے ساتھ باوقار رشتوں کی تلاش — رابطے کے لیے پروفائل کوڈ نوٹ کریں۔")

@st.cache_data(ttl=120)
def load_profiles(url: str) -> pd.DataFrame:
    df = pd.read_csv(url)
    df.columns = [c.strip() for c in df.columns]
    if "Code" not in df.columns:
        return pd.DataFrame()
    df["Code"] = df["Code"].astype(str).str.strip()
    df = df[df["Code"].notna() & (df["Code"] != "") & (df["Code"].str.lower() != "nan")]
    return df

try:
    data = load_profiles(CSV_URL)
except Exception:
    st.error("گوگل شیٹ سے ڈیٹا نہیں پڑھا جا سکا۔ چیک کریں کہ شیٹ 'Anyone with the link can view' پر سیٹ ہے۔")
    st.stop()

if data.empty:
    st.info("ابھی تک کسی پروفائل کو Code تفویض نہیں کیا گیا۔ شیٹ کے Code کالم میں کوڈ درج کریں۔")
    st.stop()

gender_col = "رشتہ کس کے لیے درکار ہے؟"
edu_col = "تعلیم اور پیشہ / کاروبار"
age_city_col = "عمر اور موجودہ شہر"
caste_col = "ذات / برادری اور مسلک"
req_col = "مطلوبہ رشتے کی شرائط"

col1, col2 = st.columns(2)

with col1:
    if gender_col in data.columns:
        gender_options = ["سب"] + sorted(data[gender_col].dropna().astype(str).unique().tolist())
        selected_gender = st.selectbox("رشتہ کس کے لیے درکار ہے؟", gender_options)
    else:
        selected_gender = "سب"

with col2:
    search_text = st.text_input("شہر، عمر، تعلیم یا ذات سے تلاش کریں", placeholder="مثلاً Lahore, Doctor, Gujjar, 28")

filtered = data.copy()
if selected_gender != "سب" and gender_col in filtered.columns:
    filtered = filtered[filtered[gender_col].astype(str) == selected_gender]

if search_text.strip():
    q = search_text.strip().lower()
    check_cols = [c for c in [edu_col, age_city_col, caste_col, req_col, "Code"] if c in filtered.columns]
    mask = pd.Series(False, index=filtered.index)
    for c in check_cols:
        mask = mask | filtered[c].astype(str).str.lower().str.contains(q, na=False)
    filtered = filtered[mask]

st.write(f"**موجودہ پروفائلز:** {len(filtered)}")

for _, row in filtered.iterrows():
    code_val = row.get("Code", "N/A")
    with st.container(border=True):
        st.subheader(f"پروفائل کوڈ: {code_val}")
        if gender_col in row and pd.notna(row[gender_col]):
            st.write(f"**نوعیت:** {row[gender_col]}")
        if age_city_col in row and pd.notna(row[age_city_col]):
            st.write(f"**عمر اور شہر:** {row[age_city_col]}")
        if edu_col in row and pd.notna(row[edu_col]):
            st.write(f"**تعلیم / پیشہ:** {row[edu_col]}")
        if caste_col in row and pd.notna(row[caste_col]):
            st.write(f"**ذات / مسلک:** {row[caste_col]}")
        if req_col in row and pd.notna(row[req_col]):
            st.write(f"**شرائط:** {row[req_col]}")
        st.info(f"تفصیل اور رابطے کے لیے **کوڈ `{code_val}`** کے ساتھ ایڈمن سے رابطہ کریں۔")
