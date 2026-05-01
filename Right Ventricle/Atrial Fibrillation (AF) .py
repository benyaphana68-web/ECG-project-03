import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import random

def generate_signal(t):
    """
    สร้างสัญญาณ Atrial Fibrillation (AF)
    ลักษณะ: ไม่มี P-wave, มีคลื่นสั่นที่ Baseline (f-waves), 
    และจังหวะ RR interval ไม่สม่ำเสมออย่างสมบูรณ์
    """
    np.random.seed(42)
    random.seed(42)
    y_af = np.zeros(len(t))
    duration = t[-1] if len(t) > 0 else 4.0

    def gaussian(tt, center, sig, amp):
        return amp * np.exp(-0.5 * ((tt - center) / sig) ** 2)

    # 1. สร้าง Fibrillatory Baseline (f-waves)
    for freq in np.arange(3.0, 12.0, 1.2):
        amp_f = np.random.uniform(0.015, 0.05)
        phase_f = np.random.uniform(0, 2 * np.pi)
        y_af += amp_f * np.sin(2 * np.pi * freq * t + phase_f)

    # 2. สร้าง QRS ปกติ แต่ RR interval ไม่สม่ำเสมอ (Irregularly Irregular)
    bt = 0.2
    while bt < duration:
        rr_interval = random.uniform(0.45, 1.15)
        
        y_af += gaussian(t, bt + 0.00, 0.010, -0.15) # Q
        y_af += gaussian(t, bt + 0.02, 0.007, 1.00)  # R
        y_af += gaussian(t, bt + 0.04, 0.010, -0.25) # S
        y_af += gaussian(t, bt + 0.20, 0.050, 0.25)  # T
        
        bt += rr_interval

    # 3. ใส่ Baseline Wander และ Noise
    y_af += 0.02 * np.sin(2 * np.pi * 0.2 * t)
    y_af += 0.01 * np.random.randn(len(t))
    
    return y_af

def run():
    """ฟังก์ชันหลักที่ app.py จะเรียกใช้เพื่อแสดงผลหน้าเว็บ"""
    
    # ตั้งค่าหัวข้อ
    st.subheader("Atrial Fibrillation (AF) Analysis")
    
    # 1. เตรียมข้อมูลเวลา (แสดงผล 4 วินาทีตามรูปต้นฉบับ)
    fs = 250
    duration = 4.0
    t = np.arange(0, duration, 1/fs)
    
    # 2. สร้างสัญญาณจากฟังก์ชันด้านบน
    y_af = generate_signal(t)
    
    # 3. สร้างกราฟด้วย Matplotlib ให้เหมือน image_668a22.png
    plt.style.use('dark_background') # ใช้พื้นหลังดำ
    fig, ax = plt.subplots(figsize=(12, 5))
    
    # วาดเส้นกราฟสีส้มแดง (Tomato)
    ax.plot(t, y_af, color='#FF6347', lw=1.5) 
    
    # ตั้งค่าแกนและขอบเขตตามรูป image_668a22.png
    ax.set_ylim(-0.6, 2.2)
    ax.set_xlim(0, 4)
    ax.set_ylabel("mV")
    ax.set_xlabel("Time (s)")
    
    # ใส่ข้อความ DISEASE ชื่อโรคไว้ในกราฟ
    ax.text(0.02, 0.92, "DISEASE: ATRIAL FIBRILLATION (AF)", 
            transform=ax.transAxes, color='#FF6347', 
            fontweight='bold', fontsize=12)
    
    # เปิด Grid แบบละเอียด
    ax.grid(True, which='major', color='#333333', linestyle='-')
    ax.grid(True, which='minor', color='#222222', linestyle=':', alpha=0.5)
    ax.minorticks_on()
    
    # 4. แสดงผลกราฟบนหน้าจอ Streamlit
    st.pyplot(fig)
    
    # เพิ่มคำอธิบายอาการของโรคเบื้องต้น
    st.info("""
    **ลักษณะของ Atrial Fibrillation (AF):**
    *   **Irregularly Irregular Rhythm:** จังหวะการเต้นของหัวใจไม่สม่ำเสมออย่างมาก (RR interval สุ่ม)
    *   **Absence of P-waves:** ไม่มีคลื่น P-wave ที่ชัดเจน
    *   **Fibrillatory Waves:** มีคลื่นสั่นยิบยับที่เส้นพื้นฐาน (Baseline)
    """)