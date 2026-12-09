import base64
import os
import re
import urllib.parse
import pandas as pd
import streamlit as st
from PIL import Image

try:
    import pytesseract
    HAS_TESSERACT = True
except Exception:
    HAS_TESSERACT = False

st.set_page_config(
    page_title="رابطہ نکاح | سمارٹ میچنگ پورٹل",
    page_icon="💍",
    layout="wide",
)

# آپ کا واٹس ایپ نمبر (03077764432 -> 923077764432)
ADMIN_WHATSAPP = "923077764432"

# پس منظر کی تصدیق کے لیے اکاؤنٹ کی تفصیل (اسکرین پر سامنے شو نہیں ہوگی)
_EXPECTED_HOLDER = "Muhammad Kashif Saleem"
_EXPECTED_ACCT = "03006578684"

# فائنل فیس پیکجز
PACKAGES = {
    "1 کارڈ پیکج — PKR 200": {"cards": 1, "fee": "PKR 200"},
    "5 کارڈز پیکج — PKR 650": {"cards": 5, "fee": "PKR 650"},
}

# گوگل شیٹ کی تفصیل
SHEET_ID = "1v48ZeX_vWhSM0bfg9MF3Cm9YOcDfIgVF7mh9M4lMr1o"
SHEET_GID = "1871470616"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&gid={SHEET_GID}"

BG_FILE = "background.png"
RAW_BG_URL = "https://raw.githubusercontent.com/rabtanikahofficial-afk/RabtaNikah/main/background.png"


def get_bg_css(image_path: str, fallback_url: str) -> str:
    if os.path.exists(image_path):
        with open(image_path, "rb") as f:
            b64_img = base64.b64encode(f.read()).decode("utf-8")
        img_source = f'url("data:image/png;base64,{b64_img}")'
    else:
        img_source = f'url("{fallback_url}")'

    return f"""
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
        background-image:
            linear-gradient(rgba(255, 252, 245, 0.12), rgba(255, 252, 245, 0.18)),
            {img_source} !important;
        background-size: cover !important;
        background-position: center center !important;
        background-repeat: no-repeat !important;
        background-attachment: fixed !important;
        color: #111827;
    }}
    [data-testid="stHeader"], [data-testid="stBottom"] {{
        background: transparent !important;
    }}
    """


st.markdown(f"""
<style>
    {get_bg_css(BG_FILE, RAW_BG_URL)}

    [data-testid="stForm"] {{
        background: rgba(255, 255, 255, 0.88);
        padding: 24px;
        border-radius: 18px;
        border: 1.5px solid #d4af37;
        box-shadow: 0 10px 26px rgba(0, 0, 0, 0.08);
    }}

    label, .stMarkdown p, .stMarkdown h3, .stMarkdown h4 {{
        color: #111827 !important;
    }}

    input[type="text"], textarea {{
        background-color: #ffffff !important;
        color: #111827 !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 10px !important;
    }}

    input::placeholder {{
        color: #6b7280 !important;
        opacity: 1 !important;
    }}

    [data-baseweb="select"] > div {{
        background-color: #ffffff !important;
        color: #111827 !important;
        border-color: #cbd5e1 !important;
        border-radius: 10px !important;
    }}

    .hero-box {{
        background: linear-gradient(135deg, rgba(6, 78, 59, 0.95) 0%, rgba(4, 120, 87, 0.95) 100%);
        padding: 26px 20px;
        border-radius: 20px;
        text-align: center;
        color: #ffffff;
        box-shadow: 0 12px 28px rgba(6, 78, 59, 0.22);
        border: 2px solid #d4af37;
        margin-bottom: 22px;
    }}
    .hero-box h1 {{
        color: #fef3c7 !important;
        font-size: 2.05rem;
        margin-bottom: 6px;
    }}
    .hero-box p {{
        color: #ecfdf5 !important;
        font-size: 1rem;
        margin: 0;
    }}
    .pay-card {{
        background: rgba(255, 255, 255, 0.92);
        border: 2px solid #d4af37;
        border-radius: 18px;
        padding: 22px;
        margin: 14px 0;
        direction: rtl;
        text-align: right;
        box-shadow: 0 8px 22px rgba(0, 0, 0, 0.08);
    }}
    .profile-card {{
        background: rgba(255, 255, 255, 0.94);
        border-radius: 18px;
        padding: 20px;
        margin-bottom: 16px;
        border-right: 6px solid #047857;
        border-top: 1px solid #e5e7eb;
        border-left: 1px solid #e5e7eb;
        border-bottom: 1px solid #e5e7eb;
        box-shadow: 0 8px 22px rgba(0, 0, 0, 0.08);
        direction: rtl;
        text-align: right;
    }}
    .code-badge {{
        display: inline-block;
        background: #fef3c7;
        color: #92400e;
        border: 1px solid #f59e0b;
        padding: 4px 14px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.95rem;
        margin-bottom: 10px;
    }}
    .info-line {{
        font-size: 1.02rem;
        color: #1f2937;
        margin: 6px 0;
        line-height: 1.6;
    }}
    .wa-btn {{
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
    }}
    div.stButton > button[kind="primary"] {{
        background: linear-gradient(90deg, #1d4ed8 0%, #2563eb 100%) !important;
        color: #ffffff !important;
        border: none !important;
        font-weight: 700 !important;
        padding: 0.65rem 1.2rem !important;
        border-radius: 12px !important;
        box-shadow: 0 6px 16px rgba(37, 99, 235, 0.35) !important;
    }}
    div.stButton > button[kind="primary"]:hover {{
        background: linear-gradient(90deg, #1e40af 0%, #1d4ed8 100%) !important;
    }}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero-box">
    <h1>💍 رابطہ نکاح — سمارٹ میچنگ پورٹل</h1>
    <p>مکمل وقار، رازداری اور تصدیق شدہ ادائیگی کے ساتھ باوقار رشتوں کی تلاش</p>
</div>
""", unsafe_allow_html=True)


def verify_payment_screenshot(uploaded_file) -> tuple[bool, str]:
    """پس منظر میں اسکرین شاٹ کی تصدیق کرتا ہے؛ نام اسکرین پر ظاہر نہیں کرتا۔"""
    try:
        img = Image.open(uploaded_file).convert("RGB")
    except Exception:
        return False, "تصویر کھولی نہیں جا سکی۔ براہِ کرم واضح پیمنٹ اسکرین شاٹ اپ لوڈ کریں۔"

    if not HAS_TESSERACT:
        return False, "اسکرین شاٹ کی تصدیق کا نظام دستیاب نہیں ہے۔ براہِ کرم واٹس ایپ پر اسکرین شاٹ بھیجیں۔"

    try:
        extracted_text = pytesseract.image_to_string(img)
    except Exception:
        return False, "اسکرین شاٹ کا متن نہیں پڑھا جا سکا۔ براہِ کرم واضح پیمنٹ اسکرین شاٹ اپ لوڈ کریں۔"

    normalized = re.sub(r"\s+", " ", (extracted_text or "").lower()).strip()
    if not normalized:
        return False, "یہ درست پیمنٹ اسکرین شاٹ نہیں لگ رہا۔ براہِ کرم ادائیگی کی واضح رسید اپ لوڈ کریں۔"

    parts = [p.strip().lower() for p in _EXPECTED_HOLDER.split() if p.strip()]
    matched_parts = sum(1 for p in parts if p in normalized)
    digits_only = re.sub(r"\D", "", normalized)
    has_acct = _EXPECTED_ACCT in digits_only

    if matched_parts >= 2 or (matched_parts >= 1 and has_acct):
        return True, "پیمنٹ اسکرین شاٹ کی تصدیق ہو گئی ہے۔ اب نیچے نیلے بٹن سے ایپ میں داخل ہوں۔"

    return False, "یہ پیمنٹ اسکرین شاٹ درست نہیں لگ رہا۔ براہِ کرم متعلقہ ادائیگی کی رسید اپ لوڈ کریں۔"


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

# قدم 1: پہلے فارم میں ہی واضح انتخاب کہ لڑکے کے رشتے دیکھنے ہیں یا لڑکی کے
if st.session_state.step == "form":
    st.markdown("### 📝 قدم 1: اپنی معلومات اور مطلوبہ رشتے کی تفصیل درج کریں")

    with st.form("matching_form"):
        u1, u2 = st.columns(2)
        with u1:
            user_name = st.text_input("آپ کا پورا نام *", placeholder="مثلاً: محمد کاشف")
        with u2:
            user_whatsapp = st.text_input("آپ کا واٹس ایپ نمبر *", placeholder="مثلاً: 03001234567")

        target_choice = st.radio(
            "آپ کو کن کے رشتے دیکھنے ہیں؟ *",
            [
                "لڑکیوں کے رشتے دیکھنے ہیں (صرف لڑکیوں کے کارڈز)",
                "لڑکوں کے رشتے دیکھنے ہیں (صرف لڑکوں کے کارڈز)"
            ],
            horizontal=False
        )

        c1, c2 = st.columns(2)
        with c1:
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
            want_female = "لڑکیوں" in target_choice
            st.session_state.criteria = {
                "user_name": user_name.strip(),
                "user_whatsapp": user_whatsapp.strip(),
                "target_choice": target_choice,
                "target_gender": "Female" if want_female else "Male",
                "pref_city": pref_city.strip().lower(),
                "pref_caste": pref_caste.strip().lower(),
                "pref_edu_age": pref_edu_age.strip().lower(),
                "package_label": selected_pkg,
                "max_cards": pkg_info["cards"],
                "fee_text": pkg_info["fee"],
            }
            st.session_state.step = "payment"
            st.rerun()

# قدم 2: فیس کا اسکرین شاٹ + پس منظر میں تصدیق + نیلا بٹن
elif st.session_state.step == "payment":
    crit = st.session_state.criteria
    st.markdown("### 💳 قدم 2: سروس فیس ادا کریں اور پیمنٹ کا اسکرین شاٹ اپ لوڈ کریں")

    st.markdown(f"""
    <div class="pay-card">
        <h4>ادائیگی کی تفصیل</h4>
        <p>• <strong>نام:</strong> {crit['user_name']} | <strong>واٹس ایپ:</strong> {crit['user_whatsapp']}</p>
        <p>• <strong>مطلوبہ رشتے:</strong> {crit['target_choice']}</p>
        <p>• <strong>منتخب پیکج:</strong> {crit['package_label']} ({crit['max_cards']} کارڈ)</p>
        <p>• <strong>قابلِ ادائیگی فیس:</strong> <strong>{crit['fee_text']}</strong></p>
        <p>• <strong>ادائیگی کا اکاؤنٹ:</strong> JazzCash — <strong>{_EXPECTED_ACCT}</strong></p>
        <p>• <strong>طریقہ کار:</strong> فیس ادا کر کے ادائیگی کا اسکرین شاٹ نیچے اپ لوڈ کریں۔ تصدیق ہوتے ہی نیچے والا بٹن <strong>نیلا (Blue)</strong> ہو جائے گا۔</p>
    </div>
    """, unsafe_allow_html=True)

    wa_help_msg = (
        f"السلام علیکم! میرا نام {crit['user_name']} ہے اور واٹس ایپ نمبر {crit['user_whatsapp']} ہے۔ "
        f"میں نے ({crit['target_choice']}) اور ({crit['package_label']}) کے لیے فیس کے حوالے سے رابطہ کیا ہے۔"
    )
    wa_help_url = f"https://wa.me/{ADMIN_WHATSAPP}?text={urllib.parse.quote(wa_help_msg)}"
    st.link_button("📲 فیس یا رہنمائی کے لیے واٹس ایپ پر رابطہ کریں", wa_help_url)

    uploaded_screenshot = st.file_uploader(
        "📸 پیمنٹ کا اسکرین شاٹ یہاں اپ لوڈ کریں",
        type=["png", "jpg", "jpeg", "webp"]
    )

    if uploaded_screenshot is not None:
        st.image(uploaded_screenshot, caption="اپ لوڈ شدہ پیمنٹ اسکرین شاٹ", width=340)
        is_valid, reason_msg = verify_payment_screenshot(uploaded_screenshot)

        if is_valid:
            st.session_state.screenshot_name = uploaded_screenshot.name
            st.success(reason_msg)
            if st.button("🔵 ایپ کے اندر داخل ہوں اور میچنگ کارڈز دیکھیں", type="primary"):
                st.session_state.step = "inside"
                st.rerun()
        else:
            st.error(reason_msg)
            st.button("🔒 درست پیمنٹ اسکرین شاٹ درکار ہے", disabled=True)
    else:
        st.info("پہلے پیمنٹ کا اسکرین شاٹ اپ لوڈ کریں، اس کے بعد ایپ میں داخل ہونے کا بٹن فعال ہو جائے گا۔")
        st.button("🔒 پہلے پیمنٹ اسکرین شاٹ اپ لوڈ کریں", disabled=True)

    if st.button("⬅️ معلومات / شرائط میں واپس جائیں"):
        st.session_state.step = "form"
        st.rerun()

# قدم 3: صرف منتخب صنف (صرف لڑکیاں یا صرف لڑکے) کے میچنگ کارڈز
elif st.session_state.step == "inside":
    crit = st.session_state.criteria
    pool = data.copy()

    if gender_col in pool.columns:
        if crit["target_gender"] == "Female":
            pool = pool[pool[gender_col].astype(str).str.contains("Female|لڑکی", case=False, na=False)]
        else:
            pool = pool[pool[gender_col].astype(str).str.contains(r"\bMale\b|لڑکا", case=False, na=False, regex=True)]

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
        f"خوش آمدید {crit['user_name']} ({crit['target_choice']} | {crit['package_label']}) — "
        f"**{len(pool)}** میچنگ کارڈز:"
    )

    if st.button("🔄 نئی تلاش شروع کریں"):
        st.session_state.step = "form"
        st.session_state.pop("screenshot_name", None)
        st.rerun()

    if pool.empty:
        st.warning("اس صنف اور شرائط کے مطابق ابھی کوئی پروفائل دستیاب نہیں ہے۔")
    else:
        for _, row in pool.iterrows():
            code_val = str(row.get("Code", "N/A")).strip()
            gender_val = row.get(gender_col, "") if gender_col in row and pd.notna(row[gender_col]) else "درج نہیں"
            age_city_val = row.get(age_city_col, "") if age_city_col in row and pd.notna(row[age_city_col]) else "درج نہیں"
            edu_val = row.get(edu_col, "") if edu_col in row and pd.notna(row[edu_col]) else "درج نہیں"
            caste_val = row.get(caste_col, "") if caste_col in row and pd.notna(row[caste_col]) else "درج نہیں"
            req_val = row.get(req_col, "") if req_col in row and pd.notna(row[req_col]) else "عام مناسب رشتہ"

            wa_msg = (
                f"السلام علیکم! میرا نام {crit['user_name']} ہے اور واٹس ایپ نمبر {crit['user_whatsapp']} ہے۔ "
                f"میں نے ({crit['target_choice']} | {crit['package_label']}) کے تحت پروفائل کوڈ {code_val} کی تفصیلات کے لیے رابطہ کیا ہے۔"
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
