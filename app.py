import streamlit as st
import pandas as pd

st.set_page_config(page_title="Aplikasi MADM SAW & TOPSIS", layout="centered")

st.title("📊 Aplikasi Perbandingan Metode SAW dan TOPSIS")
st.markdown("Menampilkan hasil pemilihan smartphone menggunakan metode **SAW** dan **TOPSIS**.")

# ======================
# DATA SPESIFIKASI SMARTPHONE (EDITABLE, ALTERNATIF STATIS)
# ======================
st.subheader("📱 Data Spesifikasi Smartphone")

default_data = {
    "Alternatif": ["A1", "A2", "A3", "A4", "A5"],
    "RAM (GB)": [12, 12, 8, 8, 8],
    "Memori Internal (GB)": [256, 256, 128, 128, 256],
    "Kamera (MP)": [50, 200, 64, 108, 64],
    "Kapasitas Baterai (mAh)": [5000, 5100, 5000, 5000, 5000],
    "Refresh Rate (Hz)": [120, 120, 120, 120, 120]
}

# Simpan data awal ke session_state
if "df_smartphone" not in st.session_state:
    st.session_state.df_smartphone = pd.DataFrame(default_data)

# Tabel editable (Alternatif dikunci)
df_edit = st.data_editor(
    st.session_state.df_smartphone,
    use_container_width=True,
    num_rows="fixed",
    hide_index=True,  # tidak bisa tambah/hapus baris
    column_config={
        "Alternatif": st.column_config.TextColumn(
            "Alternatif",
            disabled=True
        )
    }
)

# Update data
st.session_state.df_smartphone = df_edit

# ======================
# TABEL BOBOT KRITERIA (READ ONLY)
# ======================
st.subheader("⚖️ Bobot Kriteria")

data_bobot = {
    "Kriteria": [
        "RAM",
        "Memori Internal",
        "Kamera",
        "Kapasitas Baterai",
        "Refresh Rate"
    ],
    "Bobot": [0.30, 0.20, 0.15, 0.20, 0.15]
}

df_bobot = pd.DataFrame(data_bobot)

st.data_editor(
    df_bobot,
    use_container_width=True,
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Kriteria": st.column_config.TextColumn(
            "Kriteria",
            disabled=True
        ),
        "Bobot": st.column_config.NumberColumn(
            "Bobot",
            format="%.2f",
            disabled=True
        )
    }
)

# ======================
# TABEL NORMALISASI SAW
# ======================
st.subheader("📐 Normalisasi Matriks Keputusan (Metode SAW)")

# Ambil data spesifikasi dari session_state
df = st.session_state.df_smartphone.copy()

# Kolom kriteria (sesuai laporan & Excel)
criteria_cols = [
    "RAM (GB)",
    "Memori Internal (GB)",
    "Kamera (MP)",
    "Kapasitas Baterai (mAh)",
    "Refresh Rate (Hz)"
]

# Proses normalisasi SAW (benefit)
df_norm = df.copy()
for col in criteria_cols:
    df_norm[col] = df[col] / df[col].max()

# Pembulatan agar rapi (seperti Excel)
df_norm[criteria_cols] = df_norm[criteria_cols].round(3)

# Tampilkan tabel (READ ONLY)
st.data_editor(
    df_norm,
    use_container_width=True,
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Alternatif": st.column_config.TextColumn(
            "Alternatif",
            disabled=True
        ),
        **{
            col: st.column_config.NumberColumn(
                col,
                format="%.3f",
                disabled=True
            )
            for col in criteria_cols
        }
    }
)

# ======================
# TABEL NILAI PREFERENSI & PERINGKAT SAW
# ======================
st.subheader("🏆 Nilai Preferensi dan Peringkat (Metode SAW)")

# Ambil tabel normalisasi SAW
df_norm = df_norm.copy()

# Bobot kriteria (sesuai tabel bobot & laporan)
bobot = {
    "RAM (GB)": 0.30,
    "Memori Internal (GB)": 0.20,
    "Kamera (MP)": 0.15,
    "Kapasitas Baterai (mAh)": 0.20,
    "Refresh Rate (Hz)": 0.15
}

# Hitung nilai preferensi SAW
df_saw = df_norm[["Alternatif"]].copy()
df_saw["Nilai Preferensi SAW"] = 0

for col, w in bobot.items():
    df_saw["Nilai Preferensi SAW"] += df_norm[col] * w

# Pembulatan agar rapi (sesuai Excel)
df_saw["Nilai Preferensi SAW"] = df_saw["Nilai Preferensi SAW"].round(3)

# Hitung peringkat (nilai terbesar = peringkat 1)
df_saw["Peringkat"] = (
    df_saw["Nilai Preferensi SAW"]
    .rank(ascending=False, method="min")
    .astype(int)
)

# Tampilkan tabel (READ ONLY)
st.data_editor(
    df_saw,
    use_container_width=True,
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Alternatif": st.column_config.TextColumn(
            "Alternatif",
            disabled=True
        ),
        "Nilai Preferensi SAW": st.column_config.NumberColumn(
            "Nilai Preferensi SAW",
            format="%.3f",
            disabled=True
        ),
        "Peringkat": st.column_config.NumberColumn(
            "Peringkat",
            disabled=True
        )
    }
)

# ======================
# NORMALISASI TOPSIS (DISAMAKAN DENGAN EXCEL)
# ======================
st.subheader("📐 Normalisasi Matriks Keputusan (Metode TOPSIS)")

df = st.session_state.df_smartphone.copy()

criteria_cols = [
    "RAM (GB)",
    "Memori Internal (GB)",
    "Kamera (MP)",
    "Kapasitas Baterai (mAh)",
    "Refresh Rate (Hz)"
]

df_topsis_norm = df.copy()

for col in criteria_cols:
    # 1️⃣ Hitung akar jumlah kuadrat
    denominator = (df[col] ** 2).sum() ** 0.5
    
    # 2️⃣ BULATKAN DENOMINATOR (INI KUNCI)
    denominator = round(denominator, 3)
    
    # 3️⃣ Bagi & BULATKAN hasil
    df_topsis_norm[col] = (df[col] / denominator).round(3)

st.data_editor(
    df_topsis_norm,
    use_container_width=True,
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Alternatif": st.column_config.TextColumn("Alternatif", disabled=True),
        **{
            col: st.column_config.NumberColumn(
                col,
                format="%.3f",
                disabled=True
            )
            for col in criteria_cols
        }
    }
)

# ======================
# NORMALISASI TERBOBOT TOPSIS
# ======================
st.subheader("⚖️ Normalisasi Terbobot (Metode TOPSIS)")

# Ambil hasil normalisasi TOPSIS (full precision)
df_topsis_weighted = df_topsis_norm.copy()

# Bobot kriteria (sesuai laporan & Excel)
bobot = {
    "RAM (GB)": 0.30,
    "Memori Internal (GB)": 0.20,
    "Kamera (MP)": 0.15,
    "Kapasitas Baterai (mAh)": 0.20,
    "Refresh Rate (Hz)": 0.15
}

# Kalikan dengan bobot (TANPA ROUND di operasi)
for col, w in bobot.items():
    df_topsis_weighted[col] = df_topsis_norm[col] * w

# Tampilkan tabel (READ ONLY, round di tampilan)
st.data_editor(
    df_topsis_weighted,
    use_container_width=True,
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Alternatif": st.column_config.TextColumn(
            "Alternatif",
            disabled=True
        ),
        **{
            col: st.column_config.NumberColumn(
                col,
                format="%.3f",  # pembulatan hanya tampilan
                disabled=True
            )
            for col in bobot.keys()
        }
    }
)

# ======================
# TABEL SOLUSI IDEAL A+ DAN A- (TOPSIS)
# ======================
st.subheader("⭐ Solusi Ideal Positif (A⁺) dan Negatif (A⁻)")

# Ambil data normalisasi terbobot
df_w = df_topsis_weighted.copy()

criteria_cols = [
    "RAM (GB)",
    "Memori Internal (GB)",
    "Kamera (MP)",
    "Kapasitas Baterai (mAh)",
    "Refresh Rate (Hz)"
]

# Hitung A+ dan A-
data_ideal = {
    "Kriteria": criteria_cols,
    "A+": [df_w[col].max() for col in criteria_cols],
    "A-": [df_w[col].min() for col in criteria_cols],
}

df_ideal = pd.DataFrame(data_ideal)

# Tampilkan tabel (READ ONLY)
st.data_editor(
    df_ideal,
    use_container_width=True,
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Kriteria": st.column_config.TextColumn(
            "Kriteria",
            disabled=True
        ),
        "A+": st.column_config.NumberColumn(
            "A⁺",
            format="%.3f",
            disabled=True
        ),
        "A-": st.column_config.NumberColumn(
            "A⁻",
            format="%.3f",
            disabled=True
        ),
    }
)

# ======================
# TABEL JARAK SOLUSI IDEAL (D+ dan D-)
# ======================
st.subheader("📏 Jarak ke Solusi Ideal (D⁺ dan D⁻)")

# Ambil data
df_w = df_topsis_weighted.copy()
df_ideal = df_ideal.copy()

criteria_cols = [
    "RAM (GB)",
    "Memori Internal (GB)",
    "Kamera (MP)",
    "Kapasitas Baterai (mAh)",
    "Refresh Rate (Hz)"
]

# Ambil A+ dan A- sebagai dict
A_plus = dict(zip(df_ideal["Kriteria"], df_ideal["A+"]))
A_minus = dict(zip(df_ideal["Kriteria"], df_ideal["A-"]))

# Hitung D+ dan D-
df_distance = df_w[["Alternatif"]].copy()

df_distance["D+"] = (
    ((df_w[criteria_cols] - pd.Series(A_plus)) ** 2)
    .sum(axis=1)
    ** 0.5
)

df_distance["D-"] = (
    ((df_w[criteria_cols] - pd.Series(A_minus)) ** 2)
    .sum(axis=1)
    ** 0.5
)

# Tampilkan tabel (READ ONLY, round di tampilan)
st.data_editor(
    df_distance,
    use_container_width=True,
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Alternatif": st.column_config.TextColumn(
            "Alternatif",
            disabled=True
        ),
        "D+": st.column_config.NumberColumn(
            "D⁺",
            format="%.3f",
            disabled=True
        ),
        "D-": st.column_config.NumberColumn(
            "D⁻",
            format="%.3f",
            disabled=True
        ),
    }
)
# ======================
# NILAI PREFERENSI & PERINGKAT TOPSIS
# ======================
st.subheader("🏁 Nilai Preferensi dan Peringkat (Metode TOPSIS)")

# Ambil tabel jarak (D+ dan D-)
df_pref = df_distance.copy()

# Hitung nilai preferensi (TANPA ROUND di operasi)
df_pref["Nilai Preferensi"] = df_pref["D-"] / (df_pref["D+"] + df_pref["D-"])

# Hitung peringkat (nilai terbesar = peringkat 1)
df_pref["Peringkat"] = (
    df_pref["Nilai Preferensi"]
    .rank(ascending=False, method="min")
    .astype(int)
)

# Tampilkan tabel (READ ONLY, round di tampilan)
st.data_editor(
    df_pref,
    use_container_width=True,
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Alternatif": st.column_config.TextColumn(
            "Alternatif",
            disabled=True
        ),
        "Nilai Preferensi": st.column_config.NumberColumn(
            "Nilai Preferensi",
            format="%.3f",   # pembulatan tampilan saja
            disabled=True
        ),
        "Peringkat": st.column_config.NumberColumn(
            "Peringkat",
            disabled=True
        ),
    }
)


















