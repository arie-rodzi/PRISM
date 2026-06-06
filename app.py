import io
import math
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

APP_NAME = "PRISM"
APP_FULL = "Provincial Ranking and Intelligent Socio-economic Monitoring System"
APP_SUBTITLE = "A CROW-AURA Regional Development Decision Support System"
SAMPLE_PATH = Path(__file__).parent / "data" / "sample_indonesia_master.xlsx"

st.set_page_config(page_title=f"{APP_NAME} | CROW-AURA DSS", page_icon="💎", layout="wide", initial_sidebar_state="collapsed")

CUSTOM_CSS = """
<style>
section[data-testid="stSidebar"] {display:none !important;}
div[data-testid="stSidebarCollapsedControl"] {display:none !important;}
#MainMenu {visibility:hidden;}
footer {visibility:hidden;}
header[data-testid="stHeader"] {background: rgba(255,255,255,0);}
.stApp {
    background:
        radial-gradient(circle at 12% 15%, rgba(245, 158, 11, 0.20), transparent 25%),
        radial-gradient(circle at 85% 5%, rgba(14, 165, 233, 0.20), transparent 25%),
        linear-gradient(135deg, #07111f 0%, #102a43 45%, #17112f 100%);
    color: #f8fafc;
}
.block-container {padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1500px;}
.hero {
    padding: 28px 34px;
    border-radius: 28px;
    background: linear-gradient(135deg, rgba(15, 23, 42, 0.95), rgba(30, 64, 175, 0.60), rgba(245, 158, 11, 0.20));
    border: 1px solid rgba(255,255,255,0.18);
    box-shadow: 0 22px 60px rgba(0,0,0,0.35);
    margin-bottom: 18px;
}
.hero h1 {font-size: 4.4rem; margin: 0; line-height: 0.95; letter-spacing: -0.06em; font-weight: 900;}
.hero h2 {font-size: 1.28rem; margin: 10px 0 0 0; color: #fde68a; font-weight: 700;}
.hero p {font-size: 1.02rem; color: #dbeafe; max-width: 1100px;}
.badge {
    display:inline-block; padding: 8px 13px; border-radius: 999px; margin-right: 8px; margin-top: 10px;
    background: rgba(255,255,255,0.12); border: 1px solid rgba(255,255,255,0.20); color:#fff7ed; font-size:0.86rem;
}
.kpi-card {
    padding: 22px 20px; border-radius: 22px;
    background: linear-gradient(145deg, rgba(255,255,255,0.15), rgba(255,255,255,0.06));
    border: 1px solid rgba(255,255,255,0.16); box-shadow: 0 18px 44px rgba(0,0,0,0.20);
}
.kpi-label {font-size:0.86rem; color:#cbd5e1; text-transform:uppercase; letter-spacing:0.08em;}
.kpi-value {font-size:2.1rem; font-weight:900; color:#ffffff; margin-top:4px;}
.kpi-note {font-size:0.85rem; color:#fde68a; margin-top:6px;}
.card {
    padding: 20px; border-radius: 22px; margin-top: 14px;
    background: rgba(15, 23, 42, 0.66); border: 1px solid rgba(255,255,255,0.12);
    box-shadow: 0 16px 42px rgba(0,0,0,0.20);
}
.section-title {font-size:1.45rem; font-weight:900; color:#fff; margin: 0 0 4px 0;}
.section-subtitle {font-size:0.95rem; color:#bfdbfe; margin-bottom: 12px;}
div[data-testid="stRadio"] > label {display:none;}
div[role="radiogroup"] {gap: 10px; display:flex; flex-wrap: wrap;}
div[role="radiogroup"] label {
    background: rgba(255,255,255,0.10); padding: 10px 16px; border-radius: 999px; border:1px solid rgba(255,255,255,0.16);
}
.stButton button, .stDownloadButton button {
    border-radius: 999px; background: linear-gradient(90deg, #f59e0b, #06b6d4); color: white; border: 0; font-weight: 800;
}
[data-testid="stDataFrame"] {border-radius: 18px; overflow:hidden;}
.stTabs [data-baseweb="tab-list"] {gap: 10px;}
.stTabs [data-baseweb="tab"] {background: rgba(255,255,255,0.08); border-radius: 999px; color: #e5e7eb; padding: 8px 18px;}
.stTabs [aria-selected="true"] {background: linear-gradient(90deg, #f59e0b, #06b6d4) !important; color:white !important;}
label, .stMarkdown, .stText, p, div {color: inherit;}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

PROVINCE_COORDS = {
    "Aceh": (4.695, 96.749), "Sumatera Utara": (2.115, 99.545), "Sumatera Barat": (-0.739, 100.800),
    "Riau": (0.294, 101.706), "Jambi": (-1.610, 103.613), "Sumatera Selatan": (-3.319, 103.914),
    "Bengkulu": (-3.800, 102.260), "Lampung": (-4.558, 105.406), "Kepulauan Bangka Belitung": (-2.741, 106.440),
    "Kepulauan Riau": (3.945, 108.142), "DKI Jakarta": (-6.208, 106.845), "Jawa Barat": (-6.914, 107.609),
    "Jawa Tengah": (-7.151, 110.140), "DI Yogyakarta": (-7.875, 110.426), "Jawa Timur": (-7.536, 112.238),
    "Banten": (-6.405, 106.064), "Bali": (-8.340, 115.092), "Nusa Tenggara Barat": (-8.652, 117.361),
    "Nusa Tenggara Timur": (-8.657, 121.079), "Kalimantan Barat": (-0.278, 111.475), "Kalimantan Tengah": (-1.682, 113.382),
    "Kalimantan Selatan": (-3.092, 115.283), "Kalimantan Timur": (0.538, 116.419), "Kalimantan Utara": (3.073, 116.041),
    "Sulawesi Utara": (1.493, 124.842), "Sulawesi Tengah": (-1.430, 121.445), "Sulawesi Selatan": (-3.668, 119.974),
    "Sulawesi Tenggara": (-4.145, 122.174), "Gorontalo": (0.699, 122.446), "Sulawesi Barat": (-2.844, 119.232),
    "Maluku": (-3.239, 130.145), "Maluku Utara": (1.570, 127.808), "Papua Barat": (-1.337, 133.174),
    "Papua Barat Daya": (-0.876, 131.256), "Papua": (-4.269, 138.080), "Papua Selatan": (-7.700, 139.800),
    "Papua Tengah": (-3.700, 136.700), "Papua Pegunungan": (-4.000, 139.500)
}

NAME_FIX = {
    "Dki Jakarta": "DKI Jakarta", "DKI JAKARTA": "DKI Jakarta", "Di Yogyakarta": "DI Yogyakarta",
    "DI YOGYAKARTA": "DI Yogyakarta", "Kep. Bangka Belitung": "Kepulauan Bangka Belitung",
    "Kep. Riau": "Kepulauan Riau"
}

COST_HINTS = ["poor", "poverty", "gini", "unemployment", "kemiskinan", "pengangguran", "inequality", "ratio"]
BENEFIT_HINTS = ["literacy", "development", "school", "university", "population", "density", "growth", "ipm", "education"]


def clean_province_name(x):
    if pd.isna(x):
        return np.nan
    s = str(x).strip()
    if not s or s.lower() == "nan":
        return np.nan
    if s in NAME_FIX:
        return NAME_FIX[s]
    s = " ".join(w.capitalize() for w in s.split())
    return NAME_FIX.get(s, s)


def find_province_column(df):
    candidates = [c for c in df.columns if str(c).strip().lower() in ["province", "provinsi", "38 province"]]
    if candidates:
        return candidates[0]
    for c in df.columns:
        low = str(c).lower()
        if "prov" in low or "province" in low:
            return c
    return df.columns[0]


def read_uploaded_excel(uploaded_file):
    excel = pd.ExcelFile(uploaded_file)
    sheets = excel.sheet_names
    # Prefer first sheet if already a master table.
    for sheet in sheets:
        df = pd.read_excel(uploaded_file, sheet_name=sheet)
        if len(df.columns) >= 3:
            pcol = find_province_column(df)
            numeric_cols = [c for c in df.columns if c != pcol and pd.to_numeric(df[c], errors="coerce").notna().sum() >= 5]
            if len(numeric_cols) >= 3:
                out = df[[pcol] + numeric_cols].copy()
                out = out.rename(columns={pcol: "Province"})
                out["Province"] = out["Province"].apply(clean_province_name)
                out = out.dropna(subset=["Province"])
                for c in numeric_cols:
                    out[c] = pd.to_numeric(out[c], errors="coerce")
                if out[numeric_cols].notna().sum().sum() > 0:
                    out = out.drop_duplicates("Province")
                    return out
    # Fallback: merge multiple sheets with province-like first column.
    master = None
    for sheet in sheets:
        raw = pd.read_excel(uploaded_file, sheet_name=sheet, header=None)
        if raw.shape[1] < 2:
            continue
        start = None
        for idx in range(min(8, len(raw))):
            col0_vals = raw.iloc[idx:, 0].dropna().astype(str).str.strip()
            if col0_vals.str.len().gt(2).sum() >= 10:
                start = idx
                break
        if start is None:
            continue
        temp = raw.iloc[start:].copy()
        temp = temp.dropna(how="all")
        temp.columns = [f"{sheet}_col{j}" for j in range(temp.shape[1])]
        temp = temp.rename(columns={temp.columns[0]: "Province"})
        temp["Province"] = temp["Province"].apply(clean_province_name)
        numeric_cols = []
        for c in temp.columns[1:]:
            temp[c] = pd.to_numeric(temp[c], errors="coerce")
            if temp[c].notna().sum() >= 5:
                numeric_cols.append(c)
        if not numeric_cols:
            continue
        use = temp[["Province"] + numeric_cols].dropna(subset=["Province"]).drop_duplicates("Province")
        if master is None:
            master = use
        else:
            master = master.merge(use, on="Province", how="outer")
    if master is not None and master.shape[1] >= 3:
        return master
    raise ValueError("Unable to detect a valid province-level data table. Please upload a sheet with Province/Provinsi column and numeric indicators.")


def load_sample_data():
    return pd.read_excel(SAMPLE_PATH)


def auto_criteria(df):
    pcol = find_province_column(df)
    numeric_cols = []
    for c in df.columns:
        if c == pcol:
            continue
        series = pd.to_numeric(df[c], errors="coerce")
        if series.notna().sum() >= max(3, int(0.4 * len(df))):
            numeric_cols.append(c)
    return pcol, numeric_cols


def default_cost_criteria(criteria):
    return [c for c in criteria if any(h in str(c).lower() for h in COST_HINTS)]


def normalize_matrix(X, types):
    X = X.astype(float).copy()
    R = pd.DataFrame(index=X.index, columns=X.columns, dtype=float)
    eps = 1e-12
    for c in X.columns:
        col = X[c].astype(float)
        if types[c] == "Cost":
            mn = col.min()
            R[c] = mn / col.replace(0, eps)
        else:
            mx = col.max()
            R[c] = col / (mx if abs(mx) > eps else eps)
    return R.clip(lower=eps)


def merec_weights(R):
    eps = 1e-12
    R = R.clip(lower=eps)
    n = R.shape[1]
    S = np.log(1 + (np.abs(np.log(R)).sum(axis=1) / n))
    effects = []
    for c in R.columns:
        R_removed = R.drop(columns=[c])
        nr = max(1, R_removed.shape[1])
        S_removed = np.log(1 + (np.abs(np.log(R_removed)).sum(axis=1) / nr))
        effects.append(np.abs(S - S_removed).sum())
    effects = np.array(effects, dtype=float)
    if effects.sum() == 0:
        return pd.Series(np.ones(n) / n, index=R.columns)
    return pd.Series(effects / effects.sum(), index=R.columns)


def entropy_weights(R):
    eps = 1e-12
    R = R.clip(lower=eps)
    P = R.div(R.sum(axis=0), axis=1).clip(lower=eps)
    m = R.shape[0]
    e = -(P * np.log(P)).sum(axis=0) / np.log(m)
    d = 1 - e
    if d.sum() == 0:
        return pd.Series(np.ones(R.shape[1]) / R.shape[1], index=R.columns)
    return d / d.sum()


def critic_weights(R):
    corr = R.corr().fillna(0)
    std = R.std(axis=0).fillna(0)
    C = std * (1 - corr).sum(axis=1)
    if C.sum() == 0:
        return pd.Series(np.ones(R.shape[1]) / R.shape[1], index=R.columns)
    return C / C.sum()


def crow_weights(w_m, w_e, w_c):
    weights = pd.concat([w_m, w_e, w_c], axis=1)
    weights.columns = ["MEREC", "Entropy", "CRITIC"]
    CS = np.power(weights.prod(axis=1), 1 / 3)
    mean = weights.mean(axis=1)
    D = np.sqrt(((weights.sub(mean, axis=0)) ** 2).sum(axis=1) / 3)
    RP = np.exp(-D)
    S = CS * RP
    W = S / S.sum()
    out = weights.copy()
    out["Consensus Score"] = CS
    out["Disagreement"] = D
    out["Robustness Penalty"] = RP
    out["CROW"] = W
    return out


def aura_rank(df, province_col, criteria, types, weights, alpha=0.5, p=2.0):
    X = df.set_index(province_col)[criteria].apply(pd.to_numeric, errors="coerce")
    X = X.fillna(X.median(numeric_only=True))
    Psi = pd.DataFrame(index=X.index, columns=criteria, dtype=float)
    for c in criteria:
        col = X[c]
        h = col.max() - col.min()
        h = h if abs(h) > 1e-12 else 1.0
        # AURA reference k_j. For benefit use max, for cost use min.
        k = col.min() if types[c] == "Cost" else col.max()
        Psi[c] = 1 - (np.abs(col - k) / h)
    Psi = Psi.clip(lower=0)
    V = Psi.mul(weights[criteria], axis=1)
    S_plus = V.max(axis=0)
    S_minus = V.min(axis=0)
    S_avg = V.mean(axis=0)

    def dist(S):
        return np.power(np.power(np.abs(V - S), p).sum(axis=1), 1 / p)

    d_plus = dist(S_plus)
    d_minus = dist(S_minus)
    d_avg = dist(S_avg)
    sigma_plus = d_plus.max() - d_plus.min()
    sigma_minus = d_minus.max() - d_minus.min()
    sigma_avg = d_avg.max() - d_avg.min()
    D_plus = d_plus + sigma_plus * (d_plus ** 2)
    D_minus = d_minus + sigma_minus * (d_minus ** 2)
    D_avg = d_avg + sigma_avg * (d_avg ** 2)
    dR = (alpha * (D_plus - D_minus) + (1 - alpha) * D_avg) / 2
    result = pd.DataFrame({
        "Province": V.index,
        "AURA Score dR": dR.values,
        "D(PIS)": D_plus.values,
        "D(NIS)": D_minus.values,
        "D(AS)": D_avg.values,
    }).sort_values("AURA Score dR", ascending=True).reset_index(drop=True)
    result["Rank"] = np.arange(1, len(result) + 1)
    # Intuitive performance index: higher is better.
    mn, mx = result["AURA Score dR"].min(), result["AURA Score dR"].max()
    result["Performance Index"] = 100 * (1 - ((result["AURA Score dR"] - mn) / (mx - mn if mx != mn else 1)))
    result["Class"] = pd.qcut(result["Performance Index"], q=4, labels=["Critical", "Watch", "Emerging", "Leading"], duplicates="drop")
    # qcut labels low to high, but index high is better, qcut assigns ascending; okay.
    return result, Psi, V


def intervention_text(row, original_df, province_col, criteria, types):
    province = row["Province"]
    cls = row.get("Class", "")
    data = original_df[original_df[province_col].astype(str) == str(province)]
    if data.empty:
        return "Review data availability and conduct a focused provincial diagnostic."
    s = data.iloc[0]
    recs = []
    for c in criteria:
        val = pd.to_numeric(s[c], errors="coerce")
        if pd.isna(val):
            continue
        col = pd.to_numeric(original_df[c], errors="coerce")
        q25, q75 = col.quantile(0.25), col.quantile(0.75)
        low = str(c).lower()
        if types[c] == "Cost" and val >= q75:
            if "poor" in low or "poverty" in low:
                recs.append("targeted poverty reduction, social assistance precision and livelihood upgrading")
            elif "unemployment" in low:
                recs.append("employment creation, TVET linkage and youth labour-market activation")
            elif "gini" in low or "inequality" in low:
                recs.append("inclusive income distribution, rural-urban opportunity balancing and MSME support")
            else:
                recs.append(f"reduce high-risk indicator: {c}")
        elif types[c] == "Benefit" and val <= q25:
            if "literacy" in low or "school" in low or "education" in low or "university" in low:
                recs.append("education access, literacy infrastructure and learning-resource investment")
            elif "growth" in low or "population" in low:
                recs.append("balanced demographic planning and public-service capacity enhancement")
            else:
                recs.append(f"strengthen low-performing indicator: {c}")
    if not recs:
        if str(cls) == "Leading":
            return "Maintain performance through innovation-led growth, data-driven monitoring and replication of best practices."
        return "Continue integrated monitoring and conduct indicator-level review to identify targeted improvement areas."
    return "; ".join(dict.fromkeys(recs)).capitalize() + "."


def download_excel(results, weights_table, interventions):
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        results.to_excel(writer, sheet_name="AURA Ranking", index=False)
        weights_table.to_excel(writer, sheet_name="Weights")
        interventions.to_excel(writer, sheet_name="Interventions", index=False)
    return buffer.getvalue()


def kpi(label, value, note=""):
    st.markdown(f"""
    <div class='kpi-card'>
      <div class='kpi-label'>{label}</div>
      <div class='kpi-value'>{value}</div>
      <div class='kpi-note'>{note}</div>
    </div>
    """, unsafe_allow_html=True)


def plotly_layout(fig, height=450):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E5E7EB", family="Arial"),
        margin=dict(l=20, r=20, t=60, b=20),
        legend=dict(bgcolor="rgba(0,0,0,0)")
    )
    return fig


st.markdown(f"""
<div class='hero'>
  <h1>{APP_NAME}</h1>
  <h2>{APP_FULL}</h2>
  <p>{APP_SUBTITLE}. Upload Indonesian provincial socio-economic data and generate CROW-AURA ranking, spatial mapping, classification and intervention recommendations.</p>
  <span class='badge'>No-sidebar premium interface</span>
  <span class='badge'>Excel → CROW → AURA → Policy Insight</span>
  <span class='badge'>Regional Development DSS</span>
</div>
""", unsafe_allow_html=True)

page = st.radio("Navigation", ["Data", "Weights", "Ranking", "Map", "Intervention", "Download"], horizontal=True)

# Data loading controls in an elegant top panel.
with st.container():
    st.markdown("<div class='card'><div class='section-title'>Data Control Centre</div><div class='section-subtitle'>Upload an Excel file or use the built-in Indonesian provincial sample dataset.</div>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1.5, 1, 1])
    with c1:
        uploaded = st.file_uploader("Upload Excel dataset", type=["xlsx", "xls"])
    with c2:
        alpha = st.slider("AURA balance parameter α", 0.0, 1.0, 0.5, 0.05)
    with c3:
        p_value = st.slider("AURA distance parameter p", 1.0, 4.0, 2.0, 0.5)
    st.markdown("</div>", unsafe_allow_html=True)

try:
    if uploaded is not None:
        raw_df = read_uploaded_excel(uploaded)
        data_source = "Uploaded Excel dataset"
    else:
        raw_df = load_sample_data()
        data_source = "Built-in sample dataset"
except Exception as exc:
    st.error(f"Data loading error: {exc}")
    st.stop()

province_col, numeric_cols = auto_criteria(raw_df)
raw_df = raw_df.dropna(subset=[province_col]).copy()
for c in numeric_cols:
    raw_df[c] = pd.to_numeric(raw_df[c], errors="coerce")
raw_df[numeric_cols] = raw_df[numeric_cols].fillna(raw_df[numeric_cols].median(numeric_only=True))

with st.expander("Criteria configuration", expanded=False):
    province_col = st.selectbox("Province column", raw_df.columns.tolist(), index=raw_df.columns.tolist().index(province_col))
    criteria = st.multiselect("Evaluation criteria", numeric_cols, default=numeric_cols[: min(12, len(numeric_cols))])
    cost_defaults = [c for c in default_cost_criteria(criteria) if c in criteria]
    cost_criteria = st.multiselect("Cost criteria", criteria, default=cost_defaults)

if not criteria:
    st.warning("Please select at least one numeric criterion.")
    st.stop()

types = {c: ("Cost" if c in cost_criteria else "Benefit") for c in criteria}
X = raw_df[[province_col] + criteria].copy()
R = normalize_matrix(X[criteria], types)
w_m = merec_weights(R)
w_e = entropy_weights(R)
w_c = critic_weights(R)
weights_table = crow_weights(w_m, w_e, w_c)
wcrow = weights_table["CROW"]
ranking, psi, weighted = aura_rank(X, province_col, criteria, types, wcrow, alpha=alpha, p=p_value)
interventions = ranking[["Rank", "Province", "Class", "Performance Index", "AURA Score dR"]].copy()
interventions["Recommended Intervention"] = interventions.apply(lambda r: intervention_text(r, X, province_col, criteria, types), axis=1)

coords_df = ranking.copy()
coords_df["lat"] = coords_df["Province"].map(lambda p: PROVINCE_COORDS.get(str(p), (np.nan, np.nan))[0])
coords_df["lon"] = coords_df["Province"].map(lambda p: PROVINCE_COORDS.get(str(p), (np.nan, np.nan))[1])

if page == "Data":
    a, b, c, d = st.columns(4)
    with a: kpi("Data Source", data_source, "Excel-ready")
    with b: kpi("Provinces", f"{X.shape[0]}", "Alternatives")
    with c: kpi("Criteria", f"{len(criteria)}", "Indicators")
    with d: kpi("System", APP_NAME, "CROW-AURA DSS")
    st.markdown("<div class='card'><div class='section-title'>Uploaded / Sample Dataset</div><div class='section-subtitle'>Review the decision matrix before running policy interpretation.</div>", unsafe_allow_html=True)
    st.dataframe(X, use_container_width=True, height=460)
    st.markdown("</div>", unsafe_allow_html=True)

elif page == "Weights":
    st.markdown("<div class='card'><div class='section-title'>Objective Weight Analysis</div><div class='section-subtitle'>MEREC, Entropy and CRITIC are integrated through the proposed CROW framework.</div>", unsafe_allow_html=True)
    show = weights_table.sort_values("CROW", ascending=False)
    st.dataframe(show.style.format("{:.4f}"), use_container_width=True, height=420)
    fig = px.bar(show.reset_index().rename(columns={"index": "Criterion"}), x="Criterion", y=["MEREC", "Entropy", "CRITIC", "CROW"], barmode="group", title="Weight Comparison by Criterion")
    fig.update_xaxes(tickangle=45)
    st.plotly_chart(plotly_layout(fig, 520), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

elif page == "Ranking":
    a, b, c = st.columns(3)
    top = ranking.iloc[0]
    low = ranking.iloc[-1]
    with a: kpi("Top Province", top["Province"], f"Index {top['Performance Index']:.1f}")
    with b: kpi("Lowest Province", low["Province"], f"Index {low['Performance Index']:.1f}")
    with c: kpi("AURA α / p", f"{alpha:.2f} / {p_value:.1f}", "Sensitivity-ready")
    st.markdown("<div class='card'><div class='section-title'>AURA Provincial Ranking</div><div class='section-subtitle'>Lower dR indicates better AURA rank; higher Performance Index improves policy communication.</div>", unsafe_allow_html=True)
    st.dataframe(ranking.style.format({"AURA Score dR":"{:.5f}", "Performance Index":"{:.2f}", "D(PIS)":"{:.5f}", "D(NIS)":"{:.5f}", "D(AS)":"{:.5f}"}), use_container_width=True, height=500)
    top15 = ranking.head(15).sort_values("Performance Index")
    fig = px.bar(top15, x="Performance Index", y="Province", orientation="h", color="Performance Index", title="Top 15 Provincial Development Performance")
    st.plotly_chart(plotly_layout(fig, 520), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

elif page == "Map":
    st.markdown("<div class='card'><div class='section-title'>Spatial Development Intelligence</div><div class='section-subtitle'>Interactive map highlights geographical patterns of provincial development performance.</div>", unsafe_allow_html=True)
    map_df = coords_df.dropna(subset=["lat", "lon"])
    if not map_df.empty:
        fig = px.scatter_mapbox(map_df, lat="lat", lon="lon", size="Performance Index", color="Class", hover_name="Province", hover_data={"Rank": True, "Performance Index": ":.2f", "AURA Score dR": ":.5f", "lat": False, "lon": False}, zoom=3.1, height=620, title="PRISM Spatial Map of Indonesian Provincial Development")
        fig.update_layout(mapbox_style="open-street-map")
        st.plotly_chart(plotly_layout(fig, 650), use_container_width=True)
    else:
        st.warning("Province coordinates are unavailable for the uploaded province names. Ranking charts are still available.")
    class_counts = ranking["Class"].value_counts().reset_index()
    class_counts.columns = ["Class", "Count"]
    fig2 = px.pie(class_counts, names="Class", values="Count", hole=0.45, title="Development Class Distribution")
    st.plotly_chart(plotly_layout(fig2, 420), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

elif page == "Intervention":
    st.markdown("<div class='card'><div class='section-title'>Policy Intervention Intelligence</div><div class='section-subtitle'>PRISM translates ranking outcomes and indicator weaknesses into targeted intervention recommendations.</div>", unsafe_allow_html=True)
    st.dataframe(interventions.style.format({"Performance Index":"{:.2f}", "AURA Score dR":"{:.5f}"}), use_container_width=True, height=560)
    selected = st.selectbox("View province profile", interventions["Province"].tolist())
    row = interventions[interventions["Province"] == selected].iloc[0]
    st.markdown(f"""
    <div class='kpi-card'>
    <div class='kpi-label'>Province Intervention Profile</div>
    <div class='kpi-value'>{selected}</div>
    <div class='kpi-note'>Rank {int(row['Rank'])} | Class {row['Class']} | Performance Index {row['Performance Index']:.2f}</div>
    <p style='margin-top:14px; color:#e0f2fe;'>{row['Recommended Intervention']}</p>
    </div>
    """, unsafe_allow_html=True)
    province_values = X[X[province_col].astype(str) == str(selected)][criteria].T.reset_index()
    province_values.columns = ["Criterion", "Value"]
    fig = px.bar(province_values, x="Criterion", y="Value", title=f"Indicator Profile: {selected}")
    fig.update_xaxes(tickangle=45)
    st.plotly_chart(plotly_layout(fig, 480), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

elif page == "Download":
    st.markdown("<div class='card'><div class='section-title'>Export Centre</div><div class='section-subtitle'>Download processed outputs for paper tables, appendix, policy memo or reporting.</div>", unsafe_allow_html=True)
    excel_bytes = download_excel(ranking, weights_table, interventions)
    st.download_button("Download PRISM analytical results (.xlsx)", data=excel_bytes, file_name="PRISM_CROW_AURA_Results.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    csv_bytes = ranking.to_csv(index=False).encode("utf-8")
    st.download_button("Download ranking table (.csv)", data=csv_bytes, file_name="PRISM_AURA_Ranking.csv", mime="text/csv")
    st.markdown("### Suggested paper tables")
    st.markdown("- Table 1: Evaluation criteria and data description\n- Table 2: Weight comparison of MEREC, Entropy, CRITIC and CROW\n- Table 3: AURA provincial ranking results\n- Table 4: Development classification and intervention summary")
    st.markdown("</div>", unsafe_allow_html=True)
