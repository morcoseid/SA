import streamlit as st
import requests
import base64

# إعدادات الصفحة
st.set_page_config(page_title="نظام الإيصالات", page_icon="🧾", layout="centered")

# CSS لتجميل الواجهة وجعلها رقيقة وهادئة
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700&display=swap');

* {
    font-family: 'Tajawal', sans-serif !important;
}
.stApp {
    background-color: #fafafa; /* خلفية هادئة جداً */
}
/* إخفاء القوائم الافتراضية لستريمليت لشكل أنظف */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* تجميل الكارت الذي يظهر فيه اسم الشخص */
.info-card {
    background-color: #ffffff;
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.03);
    border: 1px solid #f0f0f0;
    margin-top: 15px;
    margin-bottom: 25px;
    direction: rtl;
    text-align: right;
}
.info-card p {
    color: #555555;
    font-size: 16px;
    margin-bottom: 10px;
}
.info-card span {
    color: #10b981; /* لون أخضر نعناعي هادئ للبيانات */
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

st.markdown("<h2 style='text-align: center; color: #10b981; font-weight: 700;'>نظام رفع إيصالات الدفع</h2>", unsafe_allow_html=True)
st.write("---")

# ضع هنا الرابط الخاص بـ Apps Script
APPS_SCRIPT_URL = "ضع_رابط_جوجل_هنا_الذي_ينتهي_بـ_exec"

# استخدام Session State لحفظ بيانات الشخص بعد البحث
if 'user_data' not in st.session_state:
    st.session_state.user_data = None
if 'searched_phone' not in st.session_state:
    st.session_state.searched_phone = ""

phone = st.text_input("رقم التليفون (للبحث في الشيت):", placeholder="مثال: 01012345678")

# --- الخطوة الأولى: البحث عن البيانات ---
if st.button("🔍 تحقق من البيانات أولاً", use_container_width=True):
    if phone:
        with st.spinner("جاري التحقق من الشيت... ⏳"):
            payload = {"action": "check", "phone": phone.strip()}
            try:
                response = requests.post(APPS_SCRIPT_URL, json=payload)
                result = response.json()
                
                if result.get("status") == "success":
                    st.session_state.user_data = result
                    st.session_state.searched_phone = phone.strip()
                    st.success("✅ البيانات صحيحة والشخص غير متكرر.")
                else:
                    st.session_state.user_data = None
                    st.error(result.get("message"))
            except Exception as e:
                st.error("❌ حدث خطأ في الاتصال بالخادم.")
    else:
        st.warning("⚠️ برجاء إدخال رقم التليفون للبحث.")

# --- الخطوة الثانية: عرض البيانات والرفع ---
# لن تظهر هذه الخطوة إلا إذا تم البحث بنجاح والرقم لم يتغير
if st.session_state.user_data and st.session_state.searched_phone == phone.strip():
    user = st.session_state.user_data
    
    # عرض الكارت الأنيق بمعلومات الشخص
    st.markdown(f"""
    <div class="info-card">
        <p>👤 <b>الاسم المسجل:</b> <span>{user['name']}</span></p>
        <p>🏠 <b>الغرفة الأم:</b> <span>{user['group']}</span></p>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader("اختر صورة الإيصال لهذا الشخص:", type=["png", "jpg", "jpeg", "pdf"])
    
    if st.button("📤 رفع الإيصال", use_container_width=True):
        if uploaded_file:
            with st.spinner("جاري رفع الإيصال وحفظ الرابط في الشيت... ⏳"):
                bytes_data = uploaded_file.getvalue()
                base64_encoded = base64.b64encode(bytes_data).decode("utf-8")
                
                payload = {
                    "action": "upload",
                    "phone": st.session_state.searched_phone,
                    "mimeType": uploaded_file.type,
                    "fileBase64": base64_encoded
                }
                
                try:
                    response = requests.post(APPS_SCRIPT_URL, json=payload)
                    result = response.json()
                    
                    if result.get("status") == "success":
                        st.success(result.get("message"))
                        st.balloons()
                        # تصفير البيانات للبدء في شخص جديد
                        st.session_state.user_data = None
                        st.session_state.searched_phone = ""
                    else:
                        st.error(result.get("message"))
                except Exception as e:
                    st.error("❌ حدث خطأ أثناء الرفع.")
        else:
            st.warning("⚠️ برجاء اختيار ملف الصورة أولاً.")
