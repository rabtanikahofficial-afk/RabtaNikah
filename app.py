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
