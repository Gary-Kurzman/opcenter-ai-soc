
import os, hashlib, json
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="OpCenter CM3 dashboard", layout="wide")
st.title("OpCenter CM3: analyst dashboard")
st.caption("Retrospective feature experiment, not a deployment or independent test. Identities are masked.")
BUILD = Path(os.environ.get("OPCENTER_ARTIFACTS", str(Path(__file__).parent / "a2_build"))).expanduser()
HOUSE_SCALE = [[0.0, "blue"], [0.33, "yellow"], [0.67, "orange"], [1.0, "red"]]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

version = json.loads((BUILD / "cm3_version.json").read_text())
path = BUILD / "cm3_dashboard.parquet"
assert digest(path) == version["artifacts"][path.name], "CM3 dashboard hash mismatch; rerun A3a"

@st.cache_data
def load(path, expected_hash):
    return pd.read_parquet(path)

lab = load(path, version["artifacts"][path.name])
thr = st.slider("Exploratory score threshold", 0.0, 1.0, 0.5, 0.01)
queue = lab[lab.score >= thr].copy()
c1, c2, c3 = st.columns(3)
c1.metric("alerts above threshold", len(queue))
c2.metric("labeled threats in queue", int(queue.y.fillna(0).sum()))
c3.metric("distinct masked accounts", queue.account.nunique())
fig = go.Figure(go.Scatter(x=queue.x_peer_dev, y=queue.score, mode="markers",
    marker=dict(size=8, color=queue.score, colorscale=HOUSE_SCALE, showscale=True,
                colorbar=dict(title="score (blue = lowest, red = highest)")),
    text=queue.account,
    hovertemplate="account=%{text}<br>peer_dev=%{x:.2f}<br>score=%{y:.3f}<extra></extra>"))
fig.update_layout(xaxis_title="auth peer-group deviation", yaxis_title="detector score", height=460)
st.plotly_chart(fig, use_container_width=True)
st.dataframe(queue[["account", "score", "x_peer_dev", "day"]].sort_values("score", ascending=False).head(30),
             use_container_width=True)
