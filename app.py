import base64
import hashlib
import os
import re
import urllib.parse

import pandas as pd
import streamlit as st
from PIL import Image, ImageEnhance, ImageOps

try:
    import pytesseract
    HAS_TESSERACT = True
except Exception:
    HAS_TESSERACT = False


# =========================================================
#  رابطہ نکاح — سمارٹ میچنگ پورٹل
#  اصل معلومات، فیس، اکاؤنٹ، گوگل شیٹ، میچنگ اور رجسٹریشن
# =========================================================

st.set_page_config(
    page_title="رابطہ نکاح | سمارٹ میچنگ پورٹل",
    page_icon="💍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# بنیادی معلومات — تبدیل نہیں کی گئیں
ADMIN_WHATSAPP = "923077764432"
REGISTRATION_FORM_URL = "https://forms.gle/3pQxUxPaaQX4H6QL6"

_EXPECTED_HOLDER = "Muhammad Kashif Saleem"
_EXPECTED_ACCT = "03006578684"

PACKAGES = {
    "1 کارڈ پیکج — PKR 200": {"cards": 1, "fee": "PKR 200", "amount": 200},
    "5 کارڈز پیکج — PKR 650": {"cards": 5, "fee": "PKR 650", "amount": 650},
}

SHEET_ID = "1v48ZeX_vWhSM0bfg9MF3Cm9YOcDfIgVF7mh9M4lMr1o"
SHEET_GID = "1871470616"
CSV_URL = (
    f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?"
    f"tqx=out:csv&gid={SHEET_GID}"
)

BG_FILE = "background.png"
RAW_BG_URL = (
    "https://raw.githubusercontent.com/rabtanikahofficial-afk/"
    "Rab​​taNikah/main/background.png"
).replace("\u200b", "")

# گوگل شیٹ کے اصل کالم نام
GENDER_COL = "رشتہ کس کے لیے درکار ہے؟"
EDU_COL = "تعلیم اور پیشہ / کاروبار"
AGE_CITY_COL = "عمر اور موجودہ شہر"
CASTE_COL = "ذات / برادری اور مسلک"
REQ_COL = "مطلوبہ رشتے کی شرائط"


@st.cache_resource
def get_used_receipts_store() -> dict:
    """اس سرور رن کے دوران استعمال شدہ رسیدوں کے ہیش اور ریفرنس نمبرز محفوظ رکھتا ہے۔"""
    return {
        "hashes": set(),
        "refs": set(),
    }


# =========================================================
#  ڈیزائن — صرف ظاہری انداز بہتر کیا گیا ہے
# =========================================================

def get_bg_css(image_path: str, fallback_url: str) -> str:
    if os.path.exists(image_path):
        with open(image_path, "rb") as image_file:
            b64_img = base64.b64encode(image_file.read()).decode("utf-8")
        image_source = f'url("data:image/png;base64,{b64_img}")'
    else:
        image_source = f'url("{fallback_url}")'

    return f"""
    .stApp {{
        background-image:
            linear-gradient(rgba(255, 252, 245, .90), rgba(255, 252, 245, .92)),
            {image_source};
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: #17211c;
    }}
    """


st.markdown(
    f"""
    <style>
    {get_bg_css(BG_FILE, RAW_BG_URL)}

    :root {{
        --emerald: #064e3b;
        --green: #047857;
        --gold: #d4af37;
        --cream: #fffaf0;
        --ink: #17211c;
    }}

    .block-container {{
        max-width: 1080px;
        padding-top: 1.4rem;
        padding-bottom: 3rem;
    }}

    [data-testid="stHeader"], [data-testid="stToolbar"] {{
        background: transparent;
    }}

    .hero-box {{
        background: linear-gradient(135deg, #063f31 0%, #047857 100%);
        padding: 30px 22px;
        border: 2px solid var(--gold);
        border-radius: 24px;
        text-align: center;
        color: white;
        box-shadow: 0 14px 34px rgba(6, 78, 59, .18);
        margin: 4px 0 24px 0;
    }}
    .hero-box h1 {{
        color: #fff2c6 !important;
        font-size: clamp(1.65rem, 4vw, 2.35rem);
        font-weight: 800;
        line-height: 1.5;
        margin: 0 0 8px 0;
    }}
    .hero-box p {{
        color: #ecfdf5 !important;
        font-size: 1.02rem;
        line-height: 1.9;
        margin: 0;
    }}

    .section-heading {{
        color: var(--emerald);
        font-size: 1.35rem;
        font-weight: 800;
        text-align: right;
        direction: rtl;
        border-right: 5px solid var(--gold);
        padding: 5px 12px 5px 0;
        margin: 20px 0 16px 0;
    }}

    .reg-banner {{
        background: rgba(255, 255, 255, .96);
        border: 1.5px solid var(--gold);
        border-radius: 20px;
        padding: 20px 22px;
        margin-bottom: 20px;
        direction: rtl;
        text-align: right;
        box-shadow: 0 8px 22px rgba(0, 0, 0, .06);
        line-height: 1.9;
    }}
    .reg-banner h4 {{
        color: var(--emerald) !important;
        font-size: 1.2rem;
        margin: 0 0 6px 0;
    }}
    .reg-banner p {{
        margin: 0 0 12px 0;
        font-size: 1rem;
    }}

    [data-testid="stForm"] {{
        background: rgba(255, 255, 255, .94);
        padding: 24px;
        border-radius: 20px;
        border: 1.5px solid var(--gold);
        box-shadow: 0 10px 28px rgba(0, 0, 0, .07);
    }}

    [data-testid="stWidgetLabel"] p,
    label, .stMarkdown p, .stMarkdown h3, .stMarkdown h4 {{
        color: var(--ink) !important;
    }}

    input, textarea {{
        background: #fff !important;
        color: #17211c !important;
        border-radius: 11px !important;
    }}

    input[type="text"], textarea {{
        border: 1.5px solid #d6ded8 !important;
    }}

    input::placeholder {{
        color: #7b8580 !important;
        opacity: 1;
    }}

    [data-baseweb="select"] > div {{
        background: #fff !important;
        border-radius: 11px !important;
        border-color: #d6ded8 !important;
    }}

    [data-testid="stRadio"] {{
        background: rgba(6, 78, 59, .045);
        border: 1px solid rgba(6, 78, 59, .13);
        border-radius: 14px;
        padding: 12px 16px;
    }}

    .pay-card {{
        background: rgba(255, 255, 255, .96);
        border: 1.5px solid var(--gold);
        border-radius: 20px;
        padding: 22px 24px;
        margin: 14px 0 20px 0;
        direction: rtl;
        text-align: right;
        box-shadow: 0 9px 24px rgba(0, 0, 0, .06);
        line-height: 1.95;
    }}
    .pay-card h4 {{
        color: var(--emerald) !important;
        font-size: 1.25rem;
        margin: 0 0 12px 0;
    }}
    .pay-card p {{
        margin: 7px 0;
        font-size: 1rem;
    }}

    .profile-card {{
        background: rgba(255, 255, 255, .97);
        border: 1px solid #e3e9e4;
        border-right: 6px solid var(--green);
        border-radius: 18px;
        padding: 20px 22px;
        margin: 14px 0;
        direction: rtl;
        text-align: right;
        box-shadow: 0 8px 22px rgba(0, 0, 0, .065);
        line-height: 1.9;
    }}
    .code-badge {{
        display: inline-block;
        background: #fff5d8;
        color: #805b0b;
        border: 1px solid var(--gold);
        padding: 5px 14px;
        border-radius: 999px;
        font-weight: 800;
        margin-bottom: 12px;
    }}
    .info-line {{
        font-size: 1rem;
        color: #25332b;
        margin: 6px 0;
        overflow-wrap: anywhere;
    }}
    .wa-btn {{
        display: block;
        width: 100%;
        box-sizing: border-box;
        text-align: center;
        background: linear-gradient(90deg, #15803d, #16a34a);
        color: #fff !important;
        text-decoration: none !important;
        font-weight: 800;
        font-size: 1rem;
        padding: 13px 16px;
        border-radius: 12px;
        margin-top: 15px;
        border: 1px solid #0f7134;
    }}

    div.stButton > button,
    div[data-testid="stFormSubmitButton"] > button,
    [data-testid="stLinkButton"] a {{
        border-radius: 12px !important;
        font-weight: 750 !important;
        min-height: 46px;
    }}

    div.stButton > button[kind="primary"],
    div[data-testid="stFormSubmitButton"] > button {{
        background: linear-gradient(90deg, #064e3b, #047857) !important;
        color: #fff !important;
        border: 1px solid var(--gold) !important;
        box-shadow: 0 6px 16px rgba(6, 78, 59, .16) !important;
    }}

    div.stButton > button[kind="primary"]:hover,
    div[data-testid="stFormSubmitButton"] > button:hover {{
        border-color: #b99327 !important;
        filter: brightness(1.04);
    }}

    [data-testid="stLinkButton"] a {{
        background: #e9f7ef;
        color: #075b3e !important;
        border: 1px solid #a8d5b9;
    }}

    [data-testid="stAlert"] {{
        border-radius: 13px;
    }}

    @media (max-width: 640px) {{
        .block-container {{
            padding: 1rem .8rem 2rem .8rem;
        }}
        .hero-box {{
            padding: 23px 14px;
            border-radius: 18px;
        }}
        [data-testid="stForm"] {{
            padding: 16px 13px;
        }}
        .pay-card, .profile-card, .reg-banner {{
            padding: 17px 14px;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# مرکزی ہیڈر
st.markdown(
    """
    <div class="hero-box">
        <h1>💍 رابطہ نکاح — سمارٹ میچنگ پورٹل</h1>
        <p>مکمل وقار، رازداری اور تصدیق شدہ ادائیگی کے ساتھ باوقار رشتوں کی تلاش</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
#  مددگار فنکشنز — OCR، رقم، ریفرنس اور دوبارہ استعمال کی روک تھام
# =========================================================

def _compute_image_hash(img: Image.Image) -> str:
    """تصویر کے پکسلز سے یکساں SHA-256 ہیش بناتا ہے۔"""
    normalized_img = ImageOps.exif_transpose(img).convert("RGB").resize((256, 256), Image.Resampling.BILINEAR)
    return hashlib.sha256(normalized_img.tobytes()).hexdigest()


def _extract_receipt_references(raw_text: str) -> set[str]:
    """رسید کے متن سے ریفرنس / STAN / ٹرانزیکشن نمبرز نکالتا ہے۔"""
    refs = set()
    text = (raw_text or "").lower()
    for m in re.finditer(
        r"(?:reference(?:\s*number)?|stan|rrn|tid|trx(?:\s*id)?|transaction\s*id)\s*[:\-–#]?\s*([a-z0-9]{5,20})",
        text,
    ):
        token = m.group(1).strip()
        if token and (not token.isdigit() or len(token) >= 5):
            refs.add(token)
    return refs


def _prepare_ocr_variants(img: Image.Image) -> list[Image.Image]:
    """تصویر کو سیدھا اور صاف کر کے OCR کے لیے مختلف زاویے/کنٹراسٹ تیار کرتا ہے۔"""
    oriented = ImageOps.exif_transpose(img).convert("RGB")
    w, h = oriented.size
    if max(w, h) < 1200:
        scale = 1200 / max(w, h)
        oriented = oriented.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)

    variants = []
    for angle in (0, 90, 270, 180):
        rotated = oriented.rotate(angle, expand=True) if angle else oriented
        gray = ImageOps.grayscale(rotated)
        contrasted = ImageEnhance.Contrast(ImageOps.autocontrast(gray)).enhance(1.8)
        variants.append(contrasted)
        bw = contrasted.point(lambda x: 255 if x > 145 else 0)
        variants.append(bw)
    return variants


def _has_recipient_match(raw_text: str) -> bool:
    """نام کے حصوں اور پورے یا ماسکڈ اکاؤنٹ نمبر (مثلاً 0300xxx8684) کی جانچ کرتا ہے۔"""
    normalized = re.sub(r"\s+", " ", (raw_text or "").lower()).strip()
    if not normalized:
        return False

    parts = [part.strip().lower() for part in _EXPECTED_HOLDER.split() if part.strip()]
    matched_parts = sum(1 for part in parts if part in normalized)

    digits_only = re.sub(r"\D", "", normalized)
    exact_acct = _EXPECTED_ACCT in digits_only
    prefix_match = _EXPECTED_ACCT[:4] in digits_only
    suffix_match = _EXPECTED_ACCT[-4:] in digits_only
    masked_match = prefix_match and suffix_match

    return exact_acct or matched_parts >= 2 or (matched_parts >= 1 and masked_match)


def _has_expected_amount(raw_text: str, required_amount: int) -> tuple[bool, bool]:
    """
    واپس کرتا ہے: (مطلوبہ_رقم_ملی_یا_نہیں، کوئی_اور_رقم_واضح_ملی_یا_نہیں)
    """
    text = (raw_text or "").lower()
    cleaned_for_amt = re.sub(r"0300\w*\d{4}", " ", text)
    cleaned_for_amt = re.sub(r"\b\d{10,}\b", " ", cleaned_for_amt)

    candidates = []
    for m in re.finditer(r"(?:pkr|rs\.?|amount|paid|total)?\s*[:\-]?\s*(\d{2,5})(?:\.\d{1,2})?", cleaned_for_amt):
        val = int(m.group(1))
        if 50 <= val <= 50000 and val not in (2024, 2025, 2026, 2027):
            candidates.append(val)

    has_req = required_amount in candidates
    has_other = any(v != required_amount for v in candidates)
    return has_req, has_other


def verify_payment_screenshot(uploaded_file, required_amount: int) -> tuple[bool, str, dict]:
    """
    اسکرین شاٹ کی تصدیق کرتا ہے اور پہلے سے استعمال شدہ رسید/ریفرنس کو دوبارہ چلنے سے روکتا ہے۔
    واپس کرتا ہے: (درست_ہے_یا_نہیں، پیغام، رسید_کی_تفصیل)
    """
    empty_meta = {"img_hash": "", "refs": set()}

    try:
        uploaded_file.seek(0)
        img = Image.open(uploaded_file)
        img.load()
    except Exception:
        return False, "تصویر کھولی نہیں جا سکی۔ براہِ کرم واضح پیمنٹ اسکرین شاٹ اپ لوڈ کریں۔", empty_meta

    img_hash = _compute_image_hash(img)
    store = get_used_receipts_store()

    if img_hash in store["hashes"]:
        return (
            False,
            "یہ پیمنٹ اسکرین شاٹ پہلے ہی استعمال ہو چکا ہے۔ نئے کارڈز دیکھنے کے لیے نئی ادائیگی کی رسید اپ لوڈ کریں۔",
            {"img_hash": img_hash, "refs": set()},
        )

    if not HAS_TESSERACT:
        return False, "اسکرین شاٹ کی تصدیق کا نظام دستیاب نہیں ہے۔ براہِ کرم واٹس ایپ پر اسکرین شاٹ بھیجیں۔", empty_meta

    collected_texts = []
    ocr_succeeded = False

    try:
        for variant in _prepare_ocr_variants(img):
            for psm in ("--psm 6", "--psm 4", "--psm 11"):
                try:
                    txt = pytesseract.image_to_string(variant, config=psm)
                    ocr_succeeded = True
                    if txt and txt.strip():
                        collected_texts.append(txt)
                except Exception:
                    continue
    except Exception:
        return False, "اسکرین شاٹ کا متن نہیں پڑھا جا سکا۔ براہِ کرم واضح پیمنٹ اسکرین شاٹ اپ لوڈ کریں۔", empty_meta

    combined_text = "\n".join(collected_texts).strip()
    if not combined_text and not ocr_succeeded:
        return False, "اسکرین شاٹ کا متن نہیں پڑھا جا سکا۔ براہِ کرم واضح پیمنٹ اسکرین شاٹ اپ لوڈ کریں۔", empty_meta

    if not combined_text:
        return False, "یہ درست پیمنٹ اسکرین شاٹ نہیں لگ رہا۔ براہِ کرم ادائیگی کی واضح رسید اپ لوڈ کریں۔", empty_meta

    extracted_refs = _extract_receipt_references(combined_text)
    if extracted_refs & store["refs"]:
        return (
            False,
            "اس ٹرانزیکشن / ریفرنس نمبر کی رسید پہلے استعمال ہو چکی ہے۔ دوبارہ اسی رسید سے کارڈز نہیں کھلیں گے۔",
            {"img_hash": img_hash, "refs": extracted_refs},
        )

    if not _has_recipient_match(combined_text):
        return False, "یہ پیمنٹ اسکرین شاٹ درست نہیں لگ رہا۔ براہِ کرم متعلقہ ادائیگی کی رسید اپ لوڈ کریں۔", empty_meta

    has_req, has_other = _has_expected_amount(combined_text, required_amount)
    if has_req:
        return (
            True,
            "پیمنٹ اسکرین شاٹ اور منتخب پیکج کی رقم کی تصدیق ہو گئی ہے۔ اب نیچے بٹن سے ایپ میں داخل ہوں۔",
            {"img_hash": img_hash, "refs": extracted_refs},
        )

    if has_other:
        return (
            False,
            f"اس رسید کی رقم منتخب پیکج (PKR {required_amount}) کے مطابق نہیں ہے۔ براہِ کرم PKR {required_amount} کی درست رسید اپ لوڈ کریں یا پیکج تبدیل کریں۔",
            empty_meta,
        )

    return (
        False,
        f"رسید میں منتخب پیکج کی رقم (PKR {required_amount}) واضح نہیں پڑھی جا سکی۔ براہِ کرم واضح رسید اپ لوڈ کریں۔",
        empty_meta,
    )


@st.cache_data(ttl=60)
def load_profiles(url: str) -> pd.DataFrame:
    df = pd.read_csv(url)
    df.columns = [str(column).strip() for column in df.columns]

    if "Code" not in df.columns:
        return pd.DataFrame()

    df["Code"] = df["Code"].astype(str).str.strip()
    df = df[
        df["Code"].notna()
        & (df["Code"] != "")
        & (df["Code"].str.lower() != "nan")
    ]
    return df


def calculate_match_score(row, criteria) -> int:
    score = 0
    city_txt = str(row.get(AGE_CITY_COL, "")).lower()
    caste_txt = str(row.get(CASTE_COL, "")).lower()
    edu_txt = str(row.get(EDU_COL, "")).lower()
    req_txt = str(row.get(REQ_COL, "")).lower()
    combined = f"{city_txt} {caste_txt} {edu_txt} {req_txt}"

    if criteria["pref_city"] and criteria["pref_city"] in city_txt:
        score += 3
    if criteria["pref_caste"] and criteria["pref_caste"] in caste_txt:
        score += 3
    if criteria["pref_edu_age"]:
        for token in criteria["pref_edu_age"].replace(",", " ").split():
            if token in combined:
                score += 2
    return score


def make_whatsapp_url(message: str) -> str:
    return (
        f"https://wa.me/{ADMIN_WHATSAPP}"
        f"?text={urllib.parse.quote(message)}"
    )


# =========================================================
#  گوگل شیٹ سے پروفائلز لوڈ کرنا
# =========================================================

try:
    data = load_profiles(CSV_URL)
except Exception:
    st.error("گوگل شیٹ سے ڈیٹا لوڈ نہیں ہو سکا۔ شیٹ کی شیئر سیٹنگ چیک کریں۔")
    st.stop()

if data.empty:
    st.warning("ابھی تک کسی پروفائل کو Code تفویض نہیں کیا گیا۔")
    st.stop()


# سیشن کی ابتدائی حالت
if "step" not in st.session_state:
    st.session_state.step = "form"


# =========================================================
#  قدم 1 — نئی رجسٹریشن یا صارف کی معلومات اور مطلوبہ رشتے
# =========================================================

if st.session_state.step == "form":
    st.markdown(
        """
        <div class="reg-banner">
            <h4>📝 نیا رشتہ رجسٹر کروانا ہے؟ (New Registration)</h4>
            <p>اگر آپ رابطہ نکاح میں اپنا یا اپنے خاندان کے فرد کا پروفائل شامل کروانا چاہتے ہیں تو نیچے رجسٹریشن فارم کھول کر تفصیل درج کریں۔</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.link_button(
        "✨ نیا رجسٹریشن فارم کھولیں (New Registration)",
        REGISTRATION_FORM_URL,
        use_container_width=True,
    )

    st.markdown(
        '<div class="section-heading">🔎 قدم 1: رشتے تلاش کرنے کے لیے اپنی معلومات درج کریں</div>',
        unsafe_allow_html=True,
    )

    with st.form("matching_form"):
        u1, u2 = st.columns(2)

        with u1:
            user_name = st.text_input(
                "آپ کا پورا نام *",
                placeholder="مثلاً: محمد کاشف",
            )

        with u2:
            user_whatsapp = st.text_input(
                "آپ کا واٹس ایپ نمبر *",
                placeholder="مثلاً: 03001234567",
            )

        target_choice = st.radio(
            "آپ کو کن کے رشتے دیکھنے ہیں؟ *",
            [
                "لڑکیوں کے رشتے دیکھنے ہیں (صرف لڑکیوں کے کارڈز)",
                "لڑکوں کے رشتے دیکھنے ہیں (صرف لڑکوں کے کارڈز)",
            ],
            horizontal=False,
        )

        c1, c2 = st.columns(2)

        with c1:
            pref_city = st.text_input(
                "مطلوبہ شہر (اختیاری)",
                placeholder="مثلاً: Faisalabad, Lahore, Multan",
            )

        with c2:
            pref_caste = st.text_input(
                "مطلوبہ ذات / برادری / مسلک (اختیاری)",
                placeholder="مثلاً: Gujjar, Arain, Rajput, Sunni",
            )

        pref_edu_age = st.text_input(
            "تعلیم، پیشہ یا عمر کی کوئی خاص شرط (اختیاری)",
            placeholder="مثلاً: Doctor, Job, 25, 30",
        )

        selected_pkg = st.radio(
            "پیکج منتخب کریں (آپ کو کتنے کارڈز دیکھنے ہیں؟)",
            list(PACKAGES.keys()),
            horizontal=True,
        )

        form_submit = st.form_submit_button(
            "➡️ آگے بڑھیں: فیس اور پیمنٹ اسکرین شاٹ",
            use_container_width=True,
        )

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
                "required_amount": pkg_info["amount"],
            }

            st.session_state.step = "payment"
            st.rerun()


# =========================================================
#  قدم 2 — فیس، واٹس ایپ مدد اور پیمنٹ اسکرین شاٹ
# =========================================================

elif st.session_state.step == "payment":
    crit = st.session_state.criteria

    st.markdown(
        '<div class="section-heading">💳 قدم 2: سروس فیس ادا کریں اور پیمنٹ کا اسکرین شاٹ اپ لوڈ کریں</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="pay-card">
            <h4>ادائیگی کی تفصیل</h4>
            <p>• <strong>نام:</strong> {crit['user_name']} | <strong>واٹس ایپ:</strong> {crit['user_whatsapp']}</p>
            <p>• <strong>مطلوبہ رشتے:</strong> {crit['target_choice']}</p>
            <p>• <strong>منتخب پیکج:</strong> {crit['package_label']} ({crit['max_cards']} کارڈ)</p>
            <p>• <strong>قابلِ ادائیگی فیس:</strong> <strong>{crit['fee_text']}</strong></p>
            <p>• <strong>ادائیگی کا اکاؤنٹ:</strong> JazzCash — <strong>{_EXPECTED_ACCT}</strong></p>
            <p>• <strong>طریقہ کار:</strong> ہر نئی تلاش کے لیے نئی ادائیگی کی رسید اپ لوڈ کریں۔ ایک رسید صرف ایک بار استعمال ہو سکتی ہے۔</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    wa_help_msg = (
        f"السلام علیکم! میرا نام {crit['user_name']} ہے اور واٹس ایپ نمبر {crit['user_whatsapp']} ہے۔ "
        f"میں نے ({crit['target_choice']}) اور ({crit['package_label']}) کے لیے فیس کے حوالے سے رابطہ کیا ہے۔"
    )
    wa_help_url = make_whatsapp_url(wa_help_msg)

    st.link_button(
        "📲 فیس یا رہنمائی کے لیے واٹس ایپ پر رابطہ کریں",
        wa_help_url,
        use_container_width=True,
    )

    uploaded_screenshot = st.file_uploader(
        "📸 پیمنٹ کا اسکرین شاٹ یہاں اپ لوڈ کریں",
        type=["png", "jpg", "jpeg", "webp"],
    )

    if uploaded_screenshot is not None:
        st.image(
            uploaded_screenshot,
            caption="اپ لوڈ شدہ پیمنٹ اسکرین شاٹ",
            width=340,
        )

        is_valid, reason_msg, receipt_meta = verify_payment_screenshot(
            uploaded_screenshot,
            crit["required_amount"],
        )

        if is_valid:
            st.success(reason_msg)

            if st.button(
                "🔵 ایپ کے اندر داخل ہوں اور میچنگ کارڈز دیکھیں",
                type="primary",
                use_container_width=True,
            ):
                store = get_used_receipts_store()
                if receipt_meta.get("img_hash"):
                    store["hashes"].add(receipt_meta["img_hash"])
                for ref_code in receipt_meta.get("refs") or set():
                    store["refs"].add(ref_code)

                st.session_state.screenshot_name = uploaded_screenshot.name
                st.session_state.step = "inside"
                st.rerun()
        else:
            st.error(reason_msg)
            st.button(
                "🔒 نئی اور درست پیمنٹ رسید درکار ہے",
                disabled=True,
                use_container_width=True,
            )
    else:
        st.info(
            "پہلے پیمنٹ کا اسکرین شاٹ اپ لوڈ کریں، اس کے بعد ایپ میں داخل ہونے کا بٹن فعال ہو جائے گا۔"
        )
        st.button(
            "🔒 پہلے پیمنٹ اسکرین شاٹ اپ لوڈ کریں",
            disabled=True,
            use_container_width=True,
        )

    if st.button(
        "⬅️ معلومات / شرائط میں واپس جائیں",
        use_container_width=True,
    ):
        st.session_state.step = "form"
        st.rerun()


# =========================================================
#  قدم 3 — منتخب صنف کے مطابق میچنگ کارڈز
# =========================================================

elif st.session_state.step == "inside":
    crit = st.session_state.criteria
    pool = data.copy()

    if GENDER_COL in pool.columns:
        if crit["target_gender"] == "Female":
            pool = pool[
                pool[GENDER_COL].astype(str).str.contains(
                    "Female|لڑکی",
                    case=False,
                    na=False,
                )
            ]
        else:
            pool = pool[
                pool[GENDER_COL].astype(str).str.contains(
                    r"\bMale\b|لڑکا",
                    case=False,
                    na=False,
                    regex=True,
                )
            ]

    pool = pool.copy()
    pool["_score"] = pool.apply(
        lambda row: calculate_match_score(row, crit),
        axis=1,
    )
    pool = pool.sort_values(
        by="_score",
        ascending=False,
    ).head(crit["max_cards"])

    st.markdown(
        '<div class="section-heading">🤝 آپ کے لیے موزوں میچنگ کارڈز</div>',
        unsafe_allow_html=True,
    )

    st.success(
        f"خوش آمدید {crit['user_name']} ({crit['target_choice']} | "
        f"{crit['package_label']}) — **{len(pool)}** میچنگ کارڈز:"
    )

    if st.button(
        "🔄 نئی تلاش شروع کریں",
        use_container_width=True,
    ):
        st.session_state.step = "form"
        st.session_state.pop("screenshot_name", None)
        st.rerun()

    if pool.empty:
        st.warning("اس صنف اور شرائط کے مطابق ابھی کوئی پروفائل دستیاب نہیں ہے۔")
    else:
        for _, row in pool.iterrows():
            code_val = str(row.get("Code", "N/A")).strip()

            gender_val = (
                row.get(GENDER_COL, "")
                if GENDER_COL in row and pd.notna(row[GENDER_COL])
                else "درج نہیں"
            )
            age_city_val = (
                row.get(AGE_CITY_COL, "")
                if AGE_CITY_COL in row and pd.notna(row[AGE_CITY_COL])
                else "درج نہیں"
            )
            edu_val = (
                row.get(EDU_COL, "")
                if EDU_COL in row and pd.notna(row[EDU_COL])
                else "درج نہیں"
            )
            caste_val = (
                row.get(CASTE_COL, "")
                if CASTE_COL in row and pd.notna(row[CASTE_COL])
                else "درج نہیں"
            )
            req_val = (
                row.get(REQ_COL, "")
                if REQ_COL in row and pd.notna(row[REQ_COL])
                else "عام مناسب رشتہ"
            )

            wa_msg = (
                f"السلام علیکم! میرا نام {crit['user_name']} ہے اور واٹس ایپ نمبر {crit['user_whatsapp']} ہے۔ "
                f"میں نے ({crit['target_choice']} | {crit['package_label']}) کے تحت "
                f"پروفائل کوڈ {code_val} کی تفصیلات کے لیے رابطہ کیا ہے۔"
            )
            wa_url = make_whatsapp_url(wa_msg)

            st.markdown(
                f"""
                <div class="profile-card">
                    <div class="code-badge">پروفائل کوڈ: {code_val}</div>
                    <div class="info-line"><strong>👤 نوعیت:</strong> {gender_val}</div>
                    <div class="info-line"><strong>📍 عمر اور شہر:</strong> {age_city_val}</div>
                    <div class="info-line"><strong>🎓 تعلیم / پیشہ:</strong> {edu_val}</div>
                    <div class="info-line"><strong>🕌 ذات / مسلک:</strong> {caste_val}</div>
                    <div class="info-line"><strong>📝 شرائط:</strong> {req_val}</div>
                    <a class="wa-btn" href="{wa_url}" target="_blank" rel="noopener noreferrer">
                        📲 کوڈ {code_val} کے لیے واٹس ایپ پر رابطہ کریں
                    </a>
                </div>
                """,
                unsafe_allow_html=True,
            )


# فوٹر
st.markdown(
    """
    <div style="
        text-align:center;
        margin-top:30px;
        padding:16px 10px;
        color:#315346;
        border-top:1px solid rgba(212,175,55,.65);
        font-size:.92rem;
        direction:rtl;
    ">
        💍 رابطہ نکاح — باوقار اور سنجیدہ رشتوں کی تلاش
    </div>
    """,
    unsafe_allow_html=True,
)
