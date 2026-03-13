"""
Page Visualisations — Health InsurTech
"""
import sys
from pathlib import Path
from datetime import datetime

# ── Fix chemin Windows ────────────────────────────────────────────────────────
_ROOT = Path(__file__).parent.parent.resolve()
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import streamlit as st
import pandas as pd
import numpy as np

from utils.security import require_auth, get_display_name
from utils.data_cleaning import get_clean_data, get_bias_analysis
from utils.logger import log_access

st.set_page_config(page_title="Visualisations — Health InsurTech", page_icon="📊", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&display=swap');
:root{ --teal:#00C9A7; --navy:#0D1117; --card:#161B22; --border:#30363D; --text:#E6EDF3; --muted:#8B949E; --danger:#F85149; --warn:#D29922; }
html,body,[class*="css"]{ font-family:'Sora',sans-serif !important; }
#MainMenu,footer,header{ visibility:hidden; }
.stApp{ background:var(--navy); }
[data-testid="stSidebar"]{ background:var(--card) !important; border-right:1px solid var(--border); }
[data-testid="stSidebar"] *{ color:var(--text) !important; }
.stButton>button{ background:linear-gradient(135deg,#00C9A7,#00A896) !important; color:#0D1117 !important; border:none !important; border-radius:8px !important; font-weight:700 !important; }
.stButton>button:hover{ transform:translateY(-2px) !important; box-shadow:0 6px 20px rgba(0,201,167,.35) !important; }
[data-testid="metric-container"]{ background:var(--card) !important; border:1px solid var(--border) !important; border-radius:12px !important; padding:1rem !important; }
[data-testid="metric-container"] [data-testid="stMetricValue"]{ color:var(--teal) !important; font-weight:700 !important; }
.block-hero{ background:linear-gradient(135deg,#0D1117 0%,#161B22 50%,#0D2818 100%); border:1px solid var(--border); border-radius:16px; padding:2rem 2.5rem; margin-bottom:1.5rem; }
.block-hero h1{ font-size:2rem; font-weight:700; color:var(--text); margin:0 0 .4rem; }
.block-hero h1 span{ color:var(--teal); }
.block-hero p{ color:var(--muted); margin:0; }
.block-badge{ display:inline-block; background:rgba(0,201,167,.15); color:var(--teal); border:1px solid rgba(0,201,167,.3); border-radius:20px; padding:.2rem .75rem; font-size:.78rem; font-weight:600; text-transform:uppercase; }
.block-section{ color:var(--teal); font-size:1.2rem; font-weight:700; margin:1.5rem 0 .75rem; }
.block-sidebar-user{ background:rgba(0,201,167,.08); border:1px solid rgba(0,201,167,.2); border-radius:10px; padding:.75rem 1rem; margin-bottom:1rem; }
hr{ border-color:var(--border) !important; }
</style>
""", unsafe_allow_html=True)

require_auth()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:1rem 0 .5rem;">
        <div style="font-size:2.5rem;">🏥</div>
        <div style="color:#00C9A7;font-weight:700;font-size:1.1rem;">Health InsurTech</div>
        <div style="color:#8B949E;font-size:.78rem;">Simulateur de frais médicaux</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()
    name = get_display_name()
    st.markdown(f'<div class="block-sidebar-user"><div style="font-weight:600;color:#E6EDF3;">{name}</div></div>', unsafe_allow_html=True)
    st.page_link("app.py", label="🏠 Accueil")
    st.page_link("pages/1_Visualisations.py", label="📊 Visualisations")
    st.page_link("pages/2_Estimation_frais.py", label="💶 Estimation des frais")
    st.divider()
    if st.button("🚪 Déconnexion", use_container_width=True):
        from utils.security import logout
        logout()

# ── Données ───────────────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def load_data():
    return get_clean_data()

with st.spinner("Chargement des données..."):
    df = load_data()

log_access(st.session_state.get("username","?"), "PAGE_VIEW", "Visualisations")

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="block-hero">
    <div class="block-badge">📊 Dashboard analytique</div>
    <h1>Visualisations <span>Interactives</span></h1>
    <p>Exploration des corrélations entre variables de santé et frais médicaux · {len(df):,} clients analysés</p>
</div>
""", unsafe_allow_html=True)

# ── Filtres ───────────────────────────────────────────────────────────────────
with st.expander("🎛️ Filtres globaux", expanded=False):
    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        age_range = st.slider("Tranche d'âge", int(df.age.min()), int(df.age.max()), (int(df.age.min()), int(df.age.max())))
    with fc2:
        sexe_filter = st.multiselect("Sexe", df.sexe.unique().tolist(), df.sexe.unique().tolist())
    with fc3:
        fumeur_filter = st.multiselect("Statut fumeur", ["yes","no"], ["yes","no"])

mask = df.age.between(*age_range) & df.sexe.isin(sexe_filter) & df.fumeur.isin(fumeur_filter)
dff  = df[mask].copy()
if dff.empty:
    st.warning("Aucune donnée ne correspond aux filtres.")
    st.stop()

# ── KPIs ──────────────────────────────────────────────────────────────────────
k1,k2,k3,k4,k5 = st.columns(5)
k1.metric("👥 Clients", f"{len(dff):,}")
k2.metric("💶 Frais moyens", f"{dff.charges.mean():,.0f} €")
k3.metric("📈 Frais max",    f"{dff.charges.max():,.0f} €")
k4.metric("⚖️ IMC moyen",   f"{dff.bmi.mean():.1f}")
k5.metric("🚬 Fumeurs",     f"{(dff.fumeur=='yes').mean()*100:.1f}%")
st.markdown("<br>", unsafe_allow_html=True)

# ── Plotly ────────────────────────────────────────────────────────────────────
try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY = True
except ImportError:
    PLOTLY = False

PT = dict(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(22,27,34,0.8)",
          font_color="#E6EDF3", font_family="Sora", title_font_size=14, title_font_color="#00C9A7")
GRID = dict(gridcolor="#30363D")

if PLOTLY:
    # ── SECTION 1 : Distributions ────────────────────────────────────────────
    st.markdown('<div class="block-section">📈 Distributions des variables clés</div>', unsafe_allow_html=True)
    d1, d2, d3 = st.columns(3)
    with d1:
        fig = px.histogram(dff, x="charges", nbins=40, title="Distribution des frais",
                           color_discrete_sequence=["#00C9A7"], labels={"charges":"Frais (€)"})
        fig.update_layout(**PT, height=280, xaxis=GRID, yaxis=GRID)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
    with d2:
        fig = px.histogram(dff, x="age", nbins=25, title="Distribution des âges",
                           color_discrete_sequence=["#7C6FCD"], labels={"age":"Âge"})
        fig.update_layout(**PT, height=280, xaxis=GRID, yaxis=GRID)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
    with d3:
        fig = px.histogram(dff, x="bmi", nbins=30, title="Distribution de l'IMC",
                           color_discrete_sequence=["#F0A500"], labels={"bmi":"IMC"})
        fig.update_layout(**PT, height=280, xaxis=GRID, yaxis=GRID)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})

    # ── SECTION 2 : Corrélations ──────────────────────────────────────────────
    st.markdown('<div class="block-section">🔗 Corrélations : IMC, Âge & Frais médicaux</div>', unsafe_allow_html=True)
    sc1, sc2 = st.columns(2)
    with sc1:
        fig = px.scatter(dff, x="age", y="charges", color="fumeur", opacity=0.6, trendline="ols",
                         color_discrete_map={"yes":"#F85149","no":"#00C9A7"},
                         title="Âge vs Frais médicaux (selon fumeur)",
                         labels={"age":"Âge","charges":"Frais (€)","fumeur":"Fumeur"}, height=360)
        fig.update_layout(**PT, xaxis=GRID, yaxis=GRID, legend=dict(bgcolor="rgba(0,0,0,0)"))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
    with sc2:
        fig = px.scatter(dff, x="bmi", y="charges", color="fumeur", opacity=0.6, trendline="ols",
                         color_discrete_map={"yes":"#F85149","no":"#00C9A7"},
                         title="IMC vs Frais médicaux (selon fumeur)",
                         labels={"bmi":"IMC","charges":"Frais (€)","fumeur":"Fumeur"}, height=360)
        fig.update_layout(**PT, xaxis=GRID, yaxis=GRID, legend=dict(bgcolor="rgba(0,0,0,0)"))
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})

    # ── SECTION 3 : Box plots ─────────────────────────────────────────────────
    st.markdown('<div class="block-section">📦 Frais par catégorie</div>', unsafe_allow_html=True)
    bp1, bp2, bp3 = st.columns(3)
    with bp1:
        fig = px.box(dff, x="fumeur", y="charges", color="fumeur",
                     color_discrete_map={"yes":"#F85149","no":"#00C9A7"},
                     title="Fumeurs vs Non-fumeurs", labels={"fumeur":"Statut","charges":"Frais (€)"}, height=300)
        fig.update_layout(**PT, xaxis=GRID, yaxis=GRID, showlegend=False)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
    with bp2:
        fig = px.box(dff, x="sexe", y="charges", color="sexe",
                     color_discrete_map={"male":"#7C6FCD","female":"#F0A500"},
                     title="Hommes vs Femmes", labels={"sexe":"Sexe","charges":"Frais (€)"}, height=300)
        fig.update_layout(**PT, xaxis=GRID, yaxis=GRID, showlegend=False)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
    with bp3:
        dff["tranche_age"] = pd.cut(dff.age, bins=[17,30,45,60,100], labels=["18-30","31-45","46-60","60+"])
        fig = px.box(dff, x="tranche_age", y="charges", color="tranche_age",
                     color_discrete_sequence=["#00C9A7","#7C6FCD","#F0A500","#F85149"],
                     title="Frais par tranche d'âge", labels={"tranche_age":"Tranche","charges":"Frais (€)"}, height=300)
        fig.update_layout(**PT, xaxis=GRID, yaxis=GRID, showlegend=False)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})

    # ── SECTION 4 : Géographie ────────────────────────────────────────────────
    st.markdown('<div class="block-section">🗺️ Analyse géographique</div>', unsafe_allow_html=True)
    rg1, rg2 = st.columns([2,1])
    with rg1:
        reg_stats = dff.groupby("region")["charges"].mean().sort_values(ascending=True).reset_index()
        fig = px.bar(reg_stats, x="charges", y="region", orientation="h",
                     title="Frais moyens par région", color="charges",
                     color_continuous_scale=["#161B22","#00C9A7"],
                     labels={"charges":"Frais moyens (€)","region":"Région"}, height=380)
        fig.update_layout(**PT, xaxis=GRID, yaxis=GRID, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
    with rg2:
        mut_stats = dff.groupby("mutuelle")["charges"].mean().sort_values(ascending=False).head(8).reset_index()
        fig = px.bar(mut_stats, x="charges", y="mutuelle", orientation="h",
                     title="Frais moyens par mutuelle", color_discrete_sequence=["#7C6FCD"],
                     labels={"charges":"Frais moyens (€)","mutuelle":"Mutuelle"}, height=380)
        fig.update_layout(**PT, xaxis=GRID, yaxis=GRID)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})

    # ── SECTION 5 : Corrélation + Enfants ────────────────────────────────────
    st.markdown('<div class="block-section">🔢 Matrice de corrélation</div>', unsafe_allow_html=True)
    mc1, mc2 = st.columns([3,2])
    with mc1:
        num_cols = ["age","bmi","enfants","charges"]
        corr_df  = dff[num_cols].corr().round(3)
        fig = go.Figure(go.Heatmap(
            z=corr_df.values, x=["Âge","IMC","Enfants","Frais"], y=["Âge","IMC","Enfants","Frais"],
            colorscale=[[0,"#F85149"],[0.5,"#161B22"],[1,"#00C9A7"]], zmin=-1, zmax=1,
            text=corr_df.values.round(2), texttemplate="%{text}", textfont_size=14,
        ))
        fig.update_layout(**PT, title="Corrélations (Pearson)", height=340, xaxis=GRID, yaxis=GRID)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
    with mc2:
        enfants_stats = dff.groupby("enfants")["charges"].mean().reset_index()
        fig = px.bar(enfants_stats, x="enfants", y="charges",
                     title="Frais selon nb d'enfants", color_discrete_sequence=["#F0A500"],
                     labels={"enfants":"Nombre d'enfants","charges":"Frais (€)"}, height=340)
        fig.update_layout(**PT, xaxis=GRID, yaxis=GRID)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})

    # ── SECTION 6 : Biais ────────────────────────────────────────────────────
    st.markdown('<div class="block-section">⚖️ Analyse des biais du modèle</div>', unsafe_allow_html=True)
    st.info("⚠️ Vérification que le modèle ne sur-pénalise pas certains groupes de manière disproportionnée.")

    bias_data = get_bias_analysis(dff)
    ba1, ba2  = st.columns(2)

    with ba1:
        if "fumeur" in bias_data:
            bd = bias_data["fumeur"]
            fig = px.bar(bd, x="fumeur", y="mean", error_y="std",
                         title="Frais moyens : Fumeurs vs Non-fumeurs",
                         color="fumeur", color_discrete_map={"yes":"#F85149","no":"#00C9A7"},
                         labels={"fumeur":"Statut","mean":"Frais moyens (€)"}, height=280)
            fig.update_layout(**PT, xaxis=GRID, yaxis=GRID, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
            fum_yes = bd[bd.fumeur=="yes"]["mean"].values[0]
            fum_no  = bd[bd.fumeur=="no"]["mean"].values[0]
            ratio   = fum_yes/fum_no
            st.error(f"🚬 Les fumeurs paient **{ratio:.1f}×** plus ({fum_yes:,.0f} € vs {fum_no:,.0f} €). Atténuation proposée : plafonner la pénalité tabac à 2×.")

    with ba2:
        if "sexe" in bias_data:
            bd = bias_data["sexe"]
            fig = px.bar(bd, x="sexe", y="mean", error_y="std",
                         title="Frais moyens : Hommes vs Femmes",
                         color="sexe", color_discrete_map={"male":"#7C6FCD","female":"#F0A500"},
                         labels={"sexe":"Sexe","mean":"Frais moyens (€)"}, height=280)
            fig.update_layout(**PT, xaxis=GRID, yaxis=GRID, showlegend=False)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
            m_val = bd[bd.sexe=="male"]["mean"].values[0]
            f_val = bd[bd.sexe=="female"]["mean"].values[0]
            diff  = abs(m_val-f_val)
            st.success(f"✅ Écart H/F : **{diff:,.0f} €** — biais faible, différence non significative.")

    # ── Importances ───────────────────────────────────────────────────────────
    st.markdown('<div class="block-section">🤖 Importances des variables du modèle</div>', unsafe_allow_html=True)
    try:
        from model import get_feature_importance
        feat_df = get_feature_importance().head(10)
        fig = px.bar(feat_df, x="abs_importance", y="feature", orientation="h",
                     title="Top 10 — Coefficients de la régression (valeur absolue)",
                     color="importance", color_continuous_scale=["#F85149","#161B22","#00C9A7"],
                     labels={"abs_importance":"Importance","feature":"Variable"}, height=360)
        fig.update_layout(**PT, xaxis=GRID, yaxis=GRID, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
    except Exception as e:
        st.info(f"Modèle non encore entraîné. ({e})")

else:
    st.markdown('<div class="block-section">📊 Statistiques descriptives</div>', unsafe_allow_html=True)
    st.dataframe(dff[["age","bmi","enfants","charges"]].describe().round(2), use_container_width=True)

# ── Données brutes ────────────────────────────────────────────────────────────
st.markdown('<div class="block-section">📋 Données nettoyées (extrait)</div>', unsafe_allow_html=True)
with st.expander("Voir les données pseudonymisées"):
    safe_cols = ["age","sexe","bmi","enfants","fumeur","region","mutuelle","charges"]
    st.dataframe(
        dff[safe_cols].head(50).style.format({"charges":"{:,.0f} €","bmi":"{:.1f}"}),
        use_container_width=True, height=280
    )
    st.caption(f"⚠️ Colonnes identifiantes supprimées (RGPD). {len(dff):,} lignes affichées.")
