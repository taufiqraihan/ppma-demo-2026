"""PPMA public presentation using only the checked-in synthetic aggregates."""
import json
from base64 import b64encode
from html import escape
from math import cos, radians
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
.ppma-map-grid {display:grid;grid-template-columns:minmax(0,1.55fr) minmax(245px,1fr);gap:16px}
.ppma-map-grid figure {margin:0}
.ppma-map-canvas {background:radial-gradient(#718a8645 1px,transparent 1px) #e5ebe6;background-size:15px 15px;border:1px solid var(--ppma-line);border-radius:8px;overflow:hidden}
.ppma-map-canvas img {display:block;width:100%;height:auto}
.ppma-map-key {display:flex;align-items:center;flex-wrap:wrap;gap:.3rem;margin:.55rem 0;font-size:12px;color:#47585e}
.ppma-map-key i {width:18px;height:10px;border:1px solid #617d72;border-radius:2px}
.ppma-map-source {font-size:11px;color:#47585e}
.ppma-rank {list-style:none;padding:0;margin:.5rem 0 0}
.ppma-rank li {display:flex;justify-content:space-between;gap:.5rem;border-bottom:1px solid var(--ppma-line);padding:.45rem 0;font-size:13px}
@media (max-width:800px) {.ppma-map-grid {grid-template-columns:minmax(0,1fr)}}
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

@st.cache_data
def district_shapes():
    boundaries = json.loads(Path(__file__).with_name("pringsewu.geojson").read_text(encoding="utf-8"))
    districts = {}
    for feature in boundaries["features"]:
        geometry = feature["geometry"]
        parts = geometry["coordinates"]
        districts[feature["properties"]["district"]] = parts if geometry["type"] == "Polygon" else [
            ring for polygon in parts for ring in polygon
        ]

    points = [point for rings in districts.values() for ring in rings for point in ring]
    west, east = min(p[0] for p in points), max(p[0] for p in points)
    south, north = min(p[1] for p in points), max(p[1] for p in points)
    scale, aspect = 252 / (north - south), cos(radians((north + south) / 2))
    shapes = {}
    for district, rings in districts.items():
        paths, centers = [], []
        for ring in rings:
            points = [(292 + (x - (west + east) / 2) * scale * aspect, 12 + (north - y) * scale)
                      for x, y in ring]
            paths.append("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in points) + "Z")
            pairs = [(a, b, c, d, a*d - c*b) for (a,b), (c,d) in zip(points, points[1:])]
            area = sum(cross for _,_,_,_,cross in pairs)
            if area:
                centers.append((abs(area), sum((a+c)*cross for a,_,c,_,cross in pairs)/(3*area),
                                sum((b+d)*cross for _,b,_,d,cross in pairs)/(3*area)))
        _, x, y = max(centers)
        shapes[district] = "".join(paths), x, y
    return shapes


def synthetic_district_counts(records, districts):
    """Allocate synthetic period totals to nine reporting districts deterministically."""
    counts = dict.fromkeys(districts, 0)
    for row in records:
        month, half = map(int, row["period"].split("-")[1:])
        weights = [3 + (index * 7 + month * (index + 2) + half * 5) % 13
                   for index in range(len(districts))]
        total = row["observations"]
        denominator = sum(weights)
        quotients = [divmod(total * weight, denominator) for weight in weights]
        remaining = total - sum(base for base, _ in quotients)
        winners = set(sorted(range(len(districts)), key=lambda index: -quotients[index][1])[:remaining])
        for index, name in enumerate(districts):
            counts[name] += quotients[index][0] + (index in winners)
    return counts


def district_panel(records):
    shapes = district_shapes()
    counts = synthetic_district_counts(records, list(shapes))
    palette = ("#d4e9da", "#abd3bf", "#80bbaa", "#4b9a8a", "#16695f")
    low, high = min(counts.values()), max(counts.values())
    paths, callouts = [], []
    for name, (path, _, _) in shapes.items():
        value = counts[name]
        shade = palette[min(4, 5 * (value-low) // max(1, high-low))]
        label = escape(f"{name} · {formatted(value)} observasi sintetis")
        paths.append(f'<path d="{path}" fill="{shade}" fill-rule="evenodd" stroke="#375d56" '
                     f'stroke-width=".8"><title>{label}</title></path>')
    for left in (True, False):
        side = sorted([(name,x,y) for name,(_,x,y) in shapes.items() if (x<292)==left], key=lambda p:p[2])
        for index, (name, x, y) in enumerate(side):
            row = 32 + 210 * (index + .5) / len(side)
            tx, elbow, anchor = (131,164,"end") if left else (455,422,"start")
            edge = 136 if left else 450
            callouts.append(f'<g pointer-events="none"><path d="M{x:.1f} {y:.1f} L{elbow} {row:.1f} H{edge}" '
                            f'fill="none" stroke="#47585e" stroke-width=".8"/><circle cx="{x:.1f}" cy="{y:.1f}" r="2" fill="#254942"/>'
                            f'<text x="{tx}" y="{row-2:.1f}" text-anchor="{anchor}" fill="#172a30" font-weight="650">{escape(name)}</text>'
                            f'<text x="{tx}" y="{row+12:.1f}" text-anchor="{anchor}" fill="#47585e">{formatted(counts[name])}</text></g>')
    ranks = "".join(f'<li data-observations="{value}"><span>{escape(name)}</span><strong>{formatted(value)}</strong></li>'
                    for name,value in sorted(counts.items(), key=lambda item: (-item[1], item[0])))
    legend = "".join(f'<i style="background:{shade}" aria-hidden="true"></i>' for shade in palette)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 585 280" font-size="12" '
           'font-family="system-ui,sans-serif">' + "".join(paths) + "".join(callouts) + "</svg>")
    image = b64encode(svg.encode("utf-8")).decode("ascii")
    st.html(f'<div class="ppma-map-grid" id="peta-kecamatan">'
            f'<section class="ppma-panel" aria-labelledby="map-title"><h2 id="map-title">Peta kecamatan pelapor</h2>'
            f'<p>Sebaran observasi sumber sintetis · termasuk karantina</p>'
            f'<figure><div class="ppma-map-canvas"><img src="data:image/svg+xml;base64,{image}" '
            f'alt="Peta sembilan kecamatan Kabupaten Pringsewu"></div>'
            f'<div class="ppma-map-key" aria-label="Skala observasi sintetis">{formatted(low)} {legend} {formatted(high)}</div>'
            f'<figcaption class="ppma-map-source">Batas 2020: BPS / OCHA ROAP '
            f'<a href="https://data.humdata.org/dataset/cod-ab-idn">Indonesia COD-AB v01</a>, '
            f'<a href="https://creativecommons.org/licenses/by/3.0/igo/">CC BY 3.0 IGO</a>. '
            f'Subset Pringsewu diproyeksikan untuk tampilan.</figcaption></figure></section>'
            f'<section class="ppma-panel" aria-labelledby="rank-title"><h2 id="rank-title">Peringkat kecamatan</h2>'
            f'<p>Observasi sumber · distribusi sintetis</p><ol class="ppma-rank">{ranks}</ol></section></div>')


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
      <a href="#peta-kecamatan">Peta kecamatan</a>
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
selected_rows = rows if choice == all_months else [
    row for row in rows if int(row["period"][5:7]) == months.index(choice) + 1
]
selected = summarize(selected_rows)

panel("laporan-sumber", "Analitik laporan sumber",
      f"Cakupan {choice}" if choice == all_months else f"Cakupan {choice} 2026",
      [(labels[key], formatted(selected[key])) for key in source] +
      [("Bulan dengan laporan", str(len(monthly)) if choice == all_months else "1")])

district_panel(selected_rows)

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

