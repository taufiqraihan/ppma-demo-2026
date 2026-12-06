"""PPMA public presentation using only the checked-in synthetic aggregates."""
import json
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="PPMA · Mobilitas Pringsewu", layout="wide")

st.html("""
<style>
:root {color-scheme:light;--ppma-bg:#f4f5f2;--ppma-ink:#172a30;--ppma-line:#d8dedc;--ppma-rail:#182a31;--ppma-accent:#006960;--ppma-soft:#dcefe7}
[data-testid="stAppViewContainer"],[data-testid="stHeader"] {background:var(--ppma-bg);color:var(--ppma-ink)}
[data-testid="stMainBlockContainer"] {max-width:1440px;padding:3.5rem 2rem 2rem}
[data-testid="stSidebar"] {background:var(--ppma-rail);width:222px}
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {color:#f2f8f4}
[data-testid="stSidebar"] button {color:#fff}
.ppma-brand {font-size:27px;font-weight:750;letter-spacing:-.04em;color:#fff}
.ppma-brand span {color:#89dfc1;padding-right:.35rem}
.ppma-rail-label {color:#bed1d2;font-size:13px;margin:.1rem 0 1.25rem}
.ppma-nav a {display:block;padding:.55rem .65rem;margin:.2rem 0;border-radius:6px;text-decoration:none;color:#e4efef;font-size:14px}
.ppma-nav a:first-child {background:#314a4d;box-shadow:inset 3px 0 #89dfc1;color:#fff}
.ppma-nav a:hover,.ppma-nav a:focus-visible {background:#314a4d;color:#fff}
.ppma-crumb {display:flex;align-items:center;justify-content:space-between;gap:.65rem;flex-wrap:wrap;border-bottom:1px solid var(--ppma-line);padding-bottom:.8rem;color:#47585e;font-size:13px}
.ppma-chip {display:inline-block;padding:.2rem .65rem;border-radius:50px;background:var(--ppma-soft);color:#00564f;font-weight:650}
.ppma-hero h1 {font-size:clamp(30px,3vw,47px);line-height:1.1;letter-spacing:-.045em;color:var(--ppma-ink);margin:.85rem 0 .2rem;padding:0}
.ppma-hero p,.ppma-panel p,.ppma-note {color:#47585e;font-size:13px;margin:.22rem 0 .7rem}
.ppma-panel {background:#fff;border:1px solid var(--ppma-line);border-radius:12px;padding:1rem;color:var(--ppma-ink)}
.ppma-panel h2 {margin:0;padding:0;color:var(--ppma-ink);font-size:20px;letter-spacing:-.015em}
.ppma-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin:0;border:1px solid var(--ppma-line);border-radius:9px;overflow:hidden}
.ppma-kpi {padding:.85rem .8rem;border-right:1px solid var(--ppma-line);background:#fff;min-width:0}
.ppma-kpi:last-child {border-right:0}
.ppma-kpi:first-child {background:var(--ppma-rail);color:#f2f8f4}
.ppma-kpi dt {font-size:12px;font-weight:650}
.ppma-kpi dd {margin:.25rem 0 0;font-size:clamp(21px,2.35vw,34px);font-weight:750;font-variant-numeric:tabular-nums;letter-spacing:-.035em}
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {background:#fff;border-color:var(--ppma-line);border-radius:12px}
[data-testid="stMain"] h2 {color:var(--ppma-ink);font-size:20px}
.ppma-table {overflow:auto;max-width:100%}
.ppma-table table {width:100%;border-collapse:collapse;font-size:13px;color:var(--ppma-ink)}
.ppma-table th,.ppma-table td {white-space:nowrap;text-align:right;padding:.55rem .7rem;border-bottom:1px solid var(--ppma-line)}
.ppma-table th:first-child {text-align:left}
.ppma-table thead {background:#edf3ef}
.ppma-table tbody tr:nth-child(even) {background:#f7f9f6}
.ppma-table:focus-visible,.ppma-nav a:focus-visible {outline:2px solid var(--ppma-accent);outline-offset:2px}
@media (max-width:760px) {
 [data-testid="stMainBlockContainer"] {padding:3.25rem .85rem 1.25rem}
 .ppma-grid {grid-template-columns:repeat(2,minmax(0,1fr))}
 .ppma-kpi:nth-child(-n+2) {border-bottom:1px solid var(--ppma-line)}
 .ppma-kpi:nth-child(2n) {border-right:0}
}
</style>
""")

months = ("Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
          "September", "Oktober", "November")
all_months = "Januari–November 2026"
source = ("observations", "quarantine", "events")
mobility = ("inbound", "outbound", "internal", "gross", "net")
labels = dict(observations="Observasi sumber", quarantine="Dalam karantina",
              events="Kejadian tervalidasi", inbound="Pindah datang", outbound="Pindah keluar",
              internal="Mobilitas internal", gross="Migrasi bruto", net="Migrasi neto")

snapshot = json.loads(Path(__file__).with_name("snapshot.json").read_text(encoding="utf-8"))
if snapshot["dataset"] != "synthetic":
    st.error("Demo ini memerlukan snapshot sintetis.")
    st.stop()

def summarize(records):
    totals = {key: 0 for key in labels}
    for row in records:
        for key in ("observations", "quarantine"):
            totals[key] += row[key]
        for key in ("events", *mobility):
            totals[key] += row["mobility"][key]
    return totals

def formatted(value):
    return f"{value:,}".replace(",", ".")

def panel(anchor, title, note, items):
    cards = "".join(
        f'<div class="ppma-kpi"><dt>{label}</dt><dd>{value}</dd></div>'
        for label, value in items
    )
    st.html(f'<section class="ppma-panel" id="{anchor}" aria-labelledby="{anchor}-title">'
            f'<h2 id="{anchor}-title">{title}</h2><p>{note}</p><dl class="ppma-grid">{cards}</dl></section>')

rows = snapshot["periods"]
monthly = {
    month: summarize([row for row in rows if int(row["period"][5:7]) == index])
    for index, month in enumerate(months, 1)
}
with st.sidebar:
    st.html("""
    <div class="ppma-brand"><span aria-hidden="true">⌁</span>PPMA</div>
    <p class="ppma-rail-label">Kabupaten Pringsewu</p>
    <nav class="ppma-nav" aria-label="Bagian laporan">
      <a href="#ringkasan">Ringkasan mobilitas</a>
      <a href="#tren-observasi-sumber">Tren observasi</a>
      <a href="#kejadian-tervalidasi">Kejadian tervalidasi</a>
      <a href="#histori-laporan-bulanan">Histori laporan</a>
    </nav>
    """)

st.html("""
<div class="ppma-crumb"><span>Pringsewu / Ikhtisar</span><strong class="ppma-chip">Data sintetis</strong></div>
<section class="ppma-hero" id="ringkasan">
  <h1>Ringkasan mobilitas</h1>
  <p>Analitik laporan sumber Kabupaten Pringsewu · Demo baca saja</p>
</section>
""")
choice = st.selectbox("Cakupan laporan", (all_months, *months))
selected = summarize(rows) if choice == all_months else monthly[choice]

panel("laporan-sumber", "Analitik laporan sumber",
      f"Cakupan {choice}" if choice == all_months else f"Cakupan {choice} 2026",
      [(labels[key], formatted(selected[key])) for key in source] +
      [("Bulan dengan laporan", str(len(monthly)) if choice == all_months else "1")])

with st.container(border=True):
    st.subheader("Tren observasi sumber", anchor="tren-observasi-sumber")
    st.caption("Januari–November 2026 · Jumlah observasi per bulan")
    trend = [{"Bulan": f"{index:02} {month[:3]}", "Observasi": monthly[month]["observations"]}
             for index, month in enumerate(months, 1)]
    st.bar_chart(trend, x="Bulan", y="Observasi", color="#006960", height=245)

panel("kejadian-tervalidasi", "Kejadian tervalidasi",
      "Analisis lanjutan dari skenario rute sintetis",
      [(labels[key], formatted(selected[key])) for key in ("events", "inbound", "outbound", "internal")])
panel("kpi-migrasi", "Indikator migrasi", "Neto dihitung dari pindah datang dikurangi pindah keluar",
      [(labels[key], formatted(selected[key])) for key in ("gross", "net")])

with st.container(border=True):
    st.subheader("Histori laporan bulanan", anchor="histori-laporan-bulanan")
    history = "".join(
        f'<tr><th scope="row">{month}</th>'
        + "".join(f"<td>{formatted(values[key])}</td>" for key in source)
        + "</tr>"
        for month, values in monthly.items()
    )
    st.html('<div class="ppma-table" role="region" aria-label="Histori laporan bulanan" tabindex="0">'
            '<table><thead><tr><th scope="col">Bulan</th><th scope="col">Observasi</th>'
            '<th scope="col">Karantina</th><th scope="col">Kejadian tervalidasi</th></tr></thead>'
            f'<tbody>{history}</tbody></table></div>')
    st.caption("Versi snapshot " + snapshot["version"][:12])

