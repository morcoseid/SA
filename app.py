import streamlit as st
import requests
import base64

# إعدادات الصفحة
st.set_page_config(page_title="نظام الإيصالات", page_icon="🧾", layout="centered")

# تصميم العنوان
st.markdown("<h2 style='text-align: center; color: #059669; font-family: sans-serif;'>نظام رفع إيصالات الدفع</h2>", unsafe_allow_html=True)
st.write("---")

# ضع هنا الرابط الخاص بـ Apps Script (اللي بينتهي بـ /exec)
APPS_SCRIPT_URL = "ضع_رابط_جوجل_هنا_الذي_ينتهي_بـ_exec"

# الواجهة
phone = st.text_input("رقم التليفون (للبحث في الشيت):", placeholder="مثال: 01012345678")
uploaded_file = st.file_uploader("اختر صورة الإيصال:", type=["png", "jpg", "jpeg", "pdf"])

if st.button("رفع الملف وحفظ البيانات", use_container_width=True):
    if not phone or not uploaded_file:
        st.warning("⚠️ برجاء إدخال رقم التليفون واختيار الملف أولاً.")
    else:
        with st.spinner("جاري الفحص والرفع... برجاء الانتظار ⏳"):
            # تحويل الصورة إلى كود (Base64) لإرسالها بأمان
            bytes_data = uploaded_file.getvalue()
            base64_encoded = base64.b64encode(bytes_data).decode("utf-8")
            
            # تجهيز البيانات للإرسال
            payload = {
                "phone": phone.strip(),
                "mimeType": uploaded_file.type,
                "fileBase64": base64_encoded
            }
            
            # إرسال البيانات إلى جوجل شيت
            try:
                response = requests.post(APPS_SCRIPT_URL, json=payload)
                result = response.json()
                
                if result.get("status") == "success":
                    st.success(result.get("message"))
                    st.balloons() # حركة احتفالية بسيطة عند النجاح
                else:
                    st.error(result.get("message"))
            except Exception as e:
                st.error("❌ حدث خطأ في الاتصال بالخادم، حاول مرة أخرى.")
