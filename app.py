import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="Hasil Hipotesis Webkuliah", page_icon="📊", layout="centered")

# ================= DATA (revisi angka di sini) =================
NAMA = {"X1": "Kualitas Sistem", "X2": "Kualitas Informasi", "X3": "Kualitas Layanan",
        "Z": "Kepuasan Pengguna", "Y": "Produktivitas Akademik"}
N = 150
VAF = {"H8": 54.08, "H9": 42.56, "H10": 59.13}  # persen, sesuai skripsi

# kode: (jalur, beta, t, p, batas bawah CI, batas atas CI)
HASIL = {
    "H1":  (["X1", "Z"], 0.2714, 3.005, 0.0027, 0.0904, 0.4424),
    "H2":  (["X2", "Z"], 0.2353, 2.802, 0.0051, 0.0678, 0.3979),
    "H3":  (["X3", "Z"], 0.4243, 5.421, 0.0000, 0.2700, 0.5822),
    "H4":  (["Z", "Y"],  0.4845, 5.027, 0.0000, 0.2693, 0.6530),
    "H5":  (["X1", "Y"], 0.1117, 1.267, 0.2051, -0.0409, 0.3047),
    "H6":  (["X2", "Y"], 0.1539, 1.690, 0.0911, -0.0097, 0.3451),
    "H7":  (["X3", "Y"], 0.1421, 1.244, 0.2137, -0.0848, 0.3618),
    "H8":  (["X1", "Z", "Y"], 0.1315, 2.809, 0.0050, 0.0399, 0.2229),
    "H9":  (["X2", "Z", "Y"], 0.1140, 2.313, 0.0208, 0.0273, 0.2159),
    "H10": (["X3", "Z", "Y"], 0.2056, 3.701, 0.0002, 0.1022, 0.3186),
}

# ================= PENJELASAN (revisi kalimat di sini) =================
ARTI = {
    "H1": "Mahasiswa yang menilai sistem Webkuliah lebih baik (misalnya mudah dipakai) cenderung lebih puas.",
    "H2": "Mahasiswa yang menilai informasi di Webkuliah lebih baik (lengkap, akurat, relevan) cenderung lebih puas.",
    "H3": "Mahasiswa yang menilai layanan bantuan lebih baik cenderung lebih puas. Ini yang paling kuat di antara tiga kualitas.",
    "H4": "Mahasiswa yang lebih puas cenderung merasa lebih produktif dalam kegiatan akademik.",
    "H5": "Belum cukup bukti bahwa kualitas sistem berhubungan langsung dengan produktivitas.",
    "H6": "Belum cukup bukti bahwa kualitas informasi berhubungan langsung dengan produktivitas.",
    "H7": "Belum cukup bukti bahwa kualitas layanan berhubungan langsung dengan produktivitas.",
    "H8": "Kualitas sistem berkaitan dengan produktivitas lewat kepuasan: sistem baik, mahasiswa puas, lalu merasa lebih produktif.",
    "H9": "Kualitas informasi berkaitan dengan produktivitas lewat kepuasan: informasi baik, mahasiswa puas, lalu merasa lebih produktif.",
    "H10": "Kualitas layanan berkaitan dengan produktivitas lewat kepuasan. Ini jalur tidak langsung yang paling besar.",
}

HIJAU, ABU, BIRU = "#1a9e5c", "#9aa0a6", "#3b73d1"

def angka(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")

def teks_p(p):
    return "< 0,001" if p < 0.001 else "= " + angka(p, 4)

def didukung(k):
    _, b, _, p, lo, _ = HASIL[k]
    return b > 0 and p < 0.05 and lo > 0

def jalur(k):
    return " → ".join(NAMA[v] for v in HASIL[k][0])

def diagram(aktif=None):
    """Diagram model. aktif = kode hipotesis yang disorot, None = semua."""
    garis = ["digraph G {", 'rankdir=LR; bgcolor="white"; nodesep=0.5; ranksep=1.1;',
             'node [shape=box, style="rounded,filled", fillcolor="#eef2fb", color="#3b73d1", fontname="Arial"];',
             'edge [fontname="Arial", fontsize=11];']
    for v, n in NAMA.items():
        garis.append(f'{v} [label="{n}\\n({v})"];')
    sorot = set()
    if aktif:
        p = HASIL[aktif][0]
        sorot = set(zip(p, p[1:]))
    for k in list(HASIL)[:7]:
        a, c = HASIL[k][0]
        ok = didukung(k)
        warna = HIJAU if ok else ABU
        tebal, label = 2, k
        if aktif:
            if (a, c) in sorot:
                tebal = 4
                warna = HIJAU if didukung(aktif) else ABU
            else:
                warna, label = "#e0e0e0", ""
        garis.append(f'{a} -> {c} [label="{label}", color="{warna}", penwidth={tebal}, '
                     f'style="{"solid" if ok else "dashed"}"];')
    garis.append("}")
    return "\n".join(garis)

def grafik_rentang(kode):
    """Titik = koefisien, garis = rentang keyakinan 95%."""
    fig = go.Figure()
    for k in kode:
        _, b, _, _, lo, hi = HASIL[k]
        fig.add_trace(go.Scatter(
            x=[b], y=[k], mode="markers+text", text=[angka(b, 4)], textposition="top center",
            marker=dict(size=13, color=HIJAU if didukung(k) else ABU),
            error_x=dict(type="data", symmetric=False, array=[hi - b], arrayminus=[b - lo],
                         thickness=3, width=8),
            hovertemplate=f"{jalur(k)}<br>β={angka(b, 4)}<br>rentang {angka(lo)} sampai {angka(hi)}<extra></extra>"))
    fig.add_vline(x=0, line_dash="dash", line_color="#d93025", annotation_text="nol")
    fig.update_layout(showlegend=False, height=140 + 48 * len(kode), margin=dict(l=10, r=10, t=30, b=10),
                      xaxis=dict(title="Kekuatan hubungan (β)", range=[-0.15, 0.75]),
                      yaxis=dict(type="category", categoryorder="array", categoryarray=list(kode)[::-1]),
                      separators=",.")
    return fig

def grafik_mediasi(kode):
    """Membandingkan pengaruh langsung dan lewat kepuasan."""
    x = HASIL[kode][0][0]
    langsung = next(k for k in ("H5", "H6", "H7") if HASIL[k][0][0] == x)
    de, ie = HASIL[langsung][1], HASIL[kode][1]
    total = de + ie
    fig = go.Figure()
    vaf = VAF[kode]
    for nama, v, persen, warna in [("Langsung (tidak signifikan)", de, 100 - vaf, ABU),
                                   ("Lewat kepuasan (signifikan)", ie, vaf, BIRU)]:
        fig.add_trace(go.Bar(y=[NAMA[x]], x=[v], name=nama, orientation="h", marker_color=warna,
                             text=[f"{angka(v, 4)} ({angka(persen, 2)}%)"], textposition="inside"))
    fig.update_layout(barmode="stack", height=230, margin=dict(l=10, r=10, t=10, b=10),
                      legend=dict(orientation="h", y=-0.4), xaxis_title=f"Pengaruh total = {angka(total)}")
    return fig

# ================= TAMPILAN =================
st.title("📊 Hasil Uji Hipotesis Webkuliah UNAS")
st.caption(f"PLS-SEM, {N} responden, bootstrapping 5.000 subsampel")

with st.expander("Cara membaca grafik (baca ini dulu)"):
    st.markdown("""
- **β (koefisien)**: arah dan kekuatan hubungan. Makin jauh di kanan nol, makin kuat hubungan positifnya.
- **Titik dan garis**: titik adalah hasil perkiraan, garis adalah rentang keyakinan 95%.
- **Garis merah (nol)**: kalau rentang tidak menyentuh nol, hipotesis **didukung**. Kalau melewati nol, buktinya belum cukup.
- **p-value**: di bawah 0,05 berarti signifikan.
- **Warna**: hijau = didukung, abu-abu = tidak didukung.
""")

pilihan = st.sidebar.radio("Pilih tampilan", ["Ringkasan"] + list(HASIL))

if pilihan == "Ringkasan":
    jumlah = sum(didukung(k) for k in HASIL)
    a, b = st.columns(2)
    a.metric("Didukung", f"{jumlah} dari {len(HASIL)}")
    b.metric("Tidak didukung", len(HASIL) - jumlah)
    st.subheader("Peta hubungan (H1–H7)")
    st.graphviz_chart(diagram(), width="stretch")
    st.subheader("Semua hipotesis dalam satu grafik")
    st.plotly_chart(grafik_rentang(list(HASIL)), width="stretch")
    st.info("Intinya: ketiga kualitas berkaitan dengan produktivitas akademik terutama lewat kepuasan pengguna. "
            "Hubungan langsungnya belum terbukti.")
else:
    k = pilihan
    _, beta, t, p, lo, hi = HASIL[k]
    st.header(f"{k}: {jalur(k)}")
    if didukung(k):
        st.success("✅ Hipotesis DIDUKUNG")
    else:
        st.warning("❌ Hipotesis TIDAK DIDUKUNG")
    st.write(ARTI[k])

    st.subheader("Posisi dalam model")
    st.graphviz_chart(diagram(k), width="stretch")

    st.subheader("Hasil uji")
    a, b, c = st.columns(3)
    a.metric("Koefisien (β)", angka(beta, 4))
    b.metric("t-statistic", angka(t))
    c.metric("p-value", teks_p(p).replace("= ", ""))
    st.plotly_chart(grafik_rentang([k]), width="stretch")
    posisi = "seluruhnya di atas nol" if lo > 0 else "melewati nol"
    st.write(f"Rentang 95% dari {angka(lo)} sampai {angka(hi)}, {posisi}. "
             f"p-value {teks_p(p)}, {'di bawah' if p < 0.05 else 'di atas'} batas 0,05.")

    if len(HASIL[k][0]) == 3:
        st.subheader("Langsung vs lewat kepuasan")
        st.plotly_chart(grafik_mediasi(k), width="stretch")
        st.write("Jalur lewat kepuasan signifikan, sedangkan jalur langsung tidak. "
                 "Pola ini disebut *indirect-only mediation*.")

st.divider()
st.caption("Catatan: data diambil satu waktu (cross-sectional), jadi 'pengaruh' dibaca sebagai keterkaitan statistik, "
           "bukan bukti sebab-akibat. Produktivitas adalah persepsi mahasiswa.")
