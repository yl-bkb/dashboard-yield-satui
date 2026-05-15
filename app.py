import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os

# --- 1. KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Dashboard Yield 2026", layout="wide")

# --- 2. FUNGSI LOAD DATA ---
def load_summary_data():
    file_path = "Summary.csv"
    if not os.path.exists(file_path):
        return None
    try:
        # Membaca file dengan deteksi otomatis (kolom N ada di index 13)
        df = pd.read_csv(file_path, sep=None, engine='python', header=None, names=range(25))
        kebun_target = ["BKB Inti", "SC Inti", "Setarap", "SC Plasma", "BKB Plasma", "BKB Plasma 1", "FFD Inti", "FFD Plasma"]
        
        clean_list = []
        for i in range(len(df)):
            raw_name = str(df.iloc[i, 1]).strip()
            if any(target.lower() == raw_name.lower() for target in kebun_target):
                def clean_num(val):
                    if pd.isna(val) or val == 0: return 0.0
                    s = str(val).replace(',', '.').replace(' ', '')
                    return pd.to_numeric(s, errors='coerce')
                
                aktual = clean_num(df.iloc[i, 5])
                budget = clean_num(df.iloc[i, 8])
                gap_ton = clean_num(df.iloc[i, 13]) # Kolom N
                
                if aktual > 0 or budget > 0:
                    clean_list.append({
                        "Kebun": raw_name, 
                        "Aktual": aktual, 
                        "Budget": budget,
                        "Gap": gap_ton
                    })
        return pd.DataFrame(clean_list)
    except:
        return None

# --- 3. TAMPILAN UTAMA ---
st.title("📊 Dashboard Yield Performance 2026")
st.markdown("---")

df = load_summary_data()

if df is not None and not df.empty:
    # Perhitungan Logika Baru
    df["Persen"] = (df["Aktual"] / df["Budget"] * 100).fillna(0)
    df["Gap %"] = df["Persen"] - 100
    df.insert(0, 'No', range(1, 1 + len(df)))

    # Layout Bersebelahan
    col_grafik, col_tabel = st.columns([2, 1])

    with col_grafik:
        st.subheader("Visualisasi Yield & Gap Analysis")
        fig = go.Figure()
        
        # 1. Bar Aktual (Biru #28348A)
        fig.add_trace(go.Bar(
            x=df["Kebun"], y=df["Aktual"], name="Aktual",
            marker_color="#28348A",
            text=df["Persen"].map('{:.1f}%'.format),
            textposition='inside',
            textfont=dict(color='white', size=12)
        ))
        
        # 2. Marker Budget (Hijau #00B050)
        fig.add_trace(go.Scatter(
            x=df["Kebun"], y=df["Budget"], name="Budget",
            mode='markers',
            marker=dict(symbol='line-ew', size=55, line=dict(width=5, color='#00B050'))
        ))

        # 3. Panah Gap Merah (Aktual -> Budget)
        for i in range(len(df)):
            if df["Aktual"].iloc[i] < df["Budget"].iloc[i]:
                fig.add_annotation(
                    x=df["Kebun"].iloc[i], y=df["Budget"].iloc[i],
                    ax=df["Kebun"].iloc[i], ay=df["Aktual"].iloc[i],
                    xref="x", yref="y", axref="x", ayref="y",
                    text="", showarrow=True, arrowhead=2,
                    arrowsize=1.5, arrowwidth=2.5, arrowcolor="#e74c3c"
                )

        fig.update_layout(
            height=600, 
            margin=dict(l=20, r=20, t=50, b=20),
            legend=dict(orientation="h", y=1.1),
            hovermode="x unified"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_tabel:
        st.subheader("Capaian Per Kebun")
        
        # Fungsi untuk highlight sel berdasarkan nilai Gap %
        def style_gap_column(val):
            # Logika warna sesuai permintaan Bapak
            if val >= -10:
                bg_color = '#00B050' # Hijau
                text_color = 'white'
            elif -20 <= val < -10:
                bg_color = '#FFFF00' # Kuning
                text_color = 'black'
            elif -30 <= val < -20:
                bg_color = '#FFC000' # Orange
                text_color = 'black'
            else: # < -30
                bg_color = '#FF0000' # Merah
                text_color = 'white'
                
            return f'background-color: {bg_color}; color: {text_color}; font-weight: bold'

        st.dataframe(
            df[['No', 'Kebun', 'Aktual', 'Budget', 'Gap', 'Gap %']].style.format({
                "Aktual": "{:.2f}", 
                "Budget": "{:.2f}", 
                "Gap": "{:.2f}", 
                "Gap %": "{:+.1f}%" 
            }).map(style_gap_column, subset=['Gap %']), # Hanya kolom Gap % yang diwarnai
            height=600, 
            use_container_width=True,
            hide_index=True
        )
else:
    st.error("Data tidak ditemukan atau Summary.csv tidak sesuai format.")