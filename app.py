import urllib.parse
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="رابطہ نکاح | سمارٹ میچنگ پورٹل",
    page_icon="💍",
    layout="wide",
)

# آپ کا واٹس ایپ نمبر (03077764432 -> 923077764432)
ADMIN_WHATSAPP = "923077764432"

# آپ کے JazzCash اکاؤنٹ کی تفصیل
JAZZCASH_NUMBER = "03006578684"
JAZZCASH_TITLE = "Muhammad Kashif Saleem"

# فائنل فیس پیکجز
PACKAGES = {
    "1 کارڈ پیکج — PKR 200": {"cards": 1, "fee": "PKR 200"},
    "5 کارڈز پیکج — PKR 650": {"cards": 5, "fee": "PKR 650"},
}

# گوگل شیٹ کی تفصیل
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
        padding: 24px 18px;
        border-radius: 18px;
        text-align: center;
        color: #ffffff;
        box-shadow: 0 10px 25px rgba(6, 78, 59, 0.18);
        border: 2px solid #d4af37;
        margin-bottom: 20px;
    }
    .hero-box h1 {
        color: #fef3c7;
        font-size: 2rem;
        margin-bottom: 6px;
    }
    .hero-box p {
        color: #ecfdf5;
        font-size: 1rem;
        margin: 0;
    }
    .pay-card {
        background: #ffffff;
        border: 2px solid #d4af37;
        border-radius: 16px;
        padding: 20px;
        margin: 14px 0;
        direction: rtl;
        text-align: right;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.06);
    }
    .profile-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 16px;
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
    }
    div.stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #1d4ed8 0%, #2563eb 100%) !important;
        color: #ffffff !important;
        border: none !important;
        font-weight: 700 !important;
        padding: 0.65rem 1.2rem !important;
        border-radius: 12px !important;
        box-shadow: 0 6px 16px rgba(37, 99, 235, 0.35) !important;
    }
    div.stButton > button[kind="primary"]:hover {
        background: linear-gradient(90deg, #1e40af 0%, #1d4ed8 100%) !important;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero-box">
    <h1>💍 رابطہ نکاح — سمارٹ میچنگ پورٹل</h1>
    <p>معلومات درج کریں، پیکج اور پیمنٹ اسکرین شاٹ لگائیں، اور اپنی شرائط کے مطابق میچنگ کارڈز دیکھیں</p>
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
    st.error("گوگل شیٹ سے ڈیٹا لوڈ نہیں ہو سکا۔ شیٹ کی شیئر سیٹنگ چیک کریں۔")
    st.stop()

if data.empty:
    st.warning("ابھی تک کسی پروفائل کو Code تفویض نہیں کیا گیا۔")
    st.stop()

gender_col = "رشتہ کس کے لیے درکار ہے؟"
edu_col = "تعلیم اور پیشہ / کاروبار"
age_city_col = "عمر اور موجودہ شہر"
caste_col = "ذات / برادری اور مسلک"
req_col = "مطلوبہ رشتے کی شرائط"

if "step" not in st.session_state:
    st.session_state.step = "form"

# قدم 1: لازمی معلومات (نام + واٹس ایپ نمبر) اور مطلوبہ شرائط
if st.session_state.step == "form":
    st.markdown("### 📝 قدم 1: اپنی معلومات اور مطلوبہ رشتے کی شرائط درج کریں")

    with st.form("matching_form"):
        u1, u2 = st.columns(2)
        with u1:
            user_name = st.text_input("آپ کا پورا نام *", placeholder="مثلاً: محمد کاشف")
        with u2:
            user_whatsapp = st.text_input("آپ کا واٹس ایپ نمبر *", placeholder="مثلاً: 03001234567")

        c1, c2 = st.columns(2)
        with c1:
            looking_for = st.selectbox(
                "آپ کو کیسا رشتہ درکار ہے؟",
                ["لڑکی کا رشتہ (Female)", "لڑکے کا رشتہ (Male)"]
            )
            pref_city = st.text_input("مطلوبہ شہر (اختیاری)", placeholder="مثلاً: Faisalabad, Lahore, Multan")
        with c2:
            pref_caste = st.text_input("مطلوبہ ذات / برادری / مسلک (اختیاری)", placeholder="مثلاً: Gujjar, Arain, Rajput, Sunni")
            pref_edu_age = st.text_input("تعلیم، پیشہ یا عمر کی کوئی خاص شرط (اختیاری)", placeholder="مثلاً: Doctor, Job, 25, 30")

        selected_pkg = st.radio(
            "پیکج منتخب کریں (آپ کو کتنے کارڈز دیکھنے ہیں؟)",
            list(PACKAGES.keys()),
            horizontal=True
        )

        form_submit = st.form_submit_button("➡️ آگے بڑھیں: فیس اور پیمنٹ اسکرین شاٹ")

    if form_submit:
        if not user_name.strip() or not user_whatsapp.strip():
            st.error("براہِ کرم اپنا نام اور واٹس ایپ نمبر لازمی درج کریں۔")
        else:
            pkg_info = PACKAGES[selected_pkg]
            st.session_state.criteria = {
                "user_name": user_name.strip(),
                "user_whatsapp": user_whatsapp.strip(),
                "looking_for": looking_for,
                "pref_city": pref_city.strip().lower(),
                "pref_caste": pref_caste.strip().lower(),
                "pref_edu_age": pref_edu_age.strip().lower(),
                "package_label": selected_pkg,
                "max_cards": pkg_info["cards"],
                "fee_text": pkg_info["fee"],
            }
            st.session_state.step = "payment"
            st.rerun()

# قدم 2: فیس کا اسکرین شاٹ بھیجنے کا آپشن + اسکرین شاٹ لگتے ہی نیلا بٹن
elif st.session_state.step == "payment":
    crit = st.session_state.criteria
    st.markdown("### 💳 قدم 2: سروس فیس ادا کریں اور پیمنٹ کا اسکرین شاٹ بھیجیں")

    st.markdown(f"""
    <div class="pay-card">
        <h4>ادائیگی کی تفصیل</h4>
        <p>• <strong>نام:</strong> {crit['user_name']} | <strong>واٹس ایپ:</strong> {crit['user_whatsapp']}</p>
        <p>• <strong>منتخب پیکج:</strong> {crit['package_label']} ({crit['max_cards']} کارڈ)</p>
        <p>• <strong>قابلِ ادائیگی فیس:</strong> <strong>{crit['fee_text']}</strong></p>
        <p>• <strong>JazzCash اکاؤنٹ نمبر:</strong> <strong>{JAZZCASH_NUMBER}</strong></p>
        <p>• <strong>اکاؤنٹ ہولڈر کا نام:</strong> <strong>{JAZZCASH_TITLE}</strong></p>
        <p>• <strong>طریقہ کار:</strong> JazzCash پر فیس بھیج کر اس کا اسکرین شاٹ نیچے اپ لوڈ کریں۔ اسکرین شاٹ لگتے ہی نیچے والا بٹن <strong>نیلا (Blue)</strong> ہو جائے گا جس سے آپ ایپ کے اندر داخل ہو سکیں گے۔</p>
    </div>
    """, unsafe_allow_html=True)

    wa_help_msg = (
        f"السلام علیکم! میرا نام {crit['user_name']} ہے اور واٹس ایپ نمبر {crit['user_whatsapp']} ہے۔ "
        f"میں نے رابطہ نکاح ایپ پر ({crit['package_label']}) منتخب کیا ہے اور JazzCash ({JAZZCASH_NUMBER}) پر فیس کے حوالے سے رابطہ کر رہا ہوں۔"
    )
    wa_help_url = f"https://wa.me/{ADMIN_WHATSAPP}?text={urllib.parse.quote(wa_help_msg)}"
    st.link_button("📲 فیس یا رہنمائی کے لیے واٹس ایپ پر رابطہ کریں", wa_help_url)

    uploaded_screenshot = st.file_uploader(
        "📸 JazzCash پیمنٹ کا اسکرین شاٹ یہاں اپ لوڈ کریں",
        type=["png", "jpg", "jpeg", "webp"]
    )

    if uploaded_screenshot is not None:
        st.image(uploaded_screenshot, caption="اپ لوڈ شدہ پیمنٹ اسکرین شاٹ", width=340)
        st.session_state.screenshot_name = uploaded_screenshot.name
        st.success("پیمنٹ کا اسکرین شاٹ لگ گیا ہے! اب نیچے نیلے بٹن پر کلک کر کے ایپ کے اندر داخل ہوں۔")
        if st.button("🔵 ایپ کے اندر داخل ہوں اور میچنگ کارڈز دیکھیں", type="primary"):
            st.session_state.step = "inside"
            st.rerun()
    else:
        st.info("پہلے JazzCash پیمنٹ کا اسکرین شاٹ اپ لوڈ کریں، اس کے بعد ایپ میں داخل ہونے کا بٹن نیلا ہو کر فعال ہو جائے گا۔")
        st.button("🔒 پہلے پیمنٹ اسکرین شاٹ اپ لوڈ کریں", disabled=True)

    if st.button("⬅️ معلومات / شرائط میں واپس جائیں"):
        st.session_state.step = "form"
        st.rerun()

# قدم 3: ایپ کے اندر داخل ہو کر صرف منتخب تعداد میں میچنگ کارڈز دکھانا
elif st.session_state.step == "inside":
    crit = st.session_state.criteria
    pool = data.copy()

    if gender_col in pool.columns:
        target_tag = "Female" if "Female" in crit["looking_for"] else "Male"
        gender_matches = pool[pool[gender_col].astype(str).str.contains(target_tag, case=False, na=False)]
        if not gender_matches.empty:
            pool = gender_matches

    def match_score(row):
        score = 0
        city_txt = str(row.get(age_city_col, "")).lower()
        caste_txt = str(row.get(caste_col, "")).lower()
        edu_txt = str(row.get(edu_col, "")).lower()
        req_txt = str(row.get(req_col, "")).lower()
        combined = f"{city_txt} {caste_txt} {edu_txt} {req_txt}"

        if crit["pref_city"] and crit["pref_city"] in city_txt:
            score += 3
        if crit["pref_caste"] and crit["pref_caste"] in caste_txt:
            score += 3
        if crit["pref_edu_age"]:
            for token in crit["pref_edu_age"].replace(",", " ").split():
                if token in combined:
                    score += 2
        return score

    pool = pool.copy()
    pool["_score"] = pool.apply(match_score, axis=1)
    pool = pool.sort_values(by="_score", ascending=False).head(crit["max_cards"])

    st.success(
        f"خوش آمدید {crit['user_name']} ({crit['package_label']}) — "
        f"آپ کی شرائط کے مطابق **{len(pool)}** میچنگ کارڈز:"
    )

    if st.button("🔄 نئی تلاش شروع کریں"):
        st.session_state.step = "form"
        st.session_state.pop("screenshot_name", None)
        st.rerun()

    for _, row in pool.iterrows():
        code_val = str(row.get("Code", "N/A")).strip()
        gender_val = row.get(gender_col, "") if gender_col in row and pd.notna(row[gender_col]) else "درج نہیں"
        age_city_val = row.get(age_city_col, "") if age_city_col in row and pd.notna(row[age_city_col]) else "درج نہیں"
        edu_val = row.get(edu_col, "") if edu_col in row and pd.notna(row[edu_col]) else "درج نہیں"
        caste_val = row.get(caste_col, "") if caste_col in row and pd.notna(row[caste_col]) else "درج نہیں"
        req_val = row.get(req_col, "") if req_col in row and pd.notna(row[req_col]) else "عام مناسب رشتہ"

        wa_msg = (
            f"السلام علیکم! میرا نام {crit['user_name']} ہے اور واٹس ایپ نمبر {crit['user_whatsapp']} ہے۔ "
            f"میں نے ({crit['package_label']}) کے تحت پروفائل کوڈ {code_val} کی تفصیلات کے لیے رابطہ کیا ہے۔"
        )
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
