import streamlit as st
import os
import matplotlib.pyplot as plt
import numpy as np
import importlib.util
import time
import inspect

# --- 1. UI Configuration ---
st.set_page_config(page_title="Professional ECG Monitor", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #0e1117; color: white; }
    div.stRadio > div { background-color: #1e293b; padding: 20px; border-radius: 12px; border: 1px solid #334155; }
    .stButton>button { width: 100%; background-color: #2563eb; color: white !important; border-radius: 10px; font-weight: bold; height: 3em; }
    h1, h2, h3, p, span, label { color: white !important; }
    </style>
    """, unsafe_allow_html=True)

# ระบุตำแหน่งที่ไฟล์ app.py วางอยู่ (เช่นข้างในโฟลเดอร์ App)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# --- 2. Signal Processing Functions ---
def generate_normal_signal(t):
    hr = 75
    rr = 60 / hr
    phase = (t % rr) / rr
    def g(mu, sig, amp): return amp * np.exp(-0.5*((phase - mu)/sig)**2)
    y = (g(0.18, 0.030, 0.12) + g(0.40, 0.012, -0.15) + 
         g(0.42, 0.008, 1.00) + g(0.44, 0.012, -0.25) + g(0.70, 0.060, 0.30))
    return y + 0.01 * np.random.randn(len(t))

def get_disease_signal_from_file(folder_name, file_name, t):
    file_path = os.path.join(BASE_DIR, folder_name, f"{file_name}.py")
    if not os.path.exists(file_path): return np.zeros(len(t))
    try:
        spec = importlib.util.spec_from_file_location("mod", file_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        # ตรวจหาฟังก์ชันที่รองรับ (ลำดับตามความน่าจะเป็น)
        for func_name in ['generate_signal', 'run', 'afl_waveform', 'generate_af', 'left_ventricular_failure_waveform']:
            if hasattr(module, func_name):
                func = getattr(module, func_name)
                return func(t) if len(inspect.signature(func).parameters) >= 1 else func()
    except Exception: pass
    return np.zeros(len(t))

# --- 3. Monitoring Dialog (Scale: -0.5 to 2.1) ---
@st.dialog("Real-time ECG Monitoring Comparison", width="large")
def show_comparison_monitor(folder, disease):
    st.markdown(f"📊 **Folder:** `{folder}` | **File:** `{disease}`")
    plot_placeholder = st.empty()
    fs = 250
    t_full = np.arange(0, 20, 1/fs)
    y_normal = generate_normal_signal(t_full)
    y_disease = get_disease_signal_from_file(folder, disease, t_full)
    
    win_sec = 4.0
    win_size = int(win_sec * fs)
    
    for i in range(0, len(t_full) - win_size, 12):
        t_window = t_full[i:i+win_size] - t_full[i]
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
        fig.patch.set_facecolor('#0e1117') 
        
        # กราฟบน (Normal)
        ax1.plot(t_window, y_normal[i:i+win_size], color='#5dade2', lw=1.5)
        ax1.set_title("NORMAL ECG (75 BPM)", color='#5dade2', loc='left', fontsize=10, fontweight='bold')
        
        # กราฟล่าง (Disease)
        ax2.plot(t_window, y_disease[i:i+win_size], color='#ec7063', lw=1.5)
        ax2.set_title(f"DISEASE: {disease.upper()}", color='#ec7063', loc='left', fontsize=10, fontweight='bold')
        
        for ax in [ax1, ax2]:
            ax.set_facecolor('#000000')
            ax.set_ylim(-0.5, 2.1) 
            ax.set_yticks(np.arange(-0.5, 2.25, 0.25)) 
            ax.set_xlim(0, win_sec)
            ax.grid(which='major', color='#333333', lw=0.8)
            ax.grid(which='minor', color='#151515', ls=':', lw=0.5)
            ax.minorticks_on()
            ax.tick_params(colors='white', labelsize=8)
            ax.set_ylabel("mV", color='white')

        ax2.set_xlabel("Time (s)", color='white')
        fig.tight_layout()
        plot_placeholder.pyplot(fig)
        plt.close(fig) 
        time.sleep(0.01)

# --- 4. Main Interface & Directory Scanning ---
st.title("🫀 ECG Clinical Monitoring System")

# ระบบสแกนหาโฟลเดอร์โรคที่อยู่ "ข้างๆ" app.py
structure = {}
try:
    # อ่านรายการทั้งหมดใน BASE_DIR (โฟลเดอร์ App)
    items = os.listdir(BASE_DIR)
    for item in items:
        item_path = os.path.join(BASE_DIR, item)
        # กรองเอาเฉพาะโฟลเดอร์ที่ไม่ใช่โฟลเดอร์ระบบ
        if os.path.isdir(item_path) and not item.startswith(('.', '__')):
            # หาไฟล์ .py ข้างในโฟลเดอร์นั้น
            files = [f.replace('.py', '') for f in os.listdir(item_path) 
                     if f.endswith('.py') and not f.startswith('__')]
            if files:
                structure[item] = sorted(files)
except Exception as e:
    st.error(f"Error scanning directories: {e}")

if not structure:
    st.warning("⚠️ ไม่พบโฟลเดอร์โรคในตำแหน่งเดียวกับ app.py กรุณาตรวจสอบโครงสร้างโฟลเดอร์")
else:
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        sel_folder = st.radio("📂 เลือกตำแหน่งหัวใจ (Folder):", sorted(list(structure.keys())))
    with col2:
        sel_disease = st.radio("🧬 เลือกอาการโรค (File):", structure[sel_folder])
    with col3:
        if sel_disease:
            st.success(f"ตรวจพบอาการ: **{sel_disease}**")
            if st.button("▶️ Start Monitoring"):
                show_comparison_monitor(sel_folder, sel_disease)