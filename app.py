import streamlit as st
import requests
import base64

# رابط الـ Web App الخاص بك
WEB_APP_URL = "https://script.google.com/macros/s/AKfycbz32SxUFHZ7WQTg-BmCAmJ4HcI7g3UurvwHOBfvrDkx3iFgZpCqD3hWHpatkl_Hr86Byg/exec"

# إعدادات الصفحة
st.set_page_config(page_title="نظام الإيصالات", page_icon="🧾", layout="centered")

# تنسيقات الواجهة باللغة العربية
st.markdown("""
    <style>
    p, h1, h2, h3, h4, h5, h6, label, div {
        direction: rtl; 
        text-align: right;
    }
    .stTextInput input {
        direction: ltr;
        text-align: center;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h2 style='text-align: center; color: #10b981;'>نظام رفع إيصالات الدفع</h2>", unsafe_allow_html=True)
st.markdown("---")

# خانة إدخال رقم التليفون
phone_number = st.text_input("رقم التليفون (للبحث في الشيت):", placeholder="مثال: 010xxxxxxxx")

# زر التحقق
if st.button("تحقق من البيانات أولاً 🔍", use_container_width=True):
    if phone_number.strip():
        with st.spinner("جاري فحص الشيت..."):
            try:
                response = requests.get(WEB_APP_URL, params={"phoneNumber": phone_number.strip()})
                data = response.json()
                
                if data.get("status") == "success":
                    st.success(f"✅ تم العثور على الاسم: **{data.get('name')}**")
                    
                    # التنبيه في حالة وجود إيصال مسبق
                    if data.get("hasReceipt"):
                        st.warning("⚠️ تنبيه: هذا الشخص له إيصال مرفوع بالفعل في الشيت! (رفع إيصال جديد سيقوم بتحديث اللينك القديم)")
                    else:
                        st.info("ℹ️ خانة الإيصال فارغة. يمكنك الرفع الآن.")
                        
                    st.session_state["verified_phone"] = phone_number.strip()
                elif data.get("status") == "not_found":
                    st.error("❌ رقم التليفون غير مسجل في الشيت.")
                    st.session_state["verified_phone"] = None
                elif data.get("status") == "duplicate":
                    st.error("❌ هذا الرقم متكرر أكثر من مرة في الشيت. برجاء تصحيح الشيت أولاً.")
                    st.session_state["verified_phone"] = None
                else:
                    st.error(f"❌ {data.get('message')}")
                    st.session_state["verified_phone"] = None
            except Exception as e:
                st.error("❌ حدث خطأ في الاتصال بالخادم. تأكد من إعدادات الـ Deploy.")
    else:
        st.warning("برجاء إدخال رقم التليفون.")

# قسم الرفع (يظهر فقط بعد نجاح التحقق)
if st.session_state.get("verified_phone") == phone_number.strip() and phone_number.strip():
    st.markdown("---")
    uploaded_file = st.file_uploader("اختر صورة الإيصال للرفع:", type=["jpg", "jpeg", "png", "pdf"])
    
    if uploaded_file is not None:
        if st.button("رفع وحفظ الإيصال 🚀", use_container_width=True, type="primary"):
            with st.spinner("جاري رفع الصورة للفولدر وتحديث الشيت..."):
                try:
                    # تحويل الصورة إلى Base64
                    file_bytes = uploaded_file.read()
                    base64_encoded = base64.b64encode(file_bytes).decode('utf-8')
                    
                    payload = {
                        "phoneNumber": phone_number.strip(),
                        "fileName": uploaded_file.name,
                        "mimeType": uploaded_file.type,
                        "fileData": base64_encoded
                    }
                    
                    # إرسال البيانات لجوجل
                    res = requests.post(WEB_APP_URL, json=payload)
                    res_data = res.json()
                    
                    if res_data.get("status") == "success":
                        st.balloons()
                        st.success(f"✅ {res_data.get('message')}")
                        st.session_state["verified_phone"] = None 
                    else:
                        st.error(f"❌ {res_data.get('message')}")
                except Exception as e:
                    st.error("❌ فشل أثناء رفع الملف.")
