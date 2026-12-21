import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="Hasil Hipotesis Webkuliah", page_icon="📊", layout="wide")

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
             'node [shape=box, style="rounded,filled", fillcolor="#eef2fb", color="#3b73d1", fontname="Arial", fontsize=15, margin="0.25,0.15"];',
             'edge [fontname="Arial", fontsize=14];']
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


# ================= PENJELASAN TAMBAHAN =================
ISTILAH = {
    "X1": "Seberapa baik Webkuliah bekerja, misalnya mudah dipakai dan lancar.",
    "X2": "Seberapa lengkap, akurat, tepat waktu, dan relevan informasinya.",
    "X3": "Seberapa baik dukungan pengelola saat mahasiswa mengalami kendala.",
    "Z": "Seberapa puas mahasiswa memakai Webkuliah.",
    "Y": "Seberapa terbantu kegiatan kuliah menurut penilaian mahasiswa sendiri.",
}
F2 = {"H1": 0.1124, "H2": 0.0951, "H3": 0.2875, "H4": 0.2353, "H5": 0.0171, "H6": 0.0372, "H7": 0.0251}
SARAN = {  # ide praktis, bukan hasil uji
    "X1": "Jaga Webkuliah tetap lancar dan mudah dipakai, terutama saat tenggat tugas.",
    "X2": "Pastikan materi, jadwal, dan nilai lengkap serta selalu diperbarui.",
    "X3": "Sediakan bantuan yang cepat dan jelas untuk kendala akses atau unggah tugas.",
    "Z": "Pantau kepuasan mahasiswa secara berkala, misalnya lewat survei singkat.",
}
SINGKAT = {"X1": "Sistem", "X2": "Informasi", "X3": "Layanan", "Z": "Kepuasan", "Y": "Produktivitas"}

def menu(k):
    if k not in HASIL:
        return k
    return f"{'✅' if didukung(k) else '❌'} {k}: " + " → ".join(SINGKAT[v] for v in HASIL[k][0])

def ukuran(f):
    if f < 0.02: return "Sangat kecil"
    if f < 0.15: return "Kecil"
    if f < 0.35: return "Sedang"
    return "Besar"

def tabel():
    return [{"Kode": k, "Hubungan": jalur(k), "β": angka(v[1], 4), "t": angka(v[2]),
             "p-value": teks_p(v[3]).replace("= ", ""), "Rentang 95%": f"{angka(v[4], 4)} s.d. {angka(v[5], 4)}",
             "Keputusan": "Didukung" if didukung(k) else "Tidak didukung"} for k, v in HASIL.items()]

# ================= TAMPILAN =================
st.markdown("""<style>
.block-container{max-width:1180px;padding-top:3.5rem}
.hero{background:linear-gradient(120deg,#0f3d5e,#217a9b 60%,#1a9e5c);border-radius:18px;padding:30px 34px;margin-bottom:8px}
.hero h1{color:#fff;font-size:2rem;margin:0;padding:0}
.hero p{color:#e6f4f8;margin:10px 0 0}
.hero small{color:#bfe3ec;letter-spacing:.12em;font-weight:700}
[data-testid="stMetric"]{border-top:3px solid #217a9b;padding-top:8px}
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:16px}
</style>""", unsafe_allow_html=True)

st.sidebar.markdown("### 🎓 Webkuliah Insight")
pilihan = st.sidebar.radio("Pilih halaman", ["Dashboard"] + list(HASIL) + ["Kamus istilah"], format_func=menu)
st.sidebar.caption("✅ didukung · ❌ tidak didukung")

st.markdown(f"""<div class="hero"><small>RISET MAHASISWA · UNIVERSITAS NASIONAL</small>
<h1>Mahasiswa puas, kuliah terasa lebih produktif</h1>
<p>Cerita di balik data {N} responden pengguna Webkuliah: apa yang sudah terbukti, apa yang belum,
dan apa yang layak dibenahi lebih dulu.</p></div>""", unsafe_allow_html=True)

if pilihan == "Dashboard":
    tiga = ["Sistem", "Informasi", "Layanan"]
    kiri, kanan = st.columns(2)
    with kiri.container(border=True, height="stretch"):
        st.subheader("💪 Hubungan mana yang paling kuat?")
        kode = [f"H{i}" for i in range(1, 8)]
        fig = go.Figure(go.Bar(
            x=[HASIL[k][1] for k in kode], y=[menu(k)[2:] for k in kode], orientation="h",
            marker_color=[HIJAU if didukung(k) else ABU for k in kode],
            text=[angka(HASIL[k][1], 2) for k in kode], textposition="outside"))
        fig.update_layout(height=330, margin=dict(l=10, r=10, t=10, b=10),
                          xaxis=dict(visible=False, range=[0, 0.58]), yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig, width="stretch")
        st.write("**Cara bacanya:** makin panjang batang, makin kuat hubungannya. Hijau sudah terbukti, abu-abu "
                 "belum. Angka terbesar: mahasiswa yang puas cenderung merasa lebih produktif (H4). Selisih antarbatang belum diuji.")
    with kanan.container(border=True, height="stretch"):
        st.subheader("🎯 Seberapa banyak yang terjelaskan?")
        fig = go.Figure(go.Pie(labels=["Terjelaskan oleh model", "Faktor lain"], values=[59.01, 40.99], hole=0.68,
                               marker_colors=["#217a9b", "#e3e7ec"], sort=False, textinfo="none"))
        fig.add_annotation(text="<b>59%</b>", showarrow=False, font_size=38)
        fig.update_layout(height=330, margin=dict(l=10, r=10, t=10, b=10), separators=",.",
                          legend=dict(orientation="h", y=-0.05))
        st.plotly_chart(fig, width="stretch")
        st.write("**Cara bacanya:** sekitar 59% naik-turunnya penilaian produktivitas antar mahasiswa bisa "
                 "dijelaskan oleh tiga kualitas dan kepuasan. Sisanya karena hal lain. Ini **bukan** berarti "
                 "59% mahasiswa jadi produktif.")

    with st.container(border=True):
        st.subheader("🔗 Kepuasan adalah jembatannya")
        fig = go.Figure()
        for nama, kode, warna in [("Ke kepuasan", ["H1", "H2", "H3"], "#0f5e66"),
                                  ("Langsung ke produktivitas", ["H5", "H6", "H7"], "#b00020"),
                                  ("Lewat kepuasan ke produktivitas", ["H8", "H9", "H10"], "#3b73d1")]:
            data = [HASIL[k] for k in kode]
            fig.add_trace(go.Scatter(
                x=tiga, y=[d[1] for d in data], name=nama, mode="markers", marker=dict(size=13, color=warna),
                error_y=dict(type="data", symmetric=False, array=[d[5] - d[1] for d in data],
                             arrayminus=[d[1] - d[4] for d in data], thickness=3, width=8)))
        fig.add_hline(y=0, line_dash="dash", line_color="#d93025", annotation_text="nol")
        fig.update_layout(height=380, margin=dict(l=10, r=10, t=10, b=10), separators=",.", scattermode="group",
                          legend=dict(orientation="h", y=-0.15), yaxis=dict(title="Kekuatan hubungan"))
        st.plotly_chart(fig, width="stretch")
        st.write("**Cara bacanya:** titik adalah perkiraan, garis tegak adalah kisaran yang masuk akal. "
                 "Kalau garisnya menyentuh garis nol, hubungannya belum terbukti. Itu terjadi pada ketiga "
                 "jalur **langsung** (merah). Jalur ke kepuasan dan lewat kepuasan semuanya di atas nol.")

    kiri, kanan = st.columns(2)
    with kiri.container(border=True, height="stretch"):
        st.subheader("✅ Rapor 10 hipotesis")
        a, b = st.columns(2)
        a.metric("Terbukti", "7")
        b.metric("Belum terbukti", "3")
        st.write("Yang belum terbukti adalah H5, H6, dan H7, yaitu hubungan **langsung** ke produktivitas. "
                 "Artinya buktinya belum cukup, bukan berarti pasti tidak ada hubungan.")
    with kanan.container(border=True, height="stretch"):
        st.subheader("🔍 Di balik angka")
        a, b, c = st.columns(3)
        a.metric("Responden", N)
        b.metric("R² kepuasan", "58,92%")
        c.metric("R² produktivitas", "59,01%")
        st.write("R² adalah porsi perbedaan antar mahasiswa yang bisa dijelaskan model. Sisanya dipengaruhi "
                 "hal lain di luar penelitian.")

    st.subheader("🚀 Langkah berikutnya")
    for kolom, judul, v in zip(st.columns(3), ["1 · Cepat tanggap", "2 · Andal", "3 · Selalu terbarui"], ["X3", "X1", "X2"]):
        with kolom.container(border=True, height="stretch"):
            st.markdown(f"**{judul}**")
            st.write(SARAN[v])
    st.info("**Intinya:** Kualitas Webkuliah berkaitan dengan produktivitas terutama lewat rasa puas mahasiswa. Mulai dari layanan "
            "bantuan, karena angka kaitannya dengan kepuasan paling besar.")
    with st.expander("Lihat peta hubungan dan tabel lengkap"):
        st.graphviz_chart(diagram(), width="stretch")
        st.dataframe(tabel(), hide_index=True, width="stretch")

elif pilihan == "Kamus istilah":
    st.subheader("Lima hal yang diukur")
    for v, teks in ISTILAH.items():
        st.markdown(f"**{NAMA[v]} ({v})**: {teks}")
    st.subheader("Istilah statistik")
    st.markdown("""
- **Hipotesis**: dugaan awal yang diuji dengan data.
- **β (koefisien)**: kekuatan hubungan. Positif berarti keduanya cenderung naik bersama.
- **p-value**: peluang mendapat hubungan sekuat ini atau lebih jika sebenarnya tidak ada hubungan. Di bawah 0,05 disebut signifikan.
- **t-statistic**: seberapa besar hasil dibanding ketidakpastiannya. Di atas 1,96 disebut signifikan.
- **Rentang 95%**: kisaran nilai yang masuk akal. Jika memuat nol, hubungan belum terbukti.
- **f²**: seberapa besar sumbangan satu faktor terhadap model.
- **Mediasi**: hubungan yang berjalan lewat perantara, di sini kepuasan.
""")

else:
    k = pilihan
    path, beta, t, p, lo, hi = HASIL[k]
    asal, tujuan = NAMA[path[0]], NAMA[path[-1]]
    mediasi = len(path) == 3
    st.header(f"{k}: {jalur(k)}")
    tanya = f"Apakah {asal.lower()} berkaitan dengan {tujuan.lower()}"
    st.markdown(f"**Pertanyaannya:** {tanya}{' lewat kepuasan pengguna' if mediasi else ''}?")
    if didukung(k):
        st.success(f"**Ya, terbukti (hipotesis didukung).** {ARTI[k]}")
    else:
        st.warning(f"**Belum terbukti (hipotesis tidak didukung).** {ARTI[k]}")

    a, b, c, d = st.columns(4)
    a.metric("Kekuatan (β)", angka(beta, 4), border=True)
    b.metric("p-value", teks_p(p).replace("= ", ""), border=True)
    c.metric("t-statistic", angka(t), border=True)
    if mediasi:
        d.metric("Porsi lewat kepuasan", angka(VAF[k], 2) + "%", border=True)
    else:
        d.metric("Sumbangan (f²)", ukuran(F2[k]), angka(F2[k], 4), delta_color="off", delta_arrow="off", border=True)

    satu, dua, tiga = st.tabs(["💡 Penjelasan mudah", "📈 Grafik", "🎤 Siap sidang"])
    with satu:
        st.markdown("**Arti variabelnya**")
        for v in path:
            st.markdown(f"- **{NAMA[v]}**: {ISTILAH[v]}")
        st.markdown("**Arti angkanya**")
        if mediasi:
            st.write(f"Kepuasan berperan sebagai jembatan. Jika {asal.lower()} naik 1 satuan standar, produktivitas "
                     f"diperkirakan ikut naik {angka(beta, 4)} satuan standar melalui jembatan ini.")
        else:
            st.write(f"Jika {asal.lower()} naik 1 satuan standar, {tujuan.lower()} diperkirakan ikut naik "
                     f"{angka(beta, 4)} satuan standar, dengan faktor lain dalam model dianggap tetap.")
        if not didukung(k):
            st.write("Angkanya positif, tetapi ketidakpastiannya besar sehingga nilai nol masih mungkin. "
                     "Ini bukan bukti bahwa hubungannya pasti tidak ada.")
        st.markdown("**Saran praktis**")
        st.write(SARAN[path[0]])
    with dua:
        st.markdown("**Posisi dalam model**")
        st.graphviz_chart(diagram(k), width="stretch")
        st.markdown("**Perkiraan dan rentang keyakinan 95%**")
        st.plotly_chart(grafik_rentang([k]), width="stretch")
        st.caption("Titik = perkiraan, garis = rentang, garis merah = tidak ada hubungan.")
        if mediasi:
            st.markdown("**Langsung vs lewat kepuasan**")
            st.plotly_chart(grafik_mediasi(k), width="stretch")
    with tiga:
        st.dataframe([r for r in tabel() if r["Kode"] == k], hide_index=True, width="stretch")
        st.markdown("**Contoh kalimat penjelasan**")
        st.write(f"{k} {'didukung' if didukung(k) else 'tidak didukung'} dengan β = {angka(beta, 4)}, "
                 f"t = {angka(t)}, p {teks_p(p)}, dan rentang 95% dari {angka(lo, 4)} sampai {angka(hi, 4)}.")
        if mediasi:
            st.write("Pengaruh tidak langsung signifikan, sedangkan pengaruh langsung tidak (indirect-only mediation).")

st.divider()
st.caption("Data diambil pada satu waktu dengan purposive sampling, jadi hasil ini menunjukkan keterkaitan, "
           "bukan bukti sebab-akibat. Produktivitas adalah persepsi mahasiswa, bukan nilai atau IPK.")
