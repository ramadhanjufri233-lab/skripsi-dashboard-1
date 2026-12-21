"""Webkuliah Insight - dashboard hasil uji hipotesis skripsi (PLS-SEM, DeLone & McLean)."""
import streamlit as st
import plotly.graph_objects as go
from html import escape
from pathlib import Path

st.set_page_config(page_title="Webkuliah Insight", page_icon="🎓", layout="wide")

# =====================================================================
# DATA  (revisi angka di bagian ini saja; semua halaman membaca dari sini)
# =====================================================================
NAMA = {"X1": "Kualitas Sistem", "X2": "Kualitas Informasi", "X3": "Kualitas Layanan",
        "Z": "Kepuasan Pengguna", "Y": "Produktivitas Akademik"}
NAMA_PENDEK = {"X1": "Sistem", "X2": "Informasi", "X3": "Layanan",
               "Z": "Kepuasan", "Y": "Produktivitas"}
WARNA = {"X1": "#4F5BD5", "X2": "#3CC3DC", "X3": "#FBA847", "Z": "#8B7FE0", "Y": "#E86AA6"}

N = 150
GAMBAR_41 = Path(__file__).parent / "assets" / "gambar_4_1_diagram_jalur.png"
ALAT = "SmartPLS 4.1.2.1"
BOOTSTRAP = "5.000"

# R² (Tabel 4.16 skripsi). Isi None bila tidak mau ditampilkan.
R2 = {"Z": 0.5892, "Y": 0.5901}

VAF = {"H8": 54.08, "H9": 42.56, "H10": 59.13}  # persen, Tabel 4.22 skripsi
# Pengaruh total (TE) dari Tabel 4.22 skripsi (dihitung dari angka SmartPLS yang tidak dibulatkan)
TE = {"X1": 0.2432, "X2": 0.2680, "X3": 0.3477}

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

# Pengelompokan jalur per aspek kualitas
X = ["X1", "X2", "X3"]
KE_Z = {"X1": "H1", "X2": "H2", "X3": "H3"}        # aspek -> Kepuasan
LANGSUNG = {"X1": "H5", "X2": "H6", "X3": "H7"}    # aspek -> Produktivitas (langsung)
LEWAT_Z = {"X1": "H8", "X2": "H9", "X3": "H10"}    # aspek -> Kepuasan -> Produktivitas

# =====================================================================
# TEKS  (revisi kalimat di sini)
# =====================================================================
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

GLOSARIUM = {
    "PLS-SEM": "Teknik statistik untuk menguji banyak hubungan antar variabel sekaligus, termasuk variabel yang tidak bisa diukur langsung seperti kepuasan.",
    "β (koefisien jalur)": "Angka yang menunjukkan arah dan kekuatan hubungan dua variabel. Makin jauh dari nol, makin kuat. Tanda plus berarti searah.",
    "t-statistic": "Ukuran seberapa jelas sebuah hubungan terlihat dibandingkan gangguan acak. Umumnya nilai di atas 1,96 dianggap jelas pada tingkat 5 persen.",
    "p-value": "Peluang melihat hasil sejelas ini kalau sebenarnya tidak ada hubungan. Di bawah 0,05 dianggap signifikan.",
    "Rentang keyakinan 95%": "Rentang nilai yang masuk akal bagi hubungan sebenarnya. Kalau rentang tidak menyentuh nol, hubungan dianggap terbukti.",
    "Bootstrapping": "Cara menguji dengan mengacak ulang data responden ribuan kali (di sini 5.000 kali) untuk melihat kestabilan hasil.",
    "Pengaruh langsung dan tidak langsung": "Langsung: dari satu variabel ke variabel lain tanpa perantara. Tidak langsung: lewat perantara, di sini kepuasan.",
    "Mediasi": "Peran variabel perantara (mediator) yang menjelaskan bagaimana A berkaitan dengan B, misalnya kualitas, lalu kepuasan, lalu produktivitas.",
    "Indirect-only mediation": "Pengaruh hanya terbukti lewat perantara, sedangkan jalur langsungnya tidak signifikan. Jenis ini ditentukan dari signifikansi, bukan dari besar VAF.",
    "Common method bias (CMB)": "Risiko jawaban responden seragam karena cara pengukurannya sama (satu kuesioner, satu waktu), bukan karena hubungan antar variabel yang sebenarnya.",
    "Full collinearity VIF": "Uji untuk memeriksa potensi bias metode umum. Nilai di bawah 3,3 berarti tidak ada indikasi kuat bias tersebut.",
    "VAF": "Persentase pengaruh total yang berjalan lewat perantara. Makin besar, makin penting peran perantara.",
    "R²": "Persentase variasi sebuah variabel yang bisa dijelaskan oleh variabel lain di dalam model.",
    "Cross-sectional": "Data diambil satu kali saja, sehingga hanya menunjukkan keterkaitan, bukan sebab-akibat.",
    "Purposive sampling": "Memilih responden sesuai kriteria penelitian (di sini mahasiswa aktif S1 UNAS), bukan memilih secara acak.",
    "DeLone & McLean": "Model keberhasilan sistem informasi: kualitas sistem, informasi, dan layanan memengaruhi kepuasan pengguna, lalu dampaknya.",
}

ABU, HIJAU, MERAH, NAVY = "#9AA0AE", "#1FA463", "#E5484D", "#2F3250"
INDIGO, PERIWINKLE, ABU_MUDA = "#4F5BD5", "#C5C9F5", "#D9DBE3"

# =====================================================================
# FUNGSI BANTU
# =====================================================================
def angka(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def teks_p(p):
    return "< 0,001" if p < 0.001 else "= " + angka(p, 4)


def p_txt(p):
    return teks_p(p).replace("= ", "")


def koef(k):
    return HASIL[k][1]


def signifikan(k):
    _, _, _, p, lo, hi = HASIL[k]
    return p < 0.05 and not (lo <= 0 <= hi)


def didukung(k):
    return koef(k) > 0 and signifikan(k)


def jalur(k):
    return " → ".join(NAMA[v] for v in HASIL[k][0])


def jalur_pendek(k):
    return " → ".join(NAMA_PENDEK[v] for v in HASIL[k][0])


def jenis_mediasi(x):
    ind, lang = signifikan(LEWAT_Z[x]), signifikan(LANGSUNG[x])
    if ind and not lang:
        return "indirect-only mediation"
    if ind and lang:
        return "mediasi parsial"
    return "tidak ada mediasi"


def html(s):
    """Tampilkan HTML. Dipadatkan jadi satu baris agar tidak dibaca sebagai blok kode markdown."""
    st.markdown(" ".join(l.strip() for l in s.strip().splitlines()), unsafe_allow_html=True)


def tip(label, istilah):
    return f'<span class="tip" title="{escape(GLOSARIUM[istilah])}">{label}<sup>?</sup></span>'


def badge(ok, teks_ok="Terdukung", teks_no="Tidak didukung"):
    return (f'<span class="badge ok">✓ {teks_ok}</span>' if ok
            else f'<span class="badge no">✕ {teks_no}</span>')


def blok(apa, cara, arti):
    html(f'<div class="jelaskan"><div><b>Apa ini?</b>{apa}</div>'
         f'<div><b>Cara membaca</b>{cara}</div>'
         f'<div><b>Artinya buat mahasiswa</b>{arti}</div></div>')


def kartu_judul(judul, sub=""):
    html(f'<div class="card-title">{judul}</div>' + (f'<div class="card-sub">{sub}</div>' if sub else ""))


def pindah(halaman):
    st.session_state.page = halaman
    st.session_state["search_q"] = ""


# =====================================================================
# DIAGRAM & GRAFIK
# =====================================================================
# Kerangka konseptual: meniru Gambar 2.2 skripsi (kanvas 100 x 65).
KOTAK = {  # kode: (x tengah, y tengah, lebar, tinggi, peran variabel)
    "X1": (13, 50, 22, 11, "Variabel Independen"),
    "X2": (13, 30, 22, 11, "Variabel Independen"),
    "X3": (13, 10, 22, 11, "Variabel Independen"),
    "Z": (50, 30, 22, 14, "Variabel Mediasi"),
    "Y": (87, 30, 22, 14, "Variabel Dependen"),
}
# kode hipotesis: (dari, ke, titik jalur, posisi label, tulisan label seperti di Gambar 2.2)
GARIS = {
    "H1": ("X1", "Z", [(24, 50), (37, 50), (37, 34), (39, 34)], (37, 42), "H1 (H8)"),
    "H2": ("X2", "Z", [(24, 30), (39, 30)], (31.5, 30), "H2 (H9)"),
    "H3": ("X3", "Z", [(24, 10), (37, 10), (37, 26), (39, 26)], (37, 15), "H3 (H10)"),
    "H4": ("Z", "Y", [(61, 30), (76, 30)], (68.5, 30), "H4 (H8–H10)"),
    "H5": ("X1", "Y", [(13, 55.5), (13, 60), (87, 60), (87, 37)], (50, 60), "H5 (Langsung)"),
    "H6": ("X2", "Y", [(13, 24.5), (13, 19.5), (70, 19.5), (70, 26), (76, 26)], (45, 19.5), "H6 (Langsung)"),
    "H7": ("X3", "Y", [(13, 4.5), (13, 1), (87, 1), (87, 23)], (50, 1), "H7 (Langsung)"),
}


def diagram_model(aktif=None, kompak=False):
    """Kerangka konseptual penelitian. aktif = kode hipotesis yang disorot, None = semua."""
    fs_kotak, fs_label = (9.5, 9) if kompak else (12, 11)
    sorot = set()
    if aktif:
        p = HASIL[aktif][0]
        sorot = set(zip(p, p[1:]))
    fig = go.Figure()
    shapes, anns = [], []
    for kode, (dari, ke, titik, (lx, ly), teks) in GARIS.items():
        ok = didukung(kode)
        redup = bool(aktif) and (dari, ke) not in sorot
        warna = "#E3E5EC" if redup else (HIJAU if ok else ABU)
        lw = 2 if redup else (4 if aktif else 2.5)
        fig.add_trace(go.Scatter(x=[t[0] for t in titik], y=[t[1] for t in titik], mode="lines",
                                 line=dict(color=warna, width=lw, dash="solid" if ok else "dash"),
                                 hoverinfo="skip", showlegend=False))
        (xa, ya), (xb, yb) = titik[-2], titik[-1]
        dx = (xb > xa) - (xb < xa)
        dy = (yb > ya) - (yb < ya)
        anns.append(dict(x=xb, y=yb, ax=xb - 1.6 * dx, ay=yb - 1.6 * dy, xref="x", yref="y", axref="x", ayref="y",
                         showarrow=True, arrowhead=2, arrowsize=0.75 if kompak else 1.1, arrowwidth=lw,
                         arrowcolor=warna, text=""))
        b = koef(kode)
        isi = (f"<b>{kode}</b>" if kompak
               else f"<b>{teks}</b><br>β {angka(b, 2)} {'✓' if ok else '✕'}")
        anns.append(dict(x=lx, y=ly, xref="x", yref="y", text=isi, showarrow=False, bgcolor="white",
                         borderpad=2, font=dict(size=fs_label, color="#C4C8D6" if redup else NAVY)))
        fig.add_trace(go.Scatter(
            x=[lx], y=[ly], mode="markers", marker=dict(size=28, opacity=0), showlegend=False,
            hovertemplate=(f"<b>{kode}: {jalur(kode)}</b><br>β = {angka(b, 4)}<br>t = {angka(HASIL[kode][2])}"
                           f"<br>p {teks_p(HASIL[kode][3])}<br>{'Terdukung' if ok else 'Tidak didukung'}<extra></extra>")))
    for v, (cx, cy, w, h, peran) in KOTAK.items():
        shapes.append(dict(type="rect", x0=cx - w / 2, x1=cx + w / 2, y0=cy - h / 2, y1=cy + h / 2,
                           line=dict(color=WARNA[v], width=2 if kompak else 2.5), fillcolor="white", layer="below"))
        if kompak:
            teks = f"<b>{NAMA_PENDEK[v]}</b><br>({v})"
        else:
            teks = f"<b>{NAMA[v]}</b><br><b>({v})</b><br><i>({peran})</i>"
            if R2.get(v) is not None:
                teks += f'<br><span style="color:{INDIGO}">R² = {angka(R2[v], 3)}</span>'
        anns.append(dict(x=cx, y=cy, xref="x", yref="y", text=teks, showarrow=False,
                         font=dict(size=fs_kotak, color=NAVY)))
    fig.update_layout(shapes=shapes, annotations=anns, showlegend=False,
                      xaxis=dict(visible=False, range=[0, 100], fixedrange=True),
                      yaxis=dict(visible=False, range=[-2, 63], fixedrange=True))
    return tata_dasar(fig, 270 if kompak else 470)


def tata_dasar(fig, tinggi):
    fig.update_layout(
        height=tinggi, margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Poppins, sans-serif", size=13, color="#4A4F66"),
        separators=",.",
        hoverlabel=dict(bgcolor=NAVY, bordercolor=NAVY, font=dict(color="white", size=13)))
    return fig


def grafik_grup():
    """Grouped bar: tiga seri efek untuk tiap aspek kualitas."""
    xs = [NAMA_PENDEK[x] for x in X]
    seri = [("Ke Kepuasan", KE_Z, PERIWINKLE),
            ("Langsung ke Produktivitas", LANGSUNG, ABU_MUDA),
            ("Lewat Kepuasan ke Produktivitas", LEWAT_Z, INDIGO)]
    fig = go.Figure()
    for nama, peta, warna in seri:
        ys = [koef(peta[x]) for x in X]
        fig.add_trace(go.Bar(
            name=nama, x=xs, y=ys, marker_color=warna, marker_cornerradius=6,
            text=[angka(v, 2) for v in ys], textposition="outside", cliponaxis=False,
            hovertext=[f"{jalur(peta[x])}<br>β = {angka(koef(peta[x]), 4)}<br>p {teks_p(HASIL[peta[x]][3])}"
                       for x in X],
            hoverinfo="text"))
    top = max(koef(k) for k in HASIL)
    fig.update_layout(barmode="group", bargap=0.35, bargroupgap=0.08,
                      legend=dict(orientation="h", y=1.18, x=0, font=dict(size=12)),
                      yaxis=dict(title="β", range=[0, top * 1.22], showgrid=True, gridcolor="#EEF0F5",
                                 zeroline=False),
                      xaxis=dict(showgrid=False))
    tata_dasar(fig, 340)
    fig.update_layout(margin=dict(l=10, r=10, t=44, b=10))
    return fig


def grafik_donat(ind):
    fig = go.Figure(go.Pie(
        labels=[NAMA[x] for x in ind], values=list(ind.values()), hole=0.64, sort=False,
        marker=dict(colors=[WARNA[x] for x in ind], line=dict(color="white", width=3)),
        textinfo="none",
        hovertemplate="<b>%{label}</b><br>β tidak langsung = %{value:.4f}<br>porsi %{percent:.1%}<extra></extra>"))
    fig.update_layout(showlegend=False,
                      annotations=[dict(text="Efek tidak<br>langsung", x=0.5, y=0.5, showarrow=False,
                                        font=dict(size=13, color="#8B90A5"))])
    return tata_dasar(fig, 250)


POSISI_GELEMBUNG = {"X1": (30, 70), "X2": (27, 26), "X3": (70, 42)}


def grafik_gelembung():
    fig = go.Figure()
    for x in X:
        v = VAF[LEWAT_Z[x]]
        px, py = POSISI_GELEMBUNG[x]
        fig.add_trace(go.Scatter(
            x=[px], y=[py], mode="markers+text",
            marker=dict(size=v * 2.4, color=WARNA[x], opacity=0.96, line=dict(width=0)),
            text=[f"<b>{angka(v, 0)}%</b><br>{NAMA_PENDEK[x]}"],
            textfont=dict(color="white", size=14),
            hovertemplate=f"<b>{NAMA[x]}</b><br>{angka(v, 2)}% pengaruh total lewat kepuasan<extra></extra>"))
    fig.update_layout(showlegend=False,
                      xaxis=dict(visible=False, range=[0, 100]),
                      yaxis=dict(visible=False, range=[0, 100]))
    return tata_dasar(fig, 320)


def grafik_rentang(kode):
    """Titik = koefisien, garis = rentang keyakinan 95%."""
    fig = go.Figure()
    for k in kode:
        _, b, _, _, lo, hi = HASIL[k]
        fig.add_trace(go.Scatter(
            x=[b], y=[k], mode="markers+text", text=[angka(b, 4)], textposition="top center",
            marker=dict(size=13, color=HIJAU if didukung(k) else ABU),
            error_x=dict(type="data", symmetric=False, array=[hi - b], arrayminus=[b - lo],
                         thickness=3, width=8, color=HIJAU if didukung(k) else ABU),
            hovertemplate=f"{jalur(k)}<br>β = {angka(b, 4)}<br>rentang {angka(lo)} sampai {angka(hi)}<extra></extra>"))
    kiri = min(min(HASIL[k][4] for k in kode) - 0.06, -0.05)
    kanan = max(HASIL[k][5] for k in kode) + 0.08
    fig.add_vline(x=0, line_dash="dash", line_color=MERAH, annotation_text="nol")
    fig.update_layout(showlegend=False,
                      xaxis=dict(title="Kekuatan hubungan (β)", range=[kiri, kanan], gridcolor="#EEF0F5",
                                 zeroline=False),
                      yaxis=dict(type="category", categoryorder="array", categoryarray=list(kode)[::-1]))
    tata_dasar(fig, 150 + 44 * len(kode))
    fig.update_layout(margin=dict(l=10, r=10, t=34, b=10))
    return fig


def grafik_mediasi(kode, tinggi=200):
    """Bagian pengaruh total yang langsung vs lewat kepuasan."""
    x = HASIL[kode][0][0]
    lang = LANGSUNG[x]
    de, ie, vaf = koef(lang), koef(kode), VAF[kode]
    fig = go.Figure()
    for nama, v, persen, warna, tw in [
        (f"Langsung ({'signifikan' if signifikan(lang) else 'tidak signifikan'})", de, 100 - vaf, ABU_MUDA, "#4A4F66"),
        (f"Lewat kepuasan ({'signifikan' if signifikan(kode) else 'tidak signifikan'})", ie, vaf, INDIGO, "#FFFFFF"),
    ]:
        fig.add_trace(go.Bar(
            y=[NAMA_PENDEK[x]], x=[v], name=nama, orientation="h", marker_color=warna,
            text=[f"{angka(persen, 1)}%"], textposition="inside", insidetextanchor="middle",
            textfont=dict(color=tw, size=13),
            hovertemplate=f"{nama}<br>β = {angka(v, 4)}<br>porsi {angka(persen, 2)}%<extra></extra>"))
    fig.update_layout(barmode="stack",
                      legend=dict(orientation="h", y=-0.45, x=0, font=dict(size=12)),
                      xaxis=dict(title=f"Pengaruh total = {angka(TE[x], 4)}", showgrid=False, zeroline=False),
                      yaxis=dict(visible=False))
    tata_dasar(fig, tinggi)
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=70))
    return fig


def tampil_grafik(fig, key):
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False}, key=key)


# =====================================================================
# TAMPILAN (CSS)
# =====================================================================
CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
.stApp, .stApp p, .stApp label, .stApp input, .stApp button p {font-family:'Poppins',sans-serif;}
.stApp {background:#F5F6FA;}
.block-container {padding:1.6rem 2.2rem 3rem; max-width:1320px;}
header[data-testid="stHeader"] {background:transparent;}
footer, #MainMenu {visibility:hidden;}
section[data-testid="stSidebar"] {background:#FFFFFF; border-right:1px solid #EEF0F5;}
.brand {display:flex; align-items:center; gap:10px; font-weight:600; color:#2F3250; font-size:15px; margin:6px 0 22px;}
.brand .logo {width:30px; height:30px; border-radius:50%; background:#4F5BD5; color:#fff; display:flex; align-items:center; justify-content:center; font-size:15px;}
.grup {font-size:11px; letter-spacing:.08em; color:#A0A5B8; margin:18px 0 6px; font-weight:500;}
[class*="st-key-nav_"] button {width:100%; justify-content:flex-start; background:transparent; border:none; color:#7A7F95; font-weight:500; padding:.55rem .8rem; border-radius:10px; box-shadow:none;}
[class*="st-key-nav_"] button:hover {background:#F1F2FB; color:#4F5BD5;}
[class*="st-key-nav_"] button p {font-size:14px; color:inherit;}
[class*="st-key-card"] {background:#FFFFFF; border:1px solid #EEF0F5; border-radius:16px; padding:20px 22px; box-shadow:0 6px 18px rgba(30,34,80,.04);}
[class*="st-key-go_"] {display:flex; justify-content:flex-end;}
[class*="st-key-go_"] button {border:1px solid #E3E5F0; background:#fff; color:#4F5BD5; border-radius:10px; min-height:0; padding:4px 14px;}
[class*="st-key-go_"] button p {font-size:12px; font-weight:500; color:#4F5BD5;}
[class*="st-key-search"] [data-baseweb="input"] {background:#fff; border:1px solid #EEF0F5; border-radius:12px;}
[class*="st-key-search"] input {font-size:14px;}
.page-title {font-size:24px; font-weight:600; color:#2F3250; margin:4px 0 14px;}
.card-title {font-size:16px; font-weight:600; color:#2F3250;}
.card-sub {font-size:12.5px; color:#8B90A5; margin:2px 0 8px;}
.kpi-label {font-size:14px; color:#8B90A5;}
.kpi-num {font-size:32px; font-weight:700; color:#2F3250; line-height:1.25;}
.kpi-num.sm {font-size:24px;}
.kpi-note {font-size:12.5px; font-weight:500; margin:2px 0 14px;}
.kpi-note.up {color:#1FA463;}
.kpi-note.down {color:#E5484D;}
.metrics {display:flex; gap:30px; margin:12px 0 4px; flex-wrap:wrap;}
.jelaskan {background:#F7F8FC; border-radius:12px; padding:12px 14px; margin-top:10px; font-size:13px; line-height:1.55; color:#4A4F66;}
.jelaskan div + div {margin-top:8px;}
.jelaskan b {display:block; font-size:11px; letter-spacing:.05em; text-transform:uppercase; color:#4F5BD5; font-weight:600;}
.badge {display:inline-block; padding:3px 11px; border-radius:999px; font-size:12px; font-weight:600;}
.badge.ok {background:#E3F6EC; color:#12804A;}
.badge.no {background:#F0F1F5; color:#6B7085;}
.tabel {overflow-x:auto;}
.tbl {width:100%; border-collapse:collapse; font-size:13px;}
.tbl th {text-align:left; color:#8B90A5; font-weight:500; padding:8px 10px; border-bottom:1px solid #EEF0F5; white-space:nowrap;}
.tbl td {padding:10px; border-bottom:1px solid #F3F4F8; color:#3A3F58;}
.rank {display:flex; align-items:center; gap:12px; padding:10px 0; border-bottom:1px solid #F0F1F6;}
.rank:last-child {border-bottom:none;}
.dot {width:36px; height:36px; border-radius:50%; display:flex; align-items:center; justify-content:center; color:#fff; font-weight:600; font-size:12px; flex:none;}
.rank .nm {flex:1; font-size:13px; color:#3A3F58;}
.rank .vl {font-size:12.5px; color:#8B90A5; font-weight:500;}
.leg {display:flex; justify-content:space-around; gap:8px; margin-top:4px;}
.leg div {font-size:12.5px; color:#6B7085; text-align:center;}
.leg i {display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:6px;}
.leg b {display:block; font-size:14px; color:#2F3250;}
.chip {background:#fff; border:1px solid #EEF0F5; border-radius:12px; padding:9px 14px; font-size:13px; color:#4A4F66; text-align:center; font-weight:500;}
.tip {border-bottom:1px dotted #8B90A5; cursor:help;}
.tip sup {color:#4F5BD5; font-weight:700; margin-left:1px;}
.istilah {padding:12px 0; border-bottom:1px solid #F0F1F6;}
.istilah b {color:#2F3250; font-size:14px;}
.istilah span {display:block; color:#5C617A; font-size:13.5px; margin-top:2px; line-height:1.55;}
.fakta {padding:9px 0; border-bottom:1px solid #F0F1F6; font-size:13.5px; color:#3A3F58; line-height:1.55;}
.fakta b {color:#2F3250;}
@media (max-width: 640px) {.block-container {padding:1rem 1rem 2rem;}}
</style>"""

MENU = [("ringkasan", "Ringkasan", ":material/dashboard:"),
        ("peta", "Peta Model", ":material/account_tree:"),
        ("uji", "Uji Hipotesis", ":material/fact_check:"),
        ("mediasi", "Mediasi", ":material/alt_route:")]
LAIN = [("kamus", "Kamus Istilah", ":material/menu_book:"),
        ("metode", "Catatan Metodologi", ":material/info:")]


def sidebar():
    with st.sidebar:
        html('<div class="brand"><span class="logo">🎓</span>Webkuliah Insight</div>')
        html('<div class="grup">MENU</div>')
        for kode, label, ikon in MENU:
            st.button(label, key=f"nav_{kode}", icon=ikon, on_click=pindah, args=(kode,))
        html('<div class="grup">LAINNYA</div>')
        for kode, label, ikon in LAIN:
            st.button(label, key=f"nav_{kode}", icon=ikon, on_click=pindah, args=(kode,))
    aktif = st.session_state.page
    st.markdown(f"<style>.st-key-nav_{aktif} button {{background:#E8EAFB !important; color:#4F5BD5 !important;}}</style>",
                unsafe_allow_html=True)


def topbar():
    kiri, kanan = st.columns([3, 1.3])
    with kiri:
        q = st.text_input("Cari", placeholder="Cari istilah atau hipotesis (mis. mediasi, H3)",
                          label_visibility="collapsed", key="search_q")
    with kanan:
        html('<div class="chip">🎓 Skripsi · UNAS</div>')
    return q.strip()


# =====================================================================
# HALAMAN
# =====================================================================
def page_ringkasan():
    html('<div class="page-title">Ringkasan</div>')
    jumlah = sum(didukung(k) for k in HASIL)
    tidak = [k for k in HASIL if not didukung(k)]
    langsung_kuat = [k for k in HASIL if len(HASIL[k][0]) == 2 and didukung(k)]
    kuat = max(langsung_kuat, key=koef) if langsung_kuat else None
    top_kz = max(X, key=lambda x: koef(KE_Z[x]))
    penuh = all(jenis_mediasi(x) == "indirect-only mediation" for x in X)
    ind = {x: koef(LEWAT_Z[x]) for x in X if didukung(LEWAT_Z[x])}
    total_ind = sum(ind.values())

    kiri, kanan = st.columns([1.9, 1.1], gap="medium")

    with kiri:
        with st.container(key="card_kpi"):
            a, b, c = st.columns([1.4, 1.2, 0.9])
            with a:
                catatan = (f'<div class="kpi-note up">Terkuat: {jalur_pendek(kuat)} (β {angka(koef(kuat), 2)})</div>'
                           if kuat else '<div class="kpi-note"></div>')
                html(f'<div class="kpi-label">Hipotesis terdukung</div>'
                     f'<div class="kpi-num">{jumlah} dari {len(HASIL)}</div>{catatan}')
            with b:
                html(f'<div class="kpi-label">Tidak terdukung</div>'
                     f'<div class="kpi-num">{len(tidak)}</div>'
                     f'<div class="kpi-note down">{", ".join(tidak) if tidak else "Tidak ada"}</div>')
            with c:
                st.button("Lihat detail", key="go_uji", on_click=pindah, args=("uji",))
            kartu_judul("Kekuatan hubungan tiap aspek", f"Koefisien jalur (β) dari {N} responden")
            tampil_grafik(grafik_grup(), "g_grup")
            if penuh:
                arti = (f"Aspek {NAMA_PENDEK[top_kz].lower()} paling erat kaitannya dengan kepuasan "
                        f"(β {angka(koef(KE_Z[top_kz]), 2)}). Ke produktivitas, pengaruhnya terutama lewat kepuasan, bukan langsung.")
            else:
                arti = (f"Aspek {NAMA_PENDEK[top_kz].lower()} paling erat kaitannya dengan kepuasan "
                        f"(β {angka(koef(KE_Z[top_kz]), 2)}). Peran kepuasan sebagai perantara dibahas di halaman Mediasi.")
            blok("Perbandingan kekuatan hubungan tiga aspek Webkuliah (sistem, informasi, layanan) dengan kepuasan dan produktivitas mahasiswa.",
                 f"Makin tinggi batang, makin kuat hubungannya. Batang abu-abu berarti hubungan langsungnya belum terbukti. Angka {tip('β', 'β (koefisien jalur)')} ada di atas batang.",
                 arti)

    with kanan:
        with st.container(key="card_donat"):
            kartu_judul("Lewat mana pengaruhnya mengalir?", "Porsi efek tidak langsung lewat Kepuasan (H8–H10)")
            if ind:
                tampil_grafik(grafik_donat(ind), "g_donat")
                legenda = "".join(
                    f'<div><i style="background:{WARNA[x]}"></i>{NAMA_PENDEK[x]}<b>{angka(v / total_ind * 100, 1)}%</b></div>'
                    for x, v in ind.items())
                html(f'<div class="leg">{legenda}</div>')
                besar = max(ind, key=ind.get)
                blok("Dari seluruh pengaruh yang mengalir lewat kepuasan, bagian mana yang berasal dari sistem, informasi, dan layanan.",
                     "Makin besar potongan, makin besar sumbangannya. Ini perbandingan antar tiga jalur, bukan persentase mahasiswa.",
                     f"Aspek {NAMA_PENDEK[besar].lower()} menyumbang porsi terbesar, {angka(ind[besar] / total_ind * 100, 1)}%. "
                     "Perbedaan antar jalur ini belum diuji secara statistik.")
            else:
                st.info("Belum ada jalur tidak langsung yang terdukung.")

    k1, k2, k3 = st.columns(3, gap="medium")

    with k1:
        with st.container(key="card_gelembung"):
            kartu_judul("Peran kepuasan sebagai jembatan", "Porsi pengaruh total yang lewat Kepuasan (VAF)")
            tampil_grafik(grafik_gelembung(), "g_gelembung")
            x_vaf = max(X, key=lambda x: VAF[LEWAT_Z[x]])
            blok("Seberapa besar pengaruh total tiap aspek ke produktivitas yang berjalan lewat kepuasan.",
                 f"Makin besar gelembung dan persennya, makin banyak pengaruh yang melewati kepuasan. {tip('VAF', 'VAF')} adalah nama ukurannya.",
                 f"Untuk aspek {NAMA_PENDEK[x_vaf].lower()}, sekitar {angka(VAF[LEWAT_Z[x_vaf]], 0)}% pengaruh totalnya ke produktivitas melewati kepuasan mahasiswa.")

    with k2:
        with st.container(key="card_rank"):
            kartu_judul("Hubungan terkuat", "Lima hubungan terbukti dengan β terbesar")
            urut = sorted(langsung_kuat + [k for k in HASIL if len(HASIL[k][0]) == 3 and didukung(k)],
                          key=koef, reverse=True)[:5]
            baris = "".join(
                f'<div class="rank"><div class="dot" style="background:{WARNA[HASIL[k][0][0]]}">{k}</div>'
                f'<div class="nm">{jalur_pendek(k)}</div><div class="vl">β {angka(koef(k), 2)}</div></div>'
                for k in urut)
            html(f'<div>{baris}</div>')
            arti = (f"Yang terkuat: {jalur_pendek(kuat)} (β {angka(koef(kuat), 2)}). {ARTI[kuat]}" if kuat
                    else "Belum ada hubungan langsung yang terbukti.")
            blok("Lima hubungan terkuat yang terbukti secara statistik pada penelitian ini.",
                 f"Urutan dari atas ke bawah berdasarkan angka {tip('β', 'β (koefisien jalur)')} di kanan. Warna bulatan mengikuti variabel asal.",
                 arti)

    with k3:
        with st.container(key="card_peta"):
            a, b = st.columns([2, 1])
            with a:
                kartu_judul("Peta model", "Alur hubungan lima variabel")
            with b:
                st.button("Lihat detail", key="go_peta", on_click=pindah, args=("peta",))
            tampil_grafik(diagram_model(kompak=True), "g_peta_mini")
            if any(v is not None for v in R2.values()):
                ukuran = "".join(f'<div><b>{angka(v, 2)}</b>R² {NAMA_PENDEK[k]}</div>'
                                 for k, v in R2.items() if v is not None)
                html(f'<div class="leg">{ukuran}</div>')
            if penuh:
                arti = "Alurnya terbaca: kualitas Webkuliah, lalu kepuasan, lalu produktivitas. Jalur langsung dari kualitas ke produktivitas belum terbukti."
            else:
                arti = "Alurnya terbaca: kualitas Webkuliah berkaitan dengan kepuasan, dan kepuasan berkaitan dengan produktivitas."
            blok("Peta alur hubungan antar lima variabel penelitian. Panah menunjukkan arah hubungan yang diuji.",
                 "Panah hijau tebal berarti hubungan terbukti. Panah abu putus-putus berarti belum terbukti.",
                 arti)


def tabel_hipotesis():
    baris = ""
    for k in HASIL:
        _, b, t, p, lo, hi = HASIL[k]
        baris += (f'<tr><td><b>{k}</b></td><td>{jalur(k)}</td><td>{angka(b, 4)}</td><td>{angka(t)}</td>'
                  f'<td>{p_txt(p)}</td><td>{angka(lo)} s.d. {angka(hi)}</td><td>{badge(didukung(k))}</td></tr>')
    html('<div class="tabel"><table class="tbl"><thead><tr><th>Hipotesis</th><th>Jalur</th><th>β</th><th>t</th>'
         '<th>p-value</th><th>Rentang 95%</th><th>Keputusan</th></tr></thead>'
         f'<tbody>{baris}</tbody></table></div>')


def page_peta():
    html('<div class="page-title">Peta Model</div>')
    jumlah = sum(didukung(k) for k in HASIL)
    tidak = [k for k in HASIL if not didukung(k)]
    penuh = all(jenis_mediasi(x) == "indirect-only mediation" for x in X)
    with st.container(key="card_peta_besar"):
        tab1, tab2 = st.tabs(["Kerangka konseptual (Gambar 2.2)", "Hasil estimasi SmartPLS (Gambar 4.1)"])
        with tab1:
            kartu_judul("Kerangka konseptual penelitian",
                        "Kualitas sistem, informasi, layanan, lalu kepuasan, lalu produktivitas akademik")
            tampil_grafik(diagram_model(), "g_peta_besar")
            blok("Kerangka konseptual penelitian: tiga aspek kualitas Webkuliah, kepuasan pengguna sebagai perantara, dan produktivitas akademik.",
                 "Garis lurus adalah jalur lewat kepuasan, garis putus-putus adalah jalur langsung. Kode dalam kurung (H8–H10) adalah hipotesis jalur tidak langsung. Warna hijau berarti terbukti, abu berarti belum, dan ✓ atau ✕ menunjukkan keputusannya.",
                 "Kualitas Webkuliah berkaitan dengan kepuasan, dan kepuasan berkaitan dengan produktivitas. Jalur langsung dari kualitas ke produktivitas belum terbukti." if penuh else
                 "Kualitas Webkuliah berkaitan dengan kepuasan, dan kepuasan berkaitan dengan produktivitas.")
        with tab2:
            kartu_judul("Diagram jalur hasil estimasi PLS-SEM", f"Gambar 4.1 skripsi, n = {N}")
            if GAMBAR_41.exists():
                st.image(str(GAMBAR_41), width="stretch")
            else:
                st.info("Gambar belum ada. Simpan gambar diagram jalur dari SmartPLS ke assets/gambar_4_1_diagram_jalur.png.")
            blok("Hasil perhitungan SmartPLS pada data utama: tiap indikator, tiap variabel, dan jalur antar variabel.",
                 "Angka pada panah dari lingkaran ke kotak kuning adalah outer loading. Angka pada panah antar lingkaran adalah koefisien jalur. Angka di dalam lingkaran adalah R².",
                 "Semua koefisien jalur bernilai positif. Kepuasan dan produktivitas masing-masing dijelaskan model sekitar 59 persen.")
    with st.container(key="card_tabel"):
        kartu_judul("Hasil uji kesepuluh hipotesis", f"{N} responden, bootstrapping {BOOTSTRAP} subsampel")
        tabel_hipotesis()
        blok("Hasil uji untuk kesepuluh hipotesis dalam satu tabel.",
             f"Lihat kolom Keputusan. Hipotesis didukung jika {tip('p-value', 'p-value')} di bawah 0,05 dan {tip('rentang 95%', 'Rentang keyakinan 95%')} tidak menyentuh nol.",
             f"{jumlah} dari {len(HASIL)} hipotesis didukung." + (f" Yang tidak didukung: {', '.join(tidak)}." if tidak else ""))


def page_uji():
    html('<div class="page-title">Uji Hipotesis</div>')
    with st.container(key="card_pilih"):
        kartu_judul("Pilih hipotesis",
                    "H1–H4: ke dan dari kepuasan · H5–H7: langsung ke produktivitas · H8–H10: lewat kepuasan")
        k = st.radio("Hipotesis", list(HASIL), horizontal=True, label_visibility="collapsed", key="hip")

    _, b, t, p, lo, hi = HASIL[k]
    kiri, kanan = st.columns([1.25, 1], gap="medium")
    with kiri:
        with st.container(key="card_detail"):
            html(f'{badge(didukung(k), "Hipotesis didukung", "Hipotesis tidak didukung")}')
            kartu_judul(f"{k}: {jalur(k)}")
            html(f'<div class="card-sub" style="font-size:13.5px;color:#4A4F66;">{ARTI[k]}</div>')
            html('<div class="metrics">'
                 f'<div><div class="kpi-label">{tip("Koefisien (β)", "β (koefisien jalur)")}</div><div class="kpi-num sm">{angka(b, 4)}</div></div>'
                 f'<div><div class="kpi-label">{tip("t-statistic", "t-statistic")}</div><div class="kpi-num sm">{angka(t)}</div></div>'
                 f'<div><div class="kpi-label">{tip("p-value", "p-value")}</div><div class="kpi-num sm">{p_txt(p)}</div></div>'
                 '</div>')
            tampil_grafik(grafik_rentang([k]), f"g_rentang_{k}")
            if didukung(k):
                arti = (f"Hubungan ini terbukti: rentang {angka(lo)} sampai {angka(hi)} seluruhnya di atas nol, "
                        f"dan p-value {teks_p(p)} berada di bawah 0,05.")
            else:
                arti = (f"Belum cukup bukti: rentang {angka(lo)} sampai {angka(hi)} melewati nol atau p-value {teks_p(p)} "
                        "di atas 0,05, jadi hubungan ini bisa saja nol.")
            blok("Titik adalah perkiraan kekuatan hubungan. Garis di kiri-kanan titik adalah rentang yang masih mungkin (keyakinan 95%).",
                 "Jika garis tidak menyentuh garis merah putus-putus (nol), hubungannya terbukti. Titik hijau berarti terdukung, abu-abu berarti tidak.",
                 arti)
    with kanan:
        with st.container(key="card_posisi"):
            kartu_judul("Posisi dalam model", "Jalur yang diuji ditebalkan")
            tampil_grafik(diagram_model(k, kompak=True), f"g_posisi_{k}")
            blok("Peta model dengan jalur hipotesis ini ditebalkan.",
                 "Panah tebal adalah jalur yang sedang diuji. Panah pudar adalah jalur lain.",
                 f"Hipotesis ini menguji hubungan {jalur_pendek(k).lower()}.")
        if len(HASIL[k][0]) == 3:
            x = HASIL[k][0][0]
            with st.container(key="card_mediasi_mini"):
                kartu_judul("Langsung vs lewat kepuasan", f"Aspek {NAMA_PENDEK[x].lower()}")
                tampil_grafik(grafik_mediasi(k), f"g_med_{k}")
                blok("Perbandingan bagian pengaruh yang langsung ke produktivitas dan yang lewat kepuasan.",
                     f"Batang biru adalah bagian lewat kepuasan, batang abu adalah bagian langsung. Persen menunjukkan porsi dari pengaruh total ({tip('VAF', 'VAF')}).",
                     f"Sekitar {angka(VAF[k], 1)}% pengaruh total aspek {NAMA_PENDEK[x].lower()} lewat kepuasan. Jenisnya: {jenis_mediasi(x)}.")


def page_mediasi():
    html('<div class="page-title">Mediasi</div>')
    cols = st.columns(3, gap="medium")
    for col, x in zip(cols, X):
        k = LEWAT_Z[x]
        with col:
            with st.container(key=f"card_med_{x}"):
                html(badge(signifikan(k), jenis_mediasi(x).capitalize(), "Tidak ada mediasi"))
                kartu_judul(f"{k}: {jalur_pendek(k)}", NAMA[x])
                tampil_grafik(grafik_mediasi(k, 190), f"g_mediasi_{k}")
                html('<div class="metrics">'
                     f'<div><div class="kpi-label">Tidak langsung</div><div class="kpi-num sm">{angka(koef(k), 2)}</div></div>'
                     f'<div><div class="kpi-label">Langsung</div><div class="kpi-num sm">{angka(koef(LANGSUNG[x]), 2)}</div></div>'
                     '</div>')
    with st.container(key="card_med_tabel"):
        kartu_judul("Rincian efek langsung dan tidak langsung", f"Bootstrapping {BOOTSTRAP} subsampel")
        baris = ""
        for x in X:
            lang, ind = LANGSUNG[x], LEWAT_Z[x]
            baris += (f'<tr><td><b>{NAMA[x]}</b></td>'
                      f'<td>{angka(koef(lang), 4)}</td><td>{p_txt(HASIL[lang][3])}</td>'
                      f'<td>{angka(koef(ind), 4)}</td><td>{p_txt(HASIL[ind][3])}</td>'
                      f'<td>{angka(TE[x], 4)}</td><td>{angka(VAF[ind], 2)}%</td>'
                      f'<td>{jenis_mediasi(x)}</td></tr>')
        html('<div class="tabel"><table class="tbl"><thead><tr><th>Aspek</th><th>β langsung</th><th>p langsung</th>'
             '<th>β tidak langsung</th><th>p tidak langsung</th><th>Total</th><th>VAF</th><th>Jenis</th></tr></thead>'
             f'<tbody>{baris}</tbody></table></div>')
        semua_penuh = all(jenis_mediasi(x) == "indirect-only mediation" for x in X)
        arti = ("Untuk ketiga aspek, pengaruh ke produktivitas terbukti hanya lewat kepuasan, bukan langsung. "
                "Kepuasan adalah jembatan utama antara kualitas Webkuliah dan produktivitas.") if semua_penuh else \
               "Peran kepuasan berbeda antar aspek. Lihat kolom Jenis untuk tiap aspek."
        blok("Rincian pengaruh langsung dan pengaruh lewat kepuasan untuk tiap aspek kualitas Webkuliah.",
             f"Bandingkan kolom p langsung dan p tidak langsung. Jika hanya yang tidak langsung di bawah 0,05, polanya disebut {tip('indirect-only mediation', 'Indirect-only mediation')}.",
             arti)


def page_kamus():
    html('<div class="page-title">Kamus Istilah</div>')
    with st.container(key="card_kamus"):
        kartu_judul("Istilah yang dipakai di dashboard", "Penjelasan singkat dengan bahasa sehari-hari")
        isi = "".join(f'<div class="istilah"><b>{escape(k)}</b><span>{escape(v)}</span></div>'
                      for k, v in GLOSARIUM.items())
        html(f'<div>{isi}</div>')


def page_metode():
    html('<div class="page-title">Catatan Metodologi</div>')
    kiri, kanan = st.columns(2, gap="medium")
    with kiri:
        with st.container(key="card_met1"):
            kartu_judul("Tentang penelitian")
            html(f'<div class="fakta"><b>Model:</b> {tip("DeLone & McLean", "DeLone & McLean")} (2003) tanpa variabel Use: '
                 'kualitas sistem, informasi, dan layanan, kepuasan pengguna (perantara), produktivitas akademik.</div>'
                 f'<div class="fakta"><b>Metode:</b> kuantitatif, {tip("PLS-SEM", "PLS-SEM")} dengan {ALAT}, '
                 f'{tip("bootstrapping", "Bootstrapping")} {BOOTSTRAP} subsampel.</div>'
                 f'<div class="fakta"><b>Responden:</b> {N} mahasiswa S1 UNAS yang sudah memakai Webkuliah minimal satu semester '
                 f'dan pernah mengumpulkan tugas lewat platform, dipilih dengan {tip("purposive sampling", "Purposive sampling")}. '
                 'Kuesioner tertutup skala Likert 1–5 dengan 26 pernyataan.</div>'
                 '<div class="fakta"><b>Data uji coba:</b> 40 responden pilot menjadi bagian dari 150 responden akhir (40 pilot + 110 tambahan) '
                 'karena instrumen tidak berubah dan atas persetujuan dosen pembimbing. Tidak ada indikator yang dihapus.</div>'
                 '<div class="fakta"><b>Keputusan hipotesis:</b> didukung bila β positif, p-value di bawah 0,05, '
                 'dan rentang keyakinan 95% tidak menyentuh nol.</div>')
    with kanan:
        with st.container(key="card_met2"):
            kartu_judul("Hal yang perlu diingat saat membaca hasil")
            html(f'<div class="fakta"><b>Keterkaitan, bukan sebab-akibat.</b> Data diambil satu waktu ({tip("cross-sectional", "Cross-sectional")}), '
                 'jadi hasil dibaca sebagai keterkaitan statistik.</div>'
                 '<div class="fakta"><b>Berdasarkan persepsi.</b> Produktivitas dan kepuasan diukur lewat penilaian mahasiswa sendiri.</div>'
                 '<div class="fakta"><b>Tidak untuk digeneralisasi.</b> Responden dipilih dengan purposive sampling dan sebarannya tidak merata antarfakultas, '
                 'jadi hasil menggambarkan responden yang diteliti, bukan seluruh mahasiswa UNAS atau kampus lain.</div>'
                 f'<div class="fakta"><b>Bias metode umum sudah diperiksa.</b> Uji {tip("full collinearity", "Full collinearity VIF")} memberi VIF 1,431–2,703 '
                 '(di bawah 3,3), sehingga tidak ada indikasi kuat bahwa bias ini menjadi ancaman serius. Namun data tetap dari satu sumber, '
                 'satu instrumen, dan satu periode, jadi bias pengukuran tidak bisa dikatakan nol.</div>'
                 '<div class="fakta"><b>Data uji coba tidak independen.</b> Karena 40 responden pilot ada di sampel akhir, '
                 'perbandingan kedua kelompok bukan uji invariansi pengukuran.</div>'
                 '<div class="fakta"><b>Perbedaan antar koefisien tidak diuji.</b> Peringkat jalur adalah gambaran, bukan klaim bahwa satu jalur '
                 'berbeda nyata dari yang lain.</div>')


def page_cari(q):
    html('<div class="page-title">Hasil pencarian</div>')
    kunci = q.lower()
    hip = [k for k in HASIL if kunci in k.lower() or kunci in jalur(k).lower() or kunci in ARTI[k].lower()]
    ist = [(k, v) for k, v in GLOSARIUM.items() if kunci in k.lower() or kunci in v.lower()]
    if not hip and not ist:
        st.info(f"Tidak ada hasil untuk “{q}”. Coba kata lain, misalnya “mediasi”, “p-value”, atau “H3”.")
        return
    if hip:
        with st.container(key="card_cari_hip"):
            kartu_judul("Hipotesis", f"{len(hip)} hasil")
            isi = "".join(f'<div class="istilah"><b>{k}: {jalur(k)}</b> {badge(didukung(k))}<span>{ARTI[k]}</span></div>'
                          for k in hip)
            html(f'<div>{isi}</div>')
    if ist:
        with st.container(key="card_cari_ist"):
            kartu_judul("Istilah", f"{len(ist)} hasil")
            isi = "".join(f'<div class="istilah"><b>{escape(k)}</b><span>{escape(v)}</span></div>' for k, v in ist)
            html(f'<div>{isi}</div>')


# =====================================================================
# MAIN
# =====================================================================
if "page" not in st.session_state:
    st.session_state.page = "ringkasan"

st.markdown(CSS, unsafe_allow_html=True)
sidebar()
pencarian = topbar()

HALAMAN = {"ringkasan": page_ringkasan, "peta": page_peta, "uji": page_uji,
           "mediasi": page_mediasi, "kamus": page_kamus, "metode": page_metode}

if pencarian:
    page_cari(pencarian)
else:
    HALAMAN[st.session_state.page]()

st.markdown("<br>", unsafe_allow_html=True)
st.caption(f"{N} responden · PLS-SEM ({ALAT}) · bootstrapping {BOOTSTRAP} subsampel. "
           "Data diambil satu waktu (cross-sectional), jadi 'pengaruh' dibaca sebagai keterkaitan statistik, "
           "bukan bukti sebab-akibat. Produktivitas adalah persepsi mahasiswa.")
