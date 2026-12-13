import os
import streamlit as st
import pandas as pd, numpy as np
from pathlib import Path

st.set_page_config(page_title="OpCenter CM3 Dashboard", layout="wide")
APP_DIR = Path(__file__).resolve().parent
# OPCENTER_DATA wins; otherwise the shipped streams next to AICS3code, as in the notebook.
DATA = Path(os.environ.get("OPCENTER_DATA", APP_DIR.parent.parent / "opcenter" / "out" / "student")).expanduser()

@st.cache_data
def load():
    s = pd.read_parquet(DATA / "siem_alerts.parquet")
    s["day"] = s.timestamp.dt.day
    return s

siem = load()

st.title("OpCenter detection dashboard")

with st.container():
    st.subheader("For the risk manager")
    lab = siem[siem.disposition.notna()]
    st.markdown(
        "This system reviews the alert stream and ranks what an analyst should look at first. "
        "It catches the loud, high-severity intrusions reliably and is weakest on slow, "
        "low-volume activity. Every ranking is a suggestion for a human, not an automated action."
    )
    c1, c2, c3 = st.columns(3)
    c1.metric("Alerts / 30 days", f"{len(siem):,}")
    c2.metric("Labeled true positives", int((lab.disposition == "true_positive").sum()))
    c3.metric("False-positive load", f"{(lab.disposition=='false_positive').mean()*100:.0f}%")

st.divider()

st.subheader("For the analyst")
cats = st.multiselect("Rule category", sorted(siem.rule_category.dropna().unique()))
sev  = st.multiselect("Severity", sorted(siem.severity.dropna().unique()))
view = siem.copy()
if cats: view = view[view.rule_category.isin(cats)]
if sev:  view = view[view.severity.isin(sev)]
st.write(f"{len(view):,} alerts")
st.bar_chart(view.groupby("day").size())
st.dataframe(view[["timestamp","rule_category","severity","asset_criticality",
                   "src_host","src_user","description"]].head(500), use_container_width=True)


st.divider()
st.subheader("Detection overlay")
proj = pd.read_parquet(APP_DIR / "projection.parquet")
days = st.radio("Days", ["test", "train", "all"], horizontal=True)
pv = proj if days == "all" else proj[proj.split == days]
st.caption("Flags on train days are in-sample: the detector was fit on them. Read the test days for honest results.")
pv = pv.assign(status=np.where(pv.flag == 1, "flagged", "not flagged"))
st.scatter_chart(pv.sample(min(20000, len(pv)), random_state=0), x="pc1", y="pc2", color="status")
tp = pv[pv.y == 1]
st.write(f"True positives in view: {len(tp)}, flagged {int(tp.flag.sum())}, missed {int((tp.flag == 0).sum())}")

st.subheader("Entity drill-down")
who = st.selectbox("src_user", sorted(siem.src_user.dropna().unique()))
ent = siem[siem.src_user == who]
st.write(f"{len(ent):,} alerts for this account")
st.dataframe(ent[["timestamp", "rule_category", "severity", "asset_criticality", "src_host"]],
             use_container_width=True)
