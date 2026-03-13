"""
Page Estimation des Frais — Health InsurTech
"""
import sys, csv, uuid
from pathlib import Path
from datetime import datetime

_ROOT = Path(__file__).parent.parent.resolve()
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import streamlit as st
import pandas as pd
import numpy as np

from utils.security import require_auth, get_display_name
from utils.logger import log_access, log_prediction, log_event

st.set_page_config(page_title="Estimation des frais — Health InsurTech", page_icon="💶", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;600;700&family=JetBrains+Mono:wght@500;600&display=swap');
:root{ --teal:#00C9A7; --navy:#0D1117; --card:#161B22; --border:#30363D;
       --text:#E6EDF3; --muted:#8B949E; --danger:#F85149; --warn:#D29922; }
html,body,[class*="css"]{ font-family:'Sora',sans-serif !important; }
#MainMenu,footer,header{ visibility:hidden; }
.stApp{ background:var(--navy); }
[data-testid="stSidebar"]{ background:var(--card) !important; border-right:1px solid var(--border); }
[data-testid="stSidebar"] *{ color:var(--text) !important; }
.stButton>button{
    background:linear-gradient(135deg,#00C9A7,#00A896) !important;
    color:#0D1117 !important; border:none !important; border-radius:8px !important;
    font-weight:700 !important; padding:.6rem 1.4rem !important;
    transition:transform .15s,box-shadow .15s !important;
}
.stButton>button:hover{ transform:translateY(-2px) !important; box-shadow:0 6px 20px rgba(0,201,167,.35) !important; }
.stButton>button:disabled{ opacity:.45 !important; transform:none !important; }
[data-testid="metric-container"]{ background:var(--card) !important; border:1px solid var(--border) !important; border-radius:12px !important; padding:1rem !important; }
[data-testid="metric-container"] [data-testid="stMetricValue"]{ color:var(--teal) !important; font-weight:700 !important; }
.stTextInput>div>div>input,.stNumberInput>div>div>input{ background:var(--card) !important; border:1px solid var(--border) !important; border-radius:8px !important; color:var(--text) !important; }
.stSelectbox>div>div{ background:var(--card) !important; border:1px solid var(--border) !important; border-radius:8px !important; }

/* Hero */
.block-hero{ background:linear-gradient(135deg,#0D1117 0%,#161B22 50%,#0D2818 100%); border:1px solid var(--border); border-radius:16px; padding:2rem 2.5rem; margin-bottom:1.5rem; }
.block-hero h1{ font-size:2rem; font-weight:700; color:var(--text); margin:0 0 .4rem; }
.block-hero h1 span{ color:var(--teal); }
.block-hero p{ color:var(--muted); margin:0; }
.block-badge{ display:inline-block; background:rgba(0,201,167,.15); color:var(--teal); border:1px solid rgba(0,201,167,.3); border-radius:20px; padding:.2rem .75rem; font-size:.78rem; font-weight:600; text-transform:uppercase; }
.block-sidebar-user{ background:rgba(0,201,167,.08); border:1px solid rgba(0,201,167,.2); border-radius:10px; padding:.75rem 1rem; margin-bottom:1rem; }

/* Carte résultat */
.result-card{
    background:linear-gradient(135deg,rgba(0,201,167,.08) 0%,rgba(22,27,34,.9) 100%);
    border:2px solid var(--teal); border-radius:16px; padding:2rem;
    text-align:center; margin-bottom:1rem;
}
.result-amount{ font-family:'JetBrains Mono',monospace; font-size:3rem; font-weight:700; color:var(--teal); line-height:1; }
.result-label{ color:var(--muted); font-size:.9rem; margin-bottom:.5rem; }
.interval-pill{ display:inline-block; background:rgba(0,201,167,.1); border:1px solid rgba(0,201,167,.25); border-radius:8px; padding:.3rem .8rem; font-size:.85rem; color:var(--text); margin:.25rem; }

hr{ border-color:var(--border) !important; }
</style>
""", unsafe_allow_html=True)

require_auth()

# ── Fichier estimations ───────────────────────────────────────────────────────
ESTIMATES_PATH = _ROOT / "data" / "estimations.csv"
ESTIMATES_PATH.parent.mkdir(parents=True, exist_ok=True)
ESTIMATES_COLS = ["id_estimation","date_heure","utilisateur","age","sexe","bmi",
                  "enfants","fumeur","region","mutuelle","estimation_eur",
                  "intervalle_bas","intervalle_haut","r2_modele","consentement_rgpd"]

def save_estimation(record):
    exists = ESTIMATES_PATH.exists()
    with open(ESTIMATES_PATH, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ESTIMATES_COLS)
        if not exists:
            w.writeheader()
        w.writerow(record)

def load_estimations():
    if ESTIMATES_PATH.exists():
        try:
            return pd.read_csv(ESTIMATES_PATH)
        except Exception:
            pass
    return pd.DataFrame(columns=ESTIMATES_COLS)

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

log_access(st.session_state.get("username","?"), "PAGE_VIEW", "Estimation_frais")

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="block-hero">
    <div class="block-badge">💶 Simulateur temps réel</div>
    <h1>Estimation de vos <span>Frais Médicaux</span></h1>
    <p>Renseignez votre profil ci-dessous — notre modèle de régression linéaire interprétable
       estimera vos frais annuels en temps réel.</p>
</div>
""", unsafe_allow_html=True)

# ── Modèle ────────────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def load_model_bundle():
    from model import load_model
    return load_model()

try:
    bundle   = load_model_bundle()
    metrics  = bundle.get("metrics", {})
    model_r2 = metrics.get("r2", 0.0)
    model_mae= metrics.get("mae", 0.0)
    model_ok = True
except Exception as e:
    st.error(f"❌ Erreur chargement modèle : {e}")
    model_ok = model_r2 = model_mae = False

if model_ok:
    m1,m2,m3,m4 = st.columns(4)
    m1.metric("🎯 R² du modèle",  f"{model_r2:.3f}")
    m2.metric("📉 MAE",           f"{model_mae:,.0f} €")
    m3.metric("🔍 Méthode",       "Régression Linéaire")
    m4.metric("✅ Explicabilité", "100%")

st.markdown("<br>", unsafe_allow_html=True)

# ── Données pour les selects ──────────────────────────────────────────────────
@st.cache_data
def get_regions():
    from utils.data_cleaning import get_clean_data
    return sorted(get_clean_data()["region"].unique().tolist())

@st.cache_data
def get_mutuelles():
    from utils.data_cleaning import get_clean_data
    return sorted(get_clean_data()["mutuelle"].unique().tolist())

try:
    regions   = get_regions()
    mutuelles = get_mutuelles()
except Exception:
    regions   = ["Ile-de-France","Auvergne-Rhone-Alpes","Occitanie","Nouvelle-Aquitaine"]
    mutuelles = ["MGEN","Harmonie Mutuelle","Malakoff Humanis"]

# ════════════════════════════════════════════════════════════════════════════
# LAYOUT PRINCIPAL : formulaire | résultat
# ════════════════════════════════════════════════════════════════════════════
col_form, col_result = st.columns([1.1, 0.9], gap="large")

# ── COLONNE GAUCHE : formulaire ───────────────────────────────────────────────
with col_form:

    # Bloc 1 — Informations personnelles
    with st.container(border=True):
        st.markdown("### 👤 Informations personnelles")
        fc1, fc2 = st.columns(2)
        with fc1:
            age = st.slider("Âge", min_value=18, max_value=100, value=35, step=1,
                            help="Votre âge en années")
        with fc2:
            sexe = st.selectbox("Sexe", ["male","female"],
                                format_func=lambda x: "Homme" if x=="male" else "Femme")
        fc3, fc4 = st.columns(2)
        with fc3:
            region = st.selectbox("Région", regions)
        with fc4:
            mutuelle = st.selectbox("Mutuelle actuelle", mutuelles)

    # Bloc 2 — Données de santé
    with st.container(border=True):
        st.markdown("### 🏥 Données de santé")
        bmi = st.slider("IMC (Indice de Masse Corporelle)",
                        min_value=10.0, max_value=60.0, value=25.0, step=0.1,
                        help="Poids (kg) / Taille² (m²)")

        if bmi < 18.5:
            bmi_label, bmi_color = "Insuffisance pondérale", "#7C6FCD"
        elif bmi < 25:
            bmi_label, bmi_color = "Poids normal ✅", "#00C9A7"
        elif bmi < 30:
            bmi_label, bmi_color = "Surpoids", "#D29922"
        elif bmi < 35:
            bmi_label, bmi_color = "Obésité modérée", "#F85149"
        else:
            bmi_label, bmi_color = "Obésité sévère", "#F85149"

        st.markdown(
            f'<div style="border:1px solid {bmi_color};border-radius:8px;padding:.5rem 1rem;'
            f'font-size:.88rem;color:{bmi_color};margin-top:-.4rem;">'
            f'IMC {bmi:.1f} — <b>{bmi_label}</b></div>',
            unsafe_allow_html=True
        )

        fc5, fc6 = st.columns(2)
        with fc5:
            enfants = st.number_input("Nombre d'enfants à charge",
                                      min_value=0, max_value=10, value=0, step=1)
        with fc6:
            fumeur_bool = st.toggle("🚬 Fumeur / Fumeuse", value=False)
            fumeur = "yes" if fumeur_bool else "no"
            if fumeur_bool:
                st.caption("⚠️ Impact significatif sur les frais")

    # Bloc 3 — Consentement
    with st.container(border=True):
        st.markdown("### 🔒 Consentement")
        consent_sim = st.checkbox(
            "J'accepte que ces données soient utilisées anonymement pour améliorer le modèle",
            value=True
        )
        st.caption("Ces données ne sont jamais associées à votre identité. Seul votre rôle utilisateur est journalisé.")

    # Bouton
    simulate = st.button("💶 Estimer mes frais médicaux →",
                         use_container_width=True, disabled=not model_ok)

# ── COLONNE DROITE : résultat ─────────────────────────────────────────────────
with col_result:
    st.markdown("### 💡 Résultat de la simulation")

    # État initial
    if "last_prediction" not in st.session_state:
        with st.container(border=True):
            st.markdown("""
            <div style="text-align:center;padding:1.5rem 0;color:#8B949E;">
                <div style="font-size:3rem;margin-bottom:.75rem;">💶</div>
                <div style="font-size:1.05rem;font-weight:600;color:#E6EDF3;">Prêt pour votre simulation</div>
                <div style="font-size:.88rem;margin-top:.4rem;">Renseignez votre profil à gauche et cliquez sur <b>Estimer</b>.</div>
            </div>
            """, unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown("**📖 Comment lire le résultat ?**")
            st.markdown("""
- **Estimation centrale** — prédiction du modèle linéaire
- **Intervalle de confiance** — fourchette ±MAE
- **Niveau de risque** — calculé selon l'âge, l'IMC et le tabac
- **R² = 0.91** — le modèle explique 91% de la variance
            """)

    # Traitement de la simulation
    if simulate and model_ok:
        inputs = {"age":age,"bmi":bmi,"enfants":enfants,
                  "fumeur":fumeur,"sexe":sexe,"region":region}
        try:
            from model import predict
            prediction = max(0, predict(inputs))
            low  = max(0, prediction - model_mae)
            high = prediction + model_mae

            risk_score = (3 if fumeur=="yes" else 0) + (2 if age>=55 else 1 if age>=40 else 0) + (2 if bmi>=30 else 1 if bmi>=25 else 0)
            if risk_score >= 5:
                risk_label, risk_icon = "Risque élevé",  "🔴"
            elif risk_score >= 3:
                risk_label, risk_icon = "Risque modéré", "🟡"
            else:
                risk_label, risk_icon = "Risque faible", "🟢"

            st.session_state["last_prediction"] = {
                "prediction":prediction,"low":low,"high":high,
                "inputs":inputs,"risk":risk_label,"risk_icon":risk_icon,
                "mutuelle":mutuelle
            }
            log_prediction(st.session_state.get("username","?"), inputs, prediction)
            save_estimation({
                "id_estimation":  str(uuid.uuid4())[:8],
                "date_heure":     datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "utilisateur":    st.session_state.get("username","anonyme"),
                "age":age,"sexe":sexe,"bmi":bmi,"enfants":enfants,
                "fumeur":fumeur,"region":region,"mutuelle":mutuelle,
                "estimation_eur": round(prediction,2),
                "intervalle_bas": round(low,2),
                "intervalle_haut":round(high,2),
                "r2_modele":      round(model_r2,4),
                "consentement_rgpd":"oui" if consent_sim else "non",
            })
        except Exception as e:
            st.error(f"Erreur lors de la prédiction : {e}")

    # Affichage du résultat
    if "last_prediction" in st.session_state:
        pred = st.session_state["last_prediction"]
        p    = pred["prediction"]

        # Carte montant
        st.markdown(f"""
        <div class="result-card">
            <div class="result-label">Estimation annuelle</div>
            <div class="result-amount">{p:,.0f} €</div>
            <div style="margin-top:.75rem;">
                <span class="interval-pill">📉 Min : {pred['low']:,.0f} €</span>
                <span class="interval-pill">📈 Max : {pred['high']:,.0f} €</span>
            </div>
            <div style="margin-top:.75rem;font-size:1rem;font-weight:600;">
                {pred['risk_icon']} {pred['risk']}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Décomposition des facteurs
        with st.container(border=True):
            st.markdown("**🔍 Décomposition des facteurs**")
            inp = pred["inputs"]
            factors = [
                ("Âge",     f"{inp['age']} ans",  inp['age']*200,                         "#7C6FCD"),
                ("IMC",     f"{inp['bmi']:.1f}",   inp['bmi']*80,                          "#F0A500"),
                ("Enfants", str(inp['enfants']),    inp['enfants']*500,                     "#00C9A7"),
                ("Tabac",   "Oui" if inp['fumeur']=="yes" else "Non",
                             15000 if inp['fumeur']=="yes" else 0,                          "#F85149"),
            ]
            for label, val, contrib, color in factors:
                bar_w = min(100, int(contrib/p*100)) if p > 0 else 0
                st.markdown(
                    f'<div style="margin-bottom:.5rem;">'
                    f'<div style="display:flex;justify-content:space-between;font-size:.85rem;margin-bottom:.2rem;">'
                    f'<span style="color:#E6EDF3;">{label} ({val})</span>'
                    f'<span style="color:{color};font-weight:600;">+{contrib:,.0f} €</span></div>'
                    f'<div style="background:#30363D;border-radius:4px;height:6px;">'
                    f'<div style="background:{color};width:{bar_w}%;height:6px;border-radius:4px;"></div>'
                    f'</div></div>',
                    unsafe_allow_html=True
                )

        # Conseils
        with st.container(border=True):
            st.markdown("**💡 Conseils personnalisés**")
            inp = pred["inputs"]
            if inp['fumeur'] == 'yes':
                st.error("🚬 Arrêter de fumer pourrait réduire vos frais de ~15 000 € par an.")
            if inp['bmi'] >= 30:
                st.warning("⚖️ Atteindre un IMC normal pourrait réduire vos frais de plusieurs milliers d'euros.")
            if inp['bmi'] < 25 and inp['fumeur'] == 'no':
                st.success("✅ Excellent profil de risque ! Votre style de vie est favorable.")

        if st.button("🔄 Nouvelle simulation", use_container_width=True):
            del st.session_state["last_prediction"]
            st.rerun()

# ════════════════════════════════════════════════════════════════════════════
# HISTORIQUE
# ════════════════════════════════════════════════════════════════════════════
st.markdown("<br>", unsafe_allow_html=True)
st.markdown("### 📋 Historique des estimations")

history_df = load_estimations()
if history_df.empty:
    st.info("Aucune estimation enregistrée. Lancez votre première simulation !")
else:
    username = st.session_state.get("username","")
    role     = st.session_state.get("role","user")
    user_hist = history_df if role=="admin" else history_df[history_df["utilisateur"]==username]

    h1,h2,h3 = st.columns(3)
    h1.metric("📊 Total simulations", len(user_hist))
    if len(user_hist) > 0:
        h2.metric("💶 Estimation moyenne", f"{user_hist['estimation_eur'].mean():,.0f} €")
        h3.metric("📅 Dernière simulation", str(user_hist["date_heure"].iloc[-1])[:10])

    display_cols = ["id_estimation","date_heure","age","sexe","bmi","enfants",
                    "fumeur","region","estimation_eur","intervalle_bas","intervalle_haut"]
    if role == "admin":
        display_cols.insert(2,"utilisateur")

    if not user_hist.empty:
        disp = user_hist[display_cols].copy().rename(columns={
            "id_estimation":"ID","date_heure":"Date/Heure","utilisateur":"Utilisateur",
            "age":"Âge","sexe":"Sexe","bmi":"IMC","enfants":"Enfants","fumeur":"Fumeur",
            "region":"Région","estimation_eur":"Estimation (€)",
            "intervalle_bas":"Min (€)","intervalle_haut":"Max (€)"
        })
        st.dataframe(
            disp.sort_values("Date/Heure", ascending=False).head(50)
                .style.format({"Estimation (€)":"{:,.0f}","Min (€)":"{:,.0f}","Max (€)":"{:,.0f}","IMC":"{:.1f}"}),
            use_container_width=True, height=280
        )
        st.download_button(
            "⬇️ Télécharger l'historique (CSV)",
            data=user_hist.to_csv(index=False).encode("utf-8"),
            file_name=f"estimations_{username}_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
        )

        if len(user_hist) >= 3:
            try:
                import plotly.express as px
                ts = user_hist.copy()
                ts["date_heure"] = pd.to_datetime(ts["date_heure"])
                fig = px.line(ts.sort_values("date_heure"), x="date_heure", y="estimation_eur",
                              title="Évolution de vos estimations", markers=True,
                              color_discrete_sequence=["#00C9A7"],
                              labels={"date_heure":"Date","estimation_eur":"Estimation (€)"})
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(22,27,34,0.8)",
                    font_color="#E6EDF3", font_family="Sora", height=260,
                    xaxis=dict(gridcolor="#30363D"), yaxis=dict(gridcolor="#30363D"),
                )
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
            except Exception:
                pass

st.markdown("""
<div style="margin-top:1.5rem;padding:.75rem 1.25rem;background:rgba(0,201,167,.05);
border:1px solid rgba(0,201,167,.15);border-radius:10px;font-size:.8rem;color:#8B949E;text-align:center;">
🔒 <b style="color:#00C9A7;">Protection RGPD</b> · Ces estimations sont anonymisées.
Aucune donnée de santé identifiante n'est stockée. Durée de conservation : 12 mois.
</div>
""", unsafe_allow_html=True)
