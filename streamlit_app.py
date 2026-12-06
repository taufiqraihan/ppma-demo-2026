import json
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="PPMA 2.0 | Demo 2026", layout="wide")
st.title("Mobilitas Pringsewu")
st.caption("PPMA 2.0 · Demo baca saja · Data sintetis · Januari–November 2026")
months = ("Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
          "September", "Oktober", "November")
snapshot = json.loads(Path(__file__).with_name("snapshot.json").read_text(encoding="utf-8"))
rows = snapshot["periods"]
labels = {"observations": "Observasi sumber", "quarantine": "Dalam karantina",
          "events": "Kejadian tervalidasi", "inbound": "Pindah datang", "outbound": "Pindah keluar",
          "internal": "Mobilitas internal", "gross": "Migrasi bruto", "net": "Migrasi neto"}

def summarize(records):
    return {key: sum(row.get(key, row["mobility"].get(key, 0)) for row in records)
            for key in labels}

monthly = {name: summarize([row for row in rows if int(row["period"][5:7]) == index])
           for index, name in enumerate(months, 1)}
all_months = "Januari–November"
choice = st.selectbox("Cakupan laporan", (all_months, *months))
summary = summarize(rows) if choice == all_months else monthly[choice]
metrics = list(labels.items())
for offset in (0, 4):
    for col, (key, label) in zip(st.columns(4), metrics[offset:offset+4]):
        col.metric(label, f"{summary[key]:,}".replace(",", "."))

st.subheader("Tren observasi per bulan")
st.bar_chart([{"Bulan": f"{index:02} {month}", "Observasi": values["observations"]}
              for index, (month, values) in enumerate(monthly.items(), 1)], x="Bulan", y="Observasi")
st.subheader("Histori ringkasan bulanan")
st.table([dict(Bulan=month, **{labels[k]: values[k] for k in labels}) for month, values in monthly.items()])
st.caption("Versi snapshot " + snapshot["version"][:12])
