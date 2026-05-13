import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
import os
import requests
from datetime import datetime

# ─────────────────────────────────────────────
# Config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Türkiye İstilacı Türler Atlası",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
RAW_CSV      = os.path.join(BASE_DIR, "0009963-260430073515954.csv")
FULL_PARQUET = os.path.join(BASE_DIR, "data_cache.parquet")
FILT_PARQUET = os.path.join(BASE_DIR, "data_filtered.parquet")
INV_CSV      = os.path.join(BASE_DIR, "Birlesik_Istilaci_Turler.csv")
DB_FILE      = os.path.join(BASE_DIR, "species_details.db")

PAGES = [
    "🏠 Galeri",
    "📊 Genel İstatistikler",
    "📋 Tür Listesi",
    "🔬 Tür Detayı",
    "🗺️ Occurrence Haritası",
    "⚖️ Tür Karşılaştırma",
]

# ─────────────────────────────────────────────
# CSS — Poster‑ready modern theme
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d2818 0%, #1b4332 60%, #0d2818 100%);
}
[data-testid="stSidebar"] * { color: #d8f3dc !important; }
[data-testid="stSidebar"] .stRadio label { font-size: 1rem !important; }
[data-testid="stSidebar"] hr { border-color: #2d6a4f !important; }

/* ── Header gradient bar ── */
.atlas-header {
    background: linear-gradient(135deg, #1b4332 0%, #2d6a4f 50%, #52b788 100%);
    border-radius: 12px;
    padding: 18px 28px 14px 28px;
    margin-bottom: 18px;
    color: white !important;
}
.atlas-header h1 { margin: 0; font-size: 1.8rem; color: white !important; }
.atlas-header p  { margin: 4px 0 0 0; font-size: .95rem; opacity: .85; color: #d8f3dc !important; }

/* ── Metric cards ── */
.metric-card {
    background: linear-gradient(135deg, #ffffff 0%, #f0fdf4 100%);
    border-left: 5px solid #2d6a4f;
    border-radius: 10px;
    padding: 14px 20px;
    margin-bottom: 10px;
    box-shadow: 0 2px 8px rgba(0,0,0,.07);
}
.metric-value { font-size: 2.1rem; font-weight: 800; color: #1b4332; line-height: 1.1; }
.metric-label { font-size: .78rem; color: #555; text-transform: uppercase; letter-spacing: .08em; margin-top: 3px; }
.metric-icon  { font-size: 1.6rem; float: right; margin-top: -2px; opacity: .6; }

/* ── Badges ── */
.badge {
    display: inline-block; border-radius: 5px; padding: 3px 9px;
    font-size: .78rem; font-weight: 700; margin-right: 4px; margin-bottom: 3px;
}
.badge-green  { background: #d8f3dc; color: #1b4332; border: 1px solid #95d5b2; }
.badge-blue   { background: #caf0f8; color: #023e8a; border: 1px solid #90e0ef; }
.badge-orange { background: #fff3cd; color: #7d4e00; border: 1px solid #ffd166; }
.badge-red    { background: #ffe3e3; color: #7d0000; border: 1px solid #ff6b6b; }
.badge-gray   { background: #e9ecef; color: #495057; border: 1px solid #ced4da; }
.badge-purple { background: #e9d8fd; color: #44006b; border: 1px solid #d0aafa; }

/* ── Species name ── */
.sp-italic { font-style: italic; color: #1b4332; font-size: 1.5rem; font-weight: 700; }

/* ── Photo grid ── */
.photo-grid { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 10px; }
.photo-card {
    border-radius: 10px; overflow: hidden; width: 220px;
    box-shadow: 0 3px 12px rgba(0,0,0,.12);
    background: #f8f9fa;
}
.photo-card img { width: 220px; height: 165px; object-fit: cover; display: block; }
.photo-caption  { font-size: .72rem; color: #555; padding: 5px 8px; }

/* ── Paper card ── */
.paper-card {
    background: #f8fffe;
    border: 1px solid #b7e4c7;
    border-left: 4px solid #52b788;
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 10px;
}
.paper-title { font-weight: 700; color: #1b4332; font-size: .97rem; }
.paper-meta  { font-size: .78rem; color: #555; margin-top: 3px; }
.paper-abstract { font-size: .82rem; color: #444; margin-top: 6px; line-height: 1.5; }

/* ── Section divider ── */
.sec-divider {
    border: none; border-top: 2px solid #b7e4c7; margin: 18px 0;
}

/* ── Gallery hero ── */
.gallery-hero {
    background: linear-gradient(135deg, #081c15 0%, #1b4332 40%, #2d6a4f 70%, #52b788 100%);
    border-radius: 16px;
    padding: 36px 40px 30px 40px;
    margin-bottom: 24px;
    color: white;
    position: relative;
    overflow: hidden;
}
.gallery-hero::before {
    content: "🌿";
    position: absolute; right: 40px; top: 20px;
    font-size: 6rem; opacity: .12; line-height: 1;
}
.gallery-hero h1 { margin: 0 0 8px 0; font-size: 2.2rem; color: white !important; font-weight: 800; }
.gallery-hero p  { margin: 0; font-size: 1.05rem; opacity: .85; color: #d8f3dc !important; }
.hero-stats {
    display: flex; gap: 32px; margin-top: 20px; flex-wrap: wrap;
}
.hero-stat {
    background: rgba(255,255,255,.12); border-radius: 10px;
    padding: 10px 18px; text-align: center; backdrop-filter: blur(4px);
}
.hero-stat-val { font-size: 1.7rem; font-weight: 800; color: #b7e4c7 !important; line-height: 1; }
.hero-stat-lbl { font-size: .72rem; color: #d8f3dc !important; text-transform: uppercase; letter-spacing: .08em; margin-top: 3px; }

/* ── Gallery species card ── */
.sp-card {
    background: white;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 3px 14px rgba(0,0,0,.1);
    margin-bottom: 18px;
    border: 1px solid #e9f5eb;
    transition: box-shadow .2s;
}
.sp-card:hover { box-shadow: 0 8px 28px rgba(0,0,0,.16); }
.sp-card-img-wrap {
    position: relative; height: 175px; overflow: hidden;
    background: linear-gradient(135deg, #1b4332, #52b788);
}
.sp-card-img-wrap img { width: 100%; height: 175px; object-fit: cover; display: block; }
.sp-card-overlay {
    position: absolute; bottom: 0; left: 0; right: 0;
    background: linear-gradient(transparent, rgba(0,0,0,.55));
    padding: 18px 10px 8px 10px;
}
.sp-card-sinif {
    font-size: .7rem; color: rgba(255,255,255,.8);
    text-transform: uppercase; letter-spacing: .1em;
}
.sp-card-placeholder {
    height: 175px;
    background: linear-gradient(135deg, #1b4332 0%, #40916c 100%);
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    color: rgba(255,255,255,.7); font-style: italic;
    font-size: .88rem; text-align: center; padding: 14px;
}
.sp-card-placeholder .sp-ph-icon { font-size: 2.6rem; margin-bottom: 6px; opacity: .6; }
.sp-card-body { padding: 10px 12px 8px 12px; }
.sp-card-name {
    font-style: italic; font-weight: 700; color: #1b4332;
    font-size: .92rem; line-height: 1.2; margin-bottom: 3px;
}
.sp-card-common {
    font-size: .78rem; color: #555; margin-bottom: 5px;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.sp-card-footer {
    font-size: .72rem; color: #888; margin-top: 4px;
}

/* ── Clickable row hint ── */
.click-hint {
    font-size: .8rem; color: #2d6a4f; padding: 5px 0;
    font-style: italic;
}

/* ── Streamlit tweaks ── */
.stTabs [data-baseweb="tab"] { font-size: .95rem; }
h2, h3 { color: #1b4332 !important; }
[data-testid="stMetricValue"] { color: #1b4332; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Session state bootstrap
# ─────────────────────────────────────────────
if "page" not in st.session_state:
    st.session_state.page = PAGES[0]
if "sel_sp" not in st.session_state:
    st.session_state.sel_sp = None
if "compare_species" not in st.session_state:
    st.session_state.compare_species = []
if "gal_page" not in st.session_state:
    st.session_state.gal_page = 0

# ─────────────────────────────────────────────
# Data helpers
# ─────────────────────────────────────────────
KEEP_COLS = [
    "gbifID","kingdom","phylum","class","order","family","genus","species",
    "scientificName","stateProvince","decimalLatitude","decimalLongitude",
    "year","month","basisOfRecord","establishmentMeans","speciesKey",
]

@st.cache_data(show_spinner="İstilacı türler listesi yükleniyor…")
def load_inv_list() -> pd.DataFrame:
    inv = pd.read_csv(INV_CSV)
    inv["sp_clean"] = inv["GRIIS_gbif_query"].str.strip().fillna(
        inv["Tür"].str.extract(r"^([A-Z][a-z]+ [a-z]+(?:-[a-z]+)?)")[0]
    )
    return inv

@st.cache_data(show_spinner="GBIF occurrence verisi yükleniyor…")
def load_gbif(inv_df: pd.DataFrame) -> pd.DataFrame:
    valid_names = set(inv_df["sp_clean"].dropna())
    if os.path.exists(FILT_PARQUET):
        df = pd.read_parquet(FILT_PARQUET)
        return df[df["species"].isin(valid_names)].copy()
    if os.path.exists(FULL_PARQUET):
        df = pd.read_parquet(FULL_PARQUET)
        filtered = df[df["species"].isin(valid_names)].copy()
        filtered.to_parquet(FILT_PARQUET, index=False)
        return filtered
    df = pd.read_csv(RAW_CSV, sep="\t", low_memory=False,
                     usecols=lambda c: c in KEEP_COLS)
    df = df[df["species"].notna() & (df["species"].str.strip() != "")]
    for col in ("decimalLatitude","decimalLongitude","year"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df.to_parquet(FULL_PARQUET, index=False)
    filtered = df[df["species"].isin(valid_names)].copy()
    filtered.to_parquet(FILT_PARQUET, index=False)
    return filtered

@st.cache_data(show_spinner=False)
def occurrence_counts(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("species")
        .agg(kayit=("gbifID","count"), sinif=("class","first"),
             familya=("family","first"), takim=("order","first"),
             kingdom=("kingdom","first"), speciesKey=("speciesKey","first"))
        .reset_index()
        .sort_values("kayit", ascending=False)
    )

# ─────────────────────────────────────────────
# External API helpers
# ─────────────────────────────────────────────
@st.cache_data(ttl=86400, show_spinner=False)
def fetch_inat_photos(species_name: str, n: int = 6) -> list[dict]:
    """iNaturalist'ten tür fotoğrafları çek."""
    try:
        url = "https://api.inaturalist.org/v1/taxa/autocomplete"
        r = requests.get(url, params={"q": species_name, "rank": "species"}, timeout=8)
        if r.status_code != 200:
            return []
        results = r.json().get("results", [])
        if not results:
            return []
        taxon = results[0]
        taxon_id = taxon["id"]
        # Get taxon detail with photos
        r2 = requests.get(f"https://api.inaturalist.org/v1/taxa/{taxon_id}",
                          params={"fields": "taxon_photos,wikipedia_url"}, timeout=8)
        if r2.status_code != 200:
            return []
        data = r2.json().get("results", [{}])[0]
        photos = []
        for tp in data.get("taxon_photos", [])[:n]:
            ph = tp.get("photo", {})
            url_m = ph.get("medium_url") or ph.get("url")
            if url_m:
                photos.append({
                    "url": url_m,
                    "attribution": ph.get("attribution",""),
                    "wikipedia_url": data.get("wikipedia_url",""),
                })
        return photos
    except Exception:
        return []

@st.cache_data(ttl=86400, show_spinner=False)
def fetch_semantic_papers(species_name: str, n: int = 8) -> list[dict]:
    """Semantic Scholar'dan makale çek."""
    try:
        url = "https://api.semanticscholar.org/graph/v1/paper/search"
        params = {
            "query": f"{species_name} invasive Turkey",
            "fields": "title,year,authors,abstract,openAccessPdf,externalIds,url",
            "limit": n,
        }
        r = requests.get(url, params=params, timeout=10)
        if r.status_code == 200:
            return r.json().get("data", [])
        # Retry with just species name if no Turkey results
        params["query"] = species_name
        r2 = requests.get(url, params=params, timeout=10)
        return r2.json().get("data", []) if r2.status_code == 200 else []
    except Exception:
        return []

# ─────────────────────────────────────────────
# Database
# ─────────────────────────────────────────────
DETAIL_FIELDS = [
    ("turkish_name",         "Türkçe Adı"),
    ("common_name",          "Yaygın Adı (İngilizce / Genel)"),
    ("origin",               "Menşei (Köken Ülke/Bölge)"),
    ("risk_category",        "İstilacı Durumu"),
    ("introduction_pathway", "Giriş Yolu"),
    ("habitat",              "Yaşam Alanı / Ortam"),
    ("impact_ecological",    "Ekolojik Etkisi"),
    ("impact_economic",      "Ekonomik Etkisi"),
    ("impact_health",        "Sağlık Etkisi"),
    ("management",           "Mücadele / Yönetim"),
    ("first_record_turkey",  "Türkiye'de İlk Kayıt Tarihi"),
    ("distribution_notes",   "Türkiye'deki Dağılım / Yerler"),
    ("notes",                "Özet / Açıklama"),
    ("references_text",      "Kaynaklar / Referanslar"),
]

RISK_OPTS = [
    "", "Invasive", "Potentially Invasive",
    "Kara Liste (Yüksek Risk)", "İzleme Listesi (Orta Risk)",
    "Uyarı Listesi (Düşük Risk)", "Alien (Yabancı Tür)", "Bilinmiyor",
]
PATHWAY_OPTS = [
    "", "Kasıtlı salıverme", "Bahçecilik / Peyzaj kaçışı",
    "Tarım kaçışı", "Akvaryum / Hayvan ticareti kaçışı",
    "Yük / Balast suyu", "Kontaminasyon (istem dışı taşıma)",
    "Doğal yayılma (komşu ülkelerden)", "Bilinmiyor",
]
HABITAT_OPTS = [
    "", "Denizel", "Acısu (Tatlı Su)", "Amfibik",
    "Karasal (genel)", "Orman", "Çayır / Mera", "Sulak Alan",
    "Tarım Arazisi", "Kentsel Alan", "Kıyı / Sahil",
    "Birden Fazla Habitat", "Bilinmiyor",
]

def _conn():
    return sqlite3.connect(DB_FILE, check_same_thread=False)

def init_db():
    flds = "\n".join(f"    {k} TEXT DEFAULT ''," for k, _ in DETAIL_FIELDS)
    _conn().execute(
        f"CREATE TABLE IF NOT EXISTS species_details (\n"
        f"    species TEXT PRIMARY KEY,\n{flds}\n"
        f"    updated_at TEXT DEFAULT ''\n)"
    )

def get_detail(species: str) -> dict:
    keys = [k for k, _ in DETAIL_FIELDS] + ["updated_at"]
    with _conn() as con:
        row = con.execute(
            "SELECT " + ",".join(keys) + " FROM species_details WHERE species=?",
            (species,),
        ).fetchone()
    return dict(zip(keys, row)) if row else {k: "" for k in keys}

def save_detail(species: str, data: dict):
    data = dict(data)
    data["species"] = species
    data["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    cols, vals = list(data.keys()), list(data.values())
    ph = ",".join(["?"] * len(cols))
    upd = ",".join([f"{c}=excluded.{c}" for c in cols if c != "species"])
    with _conn() as con:
        con.execute(
            f"INSERT INTO species_details ({','.join(cols)}) VALUES ({ph}) "
            f"ON CONFLICT(species) DO UPDATE SET {upd}",
            vals,
        )

# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────
SISTEM_RENK = {
    "Denizel": "badge-blue",
    "Acısu": "badge-blue", "Tatlısu": "badge-blue", "İç Su": "badge-blue",
    "Karasal": "badge-green", "Terrestrial": "badge-green",
    "Amfibik": "badge-purple", "Parazit": "badge-gray",
}

def sistem_badge(sistem: str) -> str:
    parts = [s.strip() for s in str(sistem).split("|") if s.strip()]
    html = ""
    for p in parts:
        cls = next((v for k, v in SISTEM_RENK.items() if k in p), "badge-gray")
        html += f'<span class="badge {cls}">{p}</span>'
    return html

def risk_badge(risk: str) -> str:
    if not risk or risk.strip() in ("", "nan"):
        return ""
    if "Invasive" in risk or "Kara" in risk:
        return f'<span class="badge badge-red">{risk}</span>'
    if "Potential" in risk or "İzleme" in risk:
        return f'<span class="badge badge-orange">{risk}</span>'
    if "Alien" in risk:
        return f'<span class="badge badge-gray">{risk}</span>'
    return f'<span class="badge badge-gray">{risk}</span>'

def map_fig(df_map, title="", offline=False):
    df_map = df_map.dropna(subset=["decimalLatitude","decimalLongitude"]).copy()
    if df_map.empty:
        return None
    hover = [c for c in ["species","stateProvince","year","basisOfRecord"] if c in df_map.columns]
    if offline:
        fig = px.scatter_geo(
            df_map, lat="decimalLatitude", lon="decimalLongitude",
            color="species" if df_map["species"].nunique() > 1 else None,
            hover_data=hover, title=title, projection="natural earth",
        )
        fig.update_geos(
            visible=True, resolution=50, showcountries=True,
            countrycolor="gray", showland=True, landcolor="#f0fdf4",
            showocean=True, oceancolor="#caf0f8",
            lataxis_range=[35, 43], lonaxis_range=[25, 45],
        )
    else:
        fig = px.scatter_mapbox(
            df_map, lat="decimalLatitude", lon="decimalLongitude",
            color="species" if df_map["species"].nunique() > 1 else None,
            hover_data=hover, title=title,
            mapbox_style="open-street-map", zoom=5,
            center={"lat": 39.0, "lon": 35.0}, opacity=0.7,
        )
    fig.update_layout(
        margin={"r": 0, "t": 40, "l": 0, "b": 0}, height=520,
        plot_bgcolor="#f0fdf4", paper_bgcolor="white",
    )
    return fig

def metric_card(label: str, value: str, icon: str = ""):
    st.markdown(
        f'<div class="metric-card">'
        f'<span class="metric-icon">{icon}</span>'
        f'<div class="metric-value">{value}</div>'
        f'<div class="metric-label">{label}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

def nav_to(page: str, species: str = None, compare: list = None):
    st.session_state.page = page
    # Use a pending key — applied to the radio BEFORE it renders on the next run,
    # avoiding the "cannot modify after instantiation" error.
    st.session_state["_nav_pending"] = page
    if species is not None:
        st.session_state.sel_sp = species
    if compare is not None:
        st.session_state.compare_species = compare
    st.rerun()

# ─────────────────────────────────────────────
# Pages
# ─────────────────────────────────────────────
# ── Habitat & group filter maps ──────────────────────────────────────────────
HABITAT_FILTER = {
    "🌍 Tümü":            None,
    "🌳 Karasal":         ["Karasal"],
    "🌊 Denizel":         ["Denizel"],
    "💧 Tatlısu / Acısu": ["Tatlısu", "Acısu", "İç Su"],
    "🦆 Amfibik":         ["Amfibik"],
}

GROUP_FILTER = {
    "🔍 Tümü":         None,
    "🦜 Kuşlar":       ["Aves"],
    "🐟 Balıklar":     ["Actinopterygii", "Teleostei"],
    "🌿 Bitkiler":     ["Magnoliopsida", "Liliopsida", "Pinopsida",
                        "Polypodiopsida", "Dicotyledonae"],
    "🦟 Böcekler":     ["Insecta"],
    "🦀 Kabuklular":   ["Malacostraca", "Hexanauplia", "Maxillopoda"],
    "🐚 Yumuşakçalar": ["Gastropoda", "Bivalvia"],
    "🐾 Memeliler":    ["Mammalia"],
    "🌊 Algler":       ["Florideophyceae", "Phaeophyceae", "Chlorophyta"],
    "🪱 Diğer":        None,   # handled specially
}

# Emoji placeholder per taxonomic group
GROUP_ICON = {
    "🦜 Kuşlar": "🦜", "🐟 Balıklar": "🐟", "🌿 Bitkiler": "🌿",
    "🦟 Böcekler": "🦟", "🦀 Kabuklular": "🦀", "🐚 Yumuşakçalar": "🐚",
    "🐾 Memeliler": "🐾", "🌊 Algler": "🌊", "🪱 Diğer": "🔬", "🔍 Tümü": "🔬",
}


def _sinif_to_group(sinif: str) -> str:
    for grp, siniflar in GROUP_FILTER.items():
        if siniflar and sinif in siniflar:
            return grp
    return "🪱 Diğer"


def page_gallery(inv, df, oc):
    n_inv   = len(inv["sp_clean"].dropna().unique())
    n_gbif  = df["species"].nunique()
    n_total = len(df)
    n_inv_only = (inv["GRIIS_isInvasive"] == "Invasive").sum()

    st.markdown(
        f"""<div class="gallery-hero">
        <h1>🌿 Türkiye İstilacı Türler Atlası</h1>
        <p>Türkiye'de yabancı ve istilacı olarak kayıtlı türlerin interaktif veri atlası.<br>
        GBIF occurrence verileri, GRIIS listeleri ve iNaturalist fotoğrafları bir arada.</p>
        <div class="hero-stats">
            <div class="hero-stat">
                <div class="hero-stat-val">{n_inv:,}</div>
                <div class="hero-stat-lbl">Kayıtlı Tür</div>
            </div>
            <div class="hero-stat">
                <div class="hero-stat-val">{n_inv_only}</div>
                <div class="hero-stat-lbl">Kesin İstilacı</div>
            </div>
            <div class="hero-stat">
                <div class="hero-stat-val">{n_gbif:,}</div>
                <div class="hero-stat-lbl">GBIF Kaydı Olan Tür</div>
            </div>
            <div class="hero-stat">
                <div class="hero-stat-val">{n_total:,}</div>
                <div class="hero-stat-lbl">Toplam Occurrence</div>
            </div>
        </div>
        </div>""",
        unsafe_allow_html=True,
    )

    # ── Filters ──────────────────────────────────────────────────────────────
    f1, f2 = st.columns([1, 1])
    with f1:
        st.markdown("**Habitat / Sistem**")
        sel_habitat = st.pills(
            "habitat", list(HABITAT_FILTER.keys()),
            default="🌍 Tümü", key="gal_habitat", label_visibility="collapsed",
        )
    with f2:
        st.markdown("**Taksonomik Grup**")
        sel_group = st.pills(
            "grup", list(GROUP_FILTER.keys()),
            default="🔍 Tümü", key="gal_group", label_visibility="collapsed",
        )

    st.markdown('<hr class="sec-divider">', unsafe_allow_html=True)

    # ── Build master dataframe for gallery ───────────────────────────────────
    oc_lookup   = oc.set_index("species")["kayit"].to_dict()
    sinif_lookup = oc.set_index("species")["sinif"].to_dict()

    gdf = inv[["sp_clean","Tür","Sistem","Sınıf","Genel Adı","GRIIS_isInvasive"]].copy()
    gdf = gdf.rename(columns={
        "sp_clean": "species", "Tür": "full_name",
        "Sistem": "sistem", "Sınıf": "sinif",
        "Genel Adı": "common", "GRIIS_isInvasive": "inv_status",
    })
    gdf["kayit"] = gdf["species"].map(oc_lookup).fillna(0).astype(int)
    # Use GBIF class when available (more complete)
    gdf["sinif"] = gdf["species"].map(sinif_lookup).fillna(gdf["sinif"])
    gdf = gdf.dropna(subset=["species"])

    # Apply habitat filter
    hab_vals = HABITAT_FILTER.get(sel_habitat)
    if hab_vals:
        mask_hab = gdf["sistem"].fillna("").apply(
            lambda s: any(h in s for h in hab_vals)
        )
        gdf = gdf[mask_hab]

    # Apply group filter
    grp_vals = GROUP_FILTER.get(sel_group)
    if sel_group == "🪱 Diğer":
        known = [s for siniflar in GROUP_FILTER.values() if siniflar for s in siniflar]
        gdf = gdf[~gdf["sinif"].isin(known)]
    elif grp_vals:
        gdf = gdf[gdf["sinif"].isin(grp_vals)]

    # Sort: invasive first, then by record count
    gdf["inv_sort"] = (gdf["inv_status"] == "Invasive").astype(int)
    gdf = gdf.sort_values(["inv_sort","kayit"], ascending=[False, False]).reset_index(drop=True)

    total_shown = len(gdf)
    CARDS_PER_PAGE = 12
    total_pages = max(1, (total_shown + CARDS_PER_PAGE - 1) // CARDS_PER_PAGE)

    # Reset page when filter changes
    if "gal_last_filter" not in st.session_state or \
       st.session_state.gal_last_filter != (sel_habitat, sel_group):
        st.session_state.gal_page = 0
        st.session_state.gal_last_filter = (sel_habitat, sel_group)

    page_idx = st.session_state.gal_page
    page_idx = max(0, min(page_idx, total_pages - 1))

    page_start = page_idx * CARDS_PER_PAGE
    page_end   = page_start + CARDS_PER_PAGE
    page_df    = gdf.iloc[page_start:page_end]

    # ── Result count + load toggle ────────────────────────────────────────────
    rc1, rc2 = st.columns([5, 2])
    rc1.caption(
        f"**{total_shown:,}** tür listeleniyor "
        f"(sayfa {page_idx+1}/{total_pages})"
    )
    load_photos = rc2.toggle("📷 Fotoğrafları göster", value=True, key="gal_photos")

    # ── Card grid ─────────────────────────────────────────────────────────────
    NCOLS = 4
    rows = [page_df.iloc[i:i+NCOLS] for i in range(0, len(page_df), NCOLS)]

    for row in rows:
        cols = st.columns(NCOLS)
        for col, (_, sp) in zip(cols, row.iterrows()):
            species   = sp["species"]
            full_name = sp["full_name"]
            common    = sp["common"] if pd.notna(sp["common"]) else ""
            sistem    = sp["sistem"] if pd.notna(sp["sistem"]) else ""
            sinif_val = sp["sinif"] if pd.notna(sp["sinif"]) else ""
            kayit     = int(sp["kayit"])
            is_inv    = sp["inv_status"] == "Invasive"
            grp_icon  = GROUP_ICON.get(_sinif_to_group(sinif_val), "🔬")

            # Photo
            photo_url   = ""
            attribution = ""
            if load_photos:
                photos = fetch_inat_photos(species, n=1)
                if photos:
                    photo_url   = photos[0]["url"]
                    attribution = photos[0].get("attribution","")

            with col:
                # Image or placeholder
                if photo_url:
                    st.markdown(
                        f'<div class="sp-card-img-wrap">'
                        f'<img src="{photo_url}" loading="lazy" />'
                        f'<div class="sp-card-overlay">'
                        f'<div class="sp-card-sinif">{sinif_val}</div>'
                        f'</div></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div class="sp-card-placeholder">'
                        f'<div class="sp-ph-icon">{grp_icon}</div>'
                        f'<div>{sinif_val or species}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

                # Card body
                badges = sistem_badge(sistem)
                inv_tag = ('<span class="badge badge-red" style="font-size:.68rem">Invasive</span>'
                           if is_inv else "")
                st.markdown(
                    f'<div class="sp-card-body">'
                    f'<div class="sp-card-name">{species}</div>'
                    f'{"<div class=sp-card-common>" + common + "</div>" if common else ""}'
                    f'<div style="margin-top:4px">{badges}{inv_tag}</div>'
                    f'<div class="sp-card-footer">'
                    f'{"📍 " + f"{kayit:,}" + " GBIF kaydı" if kayit > 0 else "GBIF kaydı yok"}'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )

                if st.button("🔬 Detay", key=f"gal_btn_{species}",
                             use_container_width=True):
                    nav_to("🔬 Tür Detayı", species=species)

    # ── Pagination ────────────────────────────────────────────────────────────
    st.markdown('<hr class="sec-divider">', unsafe_allow_html=True)
    pcols = st.columns([1, 3, 1])
    with pcols[0]:
        if page_idx > 0:
            if st.button("← Önceki", use_container_width=True):
                st.session_state.gal_page = page_idx - 1
                st.rerun()
    with pcols[1]:
        st.markdown(
            f'<p style="text-align:center;color:#888;font-size:.85rem;">'
            f'Sayfa {page_idx+1} / {total_pages} '
            f'&nbsp;·&nbsp; {total_shown:,} tür</p>',
            unsafe_allow_html=True,
        )
    with pcols[2]:
        if page_idx < total_pages - 1:
            if st.button("Sonraki →", use_container_width=True):
                st.session_state.gal_page = page_idx + 1
                st.rerun()


def page_dashboard(inv, df, oc):
    st.markdown("""
    <div class="atlas-header">
        <h1>📊 Genel İstatistikler</h1>
        <p>Türkiye'deki yabancı ve istilacı türlerin GBIF occurrence verisine dayalı özet görünümü</p>
    </div>""", unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("İstilacı Tür (liste)", f"{len(inv['sp_clean'].dropna().unique()):,}", "🌱")
    with c2: metric_card("GBIF Kayıt", f"{len(df):,}", "📍")
    with c3: metric_card("Kaydı Olan Tür", f"{df['species'].nunique():,}", "🔬")
    with c4: metric_card("Familya", f"{df['family'].nunique():,}", "🌿")

    st.markdown('<hr class="sec-divider">', unsafe_allow_html=True)
    col_l, col_r = st.columns(2)

    with col_l:
        st.subheader("Sınıf Bazında Kayıt Sayısı")
        cc = (df["class"].fillna("Bilinmiyor").value_counts()
              .reset_index().rename(columns={"class": "Sınıf", "count": "Kayıt"}))
        fig = px.bar(cc.head(20), x="Kayıt", y="Sınıf", orientation="h",
                     color="Kayıt", color_continuous_scale="Greens",
                     template="plotly_white")
        fig.update_layout(yaxis={"categoryorder": "total ascending"}, showlegend=False,
                          height=480, coloraxis_showscale=False)
        fig.update_traces(marker_line_width=0)
        st.plotly_chart(fig, use_container_width=True)

    with col_r:
        st.subheader("İstilacı Listesi — Sistem Dağılımı")
        sistem_exploded = (
            inv["Sistem"].dropna()
            .str.split("|").explode().str.strip()
            .value_counts().reset_index()
            .rename(columns={"Sistem": "Sistem", "count": "Tür Sayısı"})
        )
        fig2 = px.pie(sistem_exploded, values="Tür Sayısı", names="Sistem",
                      hole=0.45, color_discrete_sequence=px.colors.qualitative.Set2,
                      template="plotly_white")
        fig2.update_traces(textposition="inside", textinfo="percent+label")
        fig2.update_layout(height=480, showlegend=True)
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<hr class="sec-divider">', unsafe_allow_html=True)
    col3, col4 = st.columns(2)

    with col3:
        st.subheader("En Çok Kaydı Olan 25 Tür")
        top = oc.head(25).copy()
        fig3 = px.bar(top, x="kayit", y="species", orientation="h",
                      color="sinif",
                      labels={"kayit": "Kayıt", "species": "Tür", "sinif": "Sınıf"},
                      template="plotly_white")
        fig3.update_layout(yaxis={"categoryorder": "total ascending"}, height=560,
                           legend=dict(orientation="h", yanchor="bottom", y=1.01))
        fig3.update_traces(marker_line_width=0)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.subheader("Yıllara Göre Kayıt Sayısı")
        ydf = df[(df["year"] >= 1950) & (df["year"] <= 2026)].copy()
        yc = ydf["year"].value_counts().sort_index().reset_index()
        yc.columns = ["Yıl", "Kayıt"]
        fig4 = px.area(yc, x="Yıl", y="Kayıt",
                       color_discrete_sequence=["#2d6a4f"],
                       template="plotly_white")
        fig4.update_traces(fillcolor="rgba(45,106,79,.2)")
        fig4.update_layout(height=380)
        st.plotly_chart(fig4, use_container_width=True)

        # Kingdom dağılımı (bonus küçük grafik)
        st.subheader("Kingdom Dağılımı")
        kd = df["kingdom"].fillna("Bilinmiyor").value_counts().reset_index()
        kd.columns = ["Kingdom", "Kayıt"]
        fig5k = px.bar(kd, x="Kingdom", y="Kayıt", color="Kingdom",
                       color_discrete_sequence=px.colors.qualitative.Pastel,
                       template="plotly_white")
        fig5k.update_layout(height=240, showlegend=False)
        st.plotly_chart(fig5k, use_container_width=True)

    st.markdown('<hr class="sec-divider">', unsafe_allow_html=True)
    st.subheader("Familyalara Göre Tür Çeşitliliği")
    fd = (df.groupby("family")["species"].nunique()
          .reset_index().rename(columns={"species": "Tür", "family": "Familya"})
          .sort_values("Tür", ascending=False).head(40))
    fig5 = px.treemap(fd, path=["Familya"], values="Tür",
                      color="Tür", color_continuous_scale="Greens",
                      template="plotly_white")
    fig5.update_layout(height=420)
    st.plotly_chart(fig5, use_container_width=True)


def page_species_list(inv, df, oc):
    st.markdown("""
    <div class="atlas-header">
        <h1>📋 İstilacı Tür Listesi</h1>
        <p>Listeden bir tür seçerek detay sayfasına gidebilirsiniz</p>
    </div>""", unsafe_allow_html=True)

    oc_lookup = oc.set_index("species")["kayit"].to_dict()
    master = inv[["Tür","sp_clean","Sistem","Sınıf","Takım","Aile","Alem",
                  "GRIIS_isInvasive","Genel Adı","Kaynak"]].copy()
    master = master.rename(columns={
        "Tür": "Bilimsel Ad (Tam)", "sp_clean": "species",
        "Sistem": "Ortam", "Sınıf": "Sınıf", "Takım": "Takım",
        "Aile": "Familya", "Alem": "Kingdom",
        "GRIIS_isInvasive": "Durum", "Genel Adı": "Genel Ad",
        "Kaynak": "Kaynak",
    })
    master["Kayıt Sayısı"] = master["species"].map(oc_lookup).fillna(0).astype(int)
    master = master.sort_values("Kayıt Sayısı", ascending=False)

    with st.expander("🔍 Filtreler", expanded=True):
        fc1, fc2, fc3, fc4, fc5, fc6 = st.columns([3,2,2,2,2,2])
        search = fc1.text_input("Ad ile ara", placeholder="örn. Ailanthus, sülün, Arion…")

        cl_opts = ["(Tümü)"] + sorted(master["Sınıf"].dropna().unique().tolist())
        sel_cl  = fc2.selectbox("Sınıf", cl_opts)

        ort_opts = ["(Tümü)"] + sorted(
            set(s.strip() for val in master["Ortam"].dropna()
                for s in str(val).split("|") if s.strip())
        )
        sel_ort = fc3.selectbox("Ortam", ort_opts)

        kingdom_opts = ["(Tümü)"] + sorted(master["Kingdom"].dropna().unique().tolist())
        sel_kingdom  = fc4.selectbox("Kingdom", kingdom_opts)

        kaynak_opts = ["(Tümü)"] + sorted(master["Kaynak"].dropna().unique().tolist())
        sel_kaynak  = fc5.selectbox("Kaynak", kaynak_opts)

        only_rec    = fc6.checkbox("Sadece kayıtlı türler", value=False)
        only_inv    = fc6.checkbox("Sadece İnvasif türler", value=False)

    view = master.copy()
    if search:
        mask = (view["Bilimsel Ad (Tam)"].str.contains(search, case=False, na=False) |
                view["Genel Ad"].fillna("").str.contains(search, case=False, na=False) |
                view["Familya"].fillna("").str.contains(search, case=False, na=False) |
                view["Sınıf"].fillna("").str.contains(search, case=False, na=False))
        view = view[mask]
    if sel_cl != "(Tümü)":
        view = view[view["Sınıf"] == sel_cl]
    if sel_ort != "(Tümü)":
        view = view[view["Ortam"].fillna("").str.contains(sel_ort, na=False)]
    if sel_kingdom != "(Tümü)":
        view = view[view["Kingdom"] == sel_kingdom]
    if sel_kaynak != "(Tümü)":
        view = view[view["Kaynak"] == sel_kaynak]
    if only_rec:
        view = view[view["Kayıt Sayısı"] > 0]
    if only_inv:
        view = view[view["Durum"].fillna("").str.contains("Invasive", na=False)]

    n_gbif = (view["Kayıt Sayısı"] > 0).sum()
    st.caption(
        f"**{len(view):,}** tür listeleniyor  —  "
        f"**{n_gbif}** tanesinin GBIF occurrence kaydı var  —  "
        f"Toplam listede **{len(inv['sp_clean'].dropna().unique()):,}** benzersiz tür "
        f"(1.031 CSV satırından 29 duplicate temizlenmiştir)"
    )

    # Interactive dataframe — multi-row selection
    display_cols = ["Bilimsel Ad (Tam)", "Genel Ad", "Ortam", "Sınıf",
                    "Familya", "Kingdom", "Durum", "Kayıt Sayısı", "Kaynak"]
    view_reset = view[display_cols].reset_index(drop=True)

    st.markdown('<p class="click-hint">👆 Tek tür seçin → Detay sayfası &nbsp;|&nbsp; '
                'Birden fazla tür seçin → Karşılaştırma sayfası</p>',
                unsafe_allow_html=True)

    event = st.dataframe(
        view_reset,
        use_container_width=True,
        height=500,
        selection_mode="multi-row",
        on_select="rerun",
        key="species_table",
    )

    selected_rows = event.selection.rows if hasattr(event, "selection") else []
    if selected_rows:
        sel_species_list = [view.iloc[i]["species"] for i in selected_rows]
        sel_names_list   = [view.iloc[i]["Bilimsel Ad (Tam)"] for i in selected_rows]

        if len(selected_rows) == 1:
            col_a, col_b = st.columns([4, 1])
            col_a.info(f"Seçilen: **{sel_names_list[0]}**")
            if col_b.button("🔬 Tür Detayına Git →", type="primary", use_container_width=True):
                nav_to("🔬 Tür Detayı", species=sel_species_list[0])
        else:
            col_a, col_b = st.columns([4, 1])
            col_a.info(f"**{len(selected_rows)} tür seçildi:** " +
                       ", ".join(f"*{n}*" for n in sel_names_list[:5]) +
                       ("…" if len(sel_names_list) > 5 else ""))
            if col_b.button("⚖️ Karşılaştırmaya Git →", type="primary", use_container_width=True):
                nav_to("⚖️ Tür Karşılaştırma", compare=sel_species_list)


def page_species_detail(inv, df, oc, offline_map):
    st.markdown("""
    <div class="atlas-header">
        <h1>🔬 Tür Detayı</h1>
        <p>Seçili türün GBIF verileri, fotoğrafları, literatür bilgisi ve yönetim notları</p>
    </div>""", unsafe_allow_html=True)

    all_sp = sorted(inv["sp_clean"].dropna().unique().tolist())
    default_idx = 0
    if st.session_state.sel_sp and st.session_state.sel_sp in all_sp:
        default_idx = all_sp.index(st.session_state.sel_sp)

    selected = st.selectbox("Tür seçin (yazarak arama yapabilirsiniz)", all_sp,
                             index=default_idx, key="sp_detail_select")
    st.session_state.sel_sp = selected

    # Master list metadata
    inv_row = inv[inv["sp_clean"] == selected]
    inv_meta = inv_row.iloc[0] if not inv_row.empty else None

    sp_df    = df[df["species"] == selected]
    has_gbif = len(sp_df) > 0

    # speciesKey for API calls
    species_key = None
    if has_gbif and "speciesKey" in sp_df.columns:
        sk = sp_df["speciesKey"].dropna().values
        if len(sk) > 0:
            species_key = int(sk[0])

    # Header row
    sistem_html = sistem_badge(inv_meta["Sistem"] if inv_meta is not None else "")
    risk_val    = str(inv_meta.get("GRIIS_isInvasive","")) if inv_meta is not None else ""
    risk_html   = risk_badge(risk_val)

    kaynak_val = str(inv_meta.get("Kaynak","")) if inv_meta is not None else ""
    kaynak_badge = f'<span class="badge badge-purple">{kaynak_val}</span>' if kaynak_val and kaynak_val != "nan" else ""

    st.markdown(
        f'<p class="sp-italic">{selected}</p>'
        f'{sistem_html} {risk_html} {kaynak_badge}',
        unsafe_allow_html=True,
    )

    # Taxonomy strip
    if inv_meta is not None:
        tc = st.columns(6)
        for col, (lbl, key) in zip(tc, [
            ("Kingdom","Alem"), ("Şube","Şube"),
            ("Sınıf","Sınıf"), ("Takım","Takım"), ("Familya","Aile"), ("Kaynak","Kaynak"),
        ]):
            val = str(inv_meta.get(key,"")) if pd.notna(inv_meta.get(key,"")) else "—"
            col.metric(lbl, val if val not in ("","nan") else "—")

    st.markdown('<hr class="sec-divider">', unsafe_allow_html=True)

    # GBIF metrics
    valid_c = sp_df.dropna(subset=["decimalLatitude","decimalLongitude"])
    yr_str  = "—"
    if sp_df["year"].notna().any():
        yr_str = f"{int(sp_df['year'].min())} – {int(sp_df['year'].max())}"

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Toplam GBIF Kaydı",     f"{len(sp_df):,}" if has_gbif else "0")
    m2.metric("Koordinatlı Kayıt",     f"{len(valid_c):,}" if has_gbif else "0")
    m3.metric("Yıl Aralığı",           yr_str)
    m4.metric("İl/Konum Çeşitliliği",
              str(sp_df["stateProvince"].nunique()) if has_gbif else "0")

    tab_map, tab_photos, tab_papers, tab_edit, tab_chart = st.tabs([
        "🗺️ Harita", "📷 Fotoğraflar", "📚 Makaleler", "✏️ Bilgi Düzenle", "📊 Grafik"
    ])

    # ── Harita ──
    with tab_map:
        if not has_gbif:
            st.warning("Bu tür için GBIF Türkiye occurrence kaydı bulunmuyor.")
        elif valid_c.empty:
            st.warning("Koordinatlı kayıt yok.")
        else:
            plot_df = valid_c if len(valid_c) <= 3000 else valid_c.sample(3000, random_state=42)
            if len(valid_c) > 3000:
                st.caption(f"⚠️ {len(valid_c):,} kayıttan 3000 tanesi gösteriliyor.")
            fig = map_fig(plot_df, title=f"{selected}", offline=offline_map)
            if fig:
                st.plotly_chart(fig, use_container_width=True)

    # ── Fotoğraflar ──
    with tab_photos:
        st.markdown("#### Tür Fotoğrafları")
        st.caption("Fotoğraflar iNaturalist'ten otomatik olarak çekilmektedir.")
        with st.spinner("Fotoğraflar yükleniyor…"):
            photos = fetch_inat_photos(selected)

        if not photos:
            st.info("Bu tür için iNaturalist'te fotoğraf bulunamadı.")
        else:
            cols = st.columns(3)
            for i, ph in enumerate(photos):
                with cols[i % 3]:
                    st.image(ph["url"], use_container_width=True)
                    attrib = ph.get("attribution","")
                    if attrib:
                        st.caption(attrib[:80])

            wiki = photos[0].get("wikipedia_url","")
            if wiki:
                st.markdown(f"[🌐 Wikipedia'da görüntüle]({wiki})")

        # iNaturalist link
        inat_url = f"https://www.inaturalist.org/taxa/search?q={selected.replace(' ','+')}"
        st.markdown(f"[🔗 iNaturalist'te ara]({inat_url})", unsafe_allow_html=False)

    # ── Makaleler ──
    with tab_papers:
        st.markdown("#### Bilimsel Makaleler")
        st.caption("Semantic Scholar'dan otomatik olarak çekilen açık erişim makaleleri.")

        col_q, col_btn = st.columns([4, 1])
        query_override = col_q.text_input(
            "Arama sorgusu", value=f"{selected} invasive",
            key=f"sq_{selected}", label_visibility="collapsed"
        )

        with st.spinner("Makaleler aranıyor…"):
            papers = fetch_semantic_papers(selected)

        if not papers:
            st.info("Makale bulunamadı. Semantic Scholar'da bağlantı sorunu olabilir.")
        else:
            for p in papers:
                title   = p.get("title","Başlık yok")
                year    = p.get("year","")
                authors = ", ".join(a.get("name","") for a in p.get("authors",[])[:4])
                if len(p.get("authors",[])) > 4:
                    authors += " et al."
                abstract = p.get("abstract","") or ""
                if len(abstract) > 280:
                    abstract = abstract[:280] + "…"

                # Build link
                ext_ids  = p.get("externalIds",{}) or {}
                doi      = ext_ids.get("DOI","")
                pdf_info = p.get("openAccessPdf") or {}
                pdf_url  = pdf_info.get("url","")
                paper_url = (f"https://doi.org/{doi}" if doi else
                             pdf_url if pdf_url else
                             p.get("url",""))

                link_html = f' <a href="{paper_url}" target="_blank">[Makaleye git →]</a>' if paper_url else ""

                st.markdown(
                    f'<div class="paper-card">'
                    f'<div class="paper-title">{title}{link_html}</div>'
                    f'<div class="paper-meta">{year} · {authors}</div>'
                    f'{"<div class=paper-abstract>" + abstract + "</div>" if abstract else ""}'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        ss_url = f"https://www.semanticscholar.org/search?q={selected.replace(' ','+')}&sort=Relevance"
        st.markdown(f"[🔗 Semantic Scholar'da tüm makaleler]({ss_url})")

        gs_url = f"https://scholar.google.com/scholar?q={selected.replace(' ','+')}"
        st.markdown(f"[🔗 Google Scholar'da ara]({gs_url})")

    # ── Bilgi Düzenle ──
    with tab_edit:
        detail = get_detail(selected)

        if inv_meta is not None and not detail.get("notes"):
            for db_key, inv_key in [
                ("notes",                "Özet"),
                ("common_name",          "Genel Adı"),
                ("distribution_notes",   "Yerler"),
                ("management",           "Genel Yönetim Bilgisi"),
                ("introduction_pathway", "Genel Giriş Yolu Bilgisi"),
                ("impact_ecological",    "Genel Etki Bilgisi"),
                ("references_text",      "Kaynak"),
                ("risk_category",        "GRIIS_isInvasive"),
                ("habitat",              "Sistem"),
            ]:
                if detail.get(db_key, "") == "" and pd.notna(inv_meta.get(inv_key,"")):
                    v = str(inv_meta.get(inv_key,"")).strip()
                    if v and v != "nan":
                        detail[db_key] = v

        st.markdown("#### Tür Bilgilerini Düzenle")
        if detail.get("updated_at"):
            st.caption(f"Son güncelleme: **{detail['updated_at']}**")

        new = {}
        r1, r2 = st.columns(2)
        new["turkish_name"] = r1.text_input("Türkçe Adı",  detail.get("turkish_name",""))
        new["common_name"]  = r2.text_input("Yaygın Adı",  detail.get("common_name",""))

        r3, r4, r5 = st.columns(3)
        new["origin"] = r3.text_input("Menşei (Köken)", detail.get("origin",""))

        risk_default = detail.get("risk_category","")
        risk_idx = RISK_OPTS.index(risk_default) if risk_default in RISK_OPTS else 0
        new["risk_category"] = r4.selectbox("İstilacı Durumu", RISK_OPTS, index=risk_idx)

        pw_default = detail.get("introduction_pathway","")
        pw_idx = next((i for i,o in enumerate(PATHWAY_OPTS) if o and pw_default and o in pw_default), 0)
        new["introduction_pathway"] = r5.selectbox("Giriş Yolu", PATHWAY_OPTS, index=pw_idx)

        hab_default = detail.get("habitat","")
        hab_idx = next((i for i,o in enumerate(HABITAT_OPTS) if o and hab_default and o in hab_default), 0)
        new["habitat"] = st.selectbox("Yaşam Alanı / Ortam", HABITAT_OPTS, index=hab_idx)

        st.markdown("**Etkiler**")
        ec1, ec2, ec3 = st.columns(3)
        new["impact_ecological"] = ec1.text_area("Ekolojik Etki", detail.get("impact_ecological",""), height=110)
        new["impact_economic"]   = ec2.text_area("Ekonomik Etki", detail.get("impact_economic",""),  height=110)
        new["impact_health"]     = ec3.text_area("Sağlık Etkisi", detail.get("impact_health",""),    height=110)

        new["management"] = st.text_area("Mücadele / Yönetim", detail.get("management",""), height=90)

        fc1, fc2 = st.columns(2)
        new["first_record_turkey"] = fc1.text_input("Türkiye'de İlk Kayıt", detail.get("first_record_turkey",""))
        new["distribution_notes"]  = fc2.text_input("Dağılım / Yerler",     detail.get("distribution_notes",""))

        new["notes"]           = st.text_area("Özet / Açıklama", detail.get("notes",""),           height=90)
        new["references_text"] = st.text_area("Kaynaklar",        detail.get("references_text",""), height=80)

        if st.button("💾 Kaydet", type="primary"):
            save_detail(selected, new)
            st.success("✅ Kaydedildi!")
            st.rerun()

    # ── Grafik ──
    with tab_chart:
        if not has_gbif:
            st.info("Bu tür için occurrence kaydı bulunmuyor.")
        else:
            col_g1, col_g2 = st.columns(2)
            with col_g1:
                if sp_df["year"].notna().any():
                    ydf = sp_df[sp_df["year"].between(1900,2026)]["year"].value_counts().sort_index().reset_index()
                    ydf.columns = ["Yıl","Kayıt"]
                    st.plotly_chart(
                        px.bar(ydf, x="Yıl", y="Kayıt",
                               title="Yıllara Göre Gözlem",
                               color_discrete_sequence=["#2d6a4f"],
                               template="plotly_white"),
                        use_container_width=True,
                    )
            with col_g2:
                if "basisOfRecord" in sp_df.columns:
                    bdf = sp_df["basisOfRecord"].value_counts().reset_index()
                    bdf.columns = ["Kayıt Tipi","Sayı"]
                    st.plotly_chart(
                        px.pie(bdf, values="Sayı", names="Kayıt Tipi",
                               title="Kayıt Tipi Dağılımı", hole=0.35,
                               color_discrete_sequence=px.colors.sequential.Greens_r,
                               template="plotly_white"),
                        use_container_width=True,
                    )

            if "stateProvince" in sp_df.columns:
                prov = sp_df["stateProvince"].value_counts().head(15).reset_index()
                prov.columns = ["İl","Kayıt"]
                st.plotly_chart(
                    px.bar(prov, x="Kayıt", y="İl", orientation="h",
                           title="İllere Göre Kayıt Sayısı",
                           color="Kayıt", color_continuous_scale="Greens",
                           template="plotly_white").update_layout(
                               coloraxis_showscale=False,
                               yaxis={"categoryorder":"total ascending"}),
                    use_container_width=True,
                )


def page_map(inv, df, offline_map):
    st.markdown("""
    <div class="atlas-header">
        <h1>🗺️ Occurrence Haritası</h1>
        <p>GBIF'teki tüm Türkiye kayıtlarının coğrafi dağılımı</p>
    </div>""", unsafe_allow_html=True)

    with st.expander("⚙️ Filtreler", expanded=True):
        fc1, fc2, fc3, fc4 = st.columns([2,2,2,2])
        class_opts = ["(Tümü)"] + sorted(df["class"].dropna().unique().tolist())
        sel_class  = fc1.selectbox("Sınıf", class_opts)

        sistem_opts = ["(Tümü)"] + sorted(
            set(s.strip() for v in inv["Sistem"].dropna()
                for s in str(v).split("|") if s.strip())
        )
        sel_ort = fc2.selectbox("Ortam (Sistem)", sistem_opts)

        yr_min   = int(df["year"].min()) if df["year"].notna().any() else 1950
        yr_max   = int(df["year"].max()) if df["year"].notna().any() else 2026
        yr_range = fc3.slider("Yıl", yr_min, yr_max, (2000, yr_max))

        max_pts = fc4.select_slider("Max. Nokta", [500,1000,2000,5000,10000], value=2000)

    if sel_ort != "(Tümü)":
        ort_species = set(
            inv[inv["Sistem"].fillna("").str.contains(sel_ort, na=False)]["sp_clean"].dropna()
        )
        filtered = df[df["species"].isin(ort_species)]
    else:
        filtered = df

    if sel_class != "(Tümü)":
        filtered = filtered[filtered["class"] == sel_class]
    filtered = filtered[
        filtered["year"].between(yr_range[0], yr_range[1], inclusive="both") | filtered["year"].isna()
    ]

    coords = filtered.dropna(subset=["decimalLatitude","decimalLongitude"])
    total  = len(coords)
    st.caption(f"{total:,} koordinatlı kayıt — gösterilen: {min(total,max_pts):,}")

    if total == 0:
        st.warning("Filtrelerle eşleşen koordinatlı kayıt bulunamadı.")
        return

    plot_df = coords.sample(min(max_pts, total), random_state=42)
    fig = map_fig(plot_df, title="Occurrence Noktaları (Örneklenmiş)", offline=offline_map)
    if fig:
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<hr class="sec-divider">', unsafe_allow_html=True)
    st.subheader("Filtredeki Sınıf Dağılımı")
    cb = (filtered["class"].fillna("Bilinmiyor").value_counts()
          .head(15).reset_index().rename(columns={"class":"Sınıf","count":"Kayıt"}))
    st.plotly_chart(
        px.bar(cb, x="Kayıt", y="Sınıf", orientation="h",
               color="Kayıt", color_continuous_scale="Greens",
               template="plotly_white").update_layout(coloraxis_showscale=False),
        use_container_width=True,
    )


def page_compare(df):
    st.markdown("""
    <div class="atlas-header">
        <h1>⚖️ Tür Karşılaştırma</h1>
        <p>En fazla 10 türün GBIF kayıtlarını yan yana karşılaştırın</p>
    </div>""", unsafe_allow_html=True)

    all_sp = sorted(df["species"].dropna().unique().tolist())

    # Pre-populate from species list navigation (only valid species)
    pre = [s for s in st.session_state.compare_species if s in all_sp]
    if not pre:
        pre = all_sp[:3] if len(all_sp) >= 3 else all_sp

    selected = st.multiselect("Karşılaştırılacak türler (max 10)",
                               all_sp, max_selections=10, default=pre)
    if not selected:
        st.info("En az bir tür seçin.")
        return

    sub      = df[df["species"].isin(selected)]
    col_l, col_r = st.columns(2)

    with col_l:
        cnt = sub.groupby("species").size().reset_index(name="Kayıt").sort_values("Kayıt",ascending=False)
        st.plotly_chart(
            px.bar(cnt, x="species", y="Kayıt", color="species",
                   title="Toplam Kayıt Sayısı", template="plotly_white"
                   ).update_layout(showlegend=False),
            use_container_width=True,
        )
    with col_r:
        yp = (sub[sub["year"].between(1950,2026)]
              .groupby(["year","species"]).size().reset_index(name="Kayıt"))
        st.plotly_chart(
            px.line(yp, x="year", y="Kayıt", color="species",
                    title="Yıllara Göre Gözlem Trendi",
                    labels={"year":"Yıl","species":"Tür"},
                    template="plotly_white"),
            use_container_width=True,
        )

    if "basisOfRecord" in sub.columns:
        basis = sub.groupby(["species","basisOfRecord"]).size().reset_index(name="Kayıt")
        st.plotly_chart(
            px.bar(basis, x="species", y="Kayıt", color="basisOfRecord",
                   barmode="stack", title="Kayıt Tipi Dağılımı",
                   labels={"basisOfRecord":"Kayıt Tipi","species":"Tür"},
                   template="plotly_white"),
            use_container_width=True,
        )

    # Province heatmap for selected species
    if "stateProvince" in sub.columns:
        prov = (sub.dropna(subset=["stateProvince"])
                .groupby(["species","stateProvince"]).size().reset_index(name="Kayıt"))
        if not prov.empty:
            pivot = prov.pivot(index="stateProvince", columns="species", values="Kayıt").fillna(0)
            fig_h = px.imshow(pivot, title="İl × Tür Isı Haritası",
                              color_continuous_scale="Greens",
                              aspect="auto", template="plotly_white")
            fig_h.update_layout(height=max(300, len(pivot)*22))
            st.plotly_chart(fig_h, use_container_width=True)


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────
def main():
    init_db()

    if not os.path.exists(INV_CSV):
        st.error(f"İstilacı türler listesi bulunamadı: {INV_CSV}")
        st.stop()

    inv = load_inv_list()
    df  = load_gbif(inv)
    oc  = occurrence_counts(df)

    # ── Sidebar ──
    st.sidebar.markdown("""
    <div style="text-align:center; padding: 10px 0 6px 0;">
        <div style="font-size:2.5rem;">🌿</div>
        <div style="font-size:1.1rem; font-weight:800; letter-spacing:.02em;">
            Türkiye İstilacı<br>Türler Atlası
        </div>
        <div style="font-size:.75rem; opacity:.7; margin-top:3px;">
            GBIF · GRIIS · iNaturalist
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.sidebar.markdown("---")

    # Apply any pending programmatic navigation BEFORE the radio renders.
    # (Modifying a widget key after instantiation raises StreamlitAPIException.)
    if "_nav_pending" in st.session_state:
        st.session_state["sidebar_nav"] = st.session_state["_nav_pending"]
        del st.session_state["_nav_pending"]

    page = st.sidebar.radio(
        "Sayfa", PAGES, label_visibility="collapsed",
        key="sidebar_nav",
    )
    # User clicked sidebar manually → update our page state
    if page != st.session_state.page:
        st.session_state.page = page

    st.sidebar.markdown("---")
    st.sidebar.markdown("**Harita Modu**")
    offline_map = st.sidebar.toggle(
        "Çevrimdışı (internet gerektirmez)", value=False,
        help="Açık: Türkiye sınırları gösterilir, uydu/sokak haritası olmaz.",
    )

    st.sidebar.markdown("---")
    n_inv   = len(inv["sp_clean"].dropna().unique())
    n_gbif  = df["species"].nunique()
    n_total = len(df)
    st.sidebar.markdown(
        f"""
        <div style="font-size:.82rem; line-height:1.9; opacity:.9;">
        📋 <b>{n_inv:,}</b> tür listede<br>
        📍 <b>{n_gbif:,}</b> türün GBIF kaydı var<br>
        📦 <b>{n_total:,}</b> toplam kayıt<br>
        ⚠️ <b>187</b> kesin istilacı (GRIIS)<br>
        <br>
        <span style="font-size:.72rem; opacity:.7;">
        1.031 CSV satırından 29 duplicate<br>
        temizlenerek 1.002 benzersiz tür
        </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Route ──
    current = st.session_state.page
    if current == "🏠 Galeri":
        page_gallery(inv, df, oc)
    elif current == "📊 Genel İstatistikler":
        page_dashboard(inv, df, oc)
    elif current == "📋 Tür Listesi":
        page_species_list(inv, df, oc)
    elif current == "🔬 Tür Detayı":
        page_species_detail(inv, df, oc, offline_map)
    elif current == "🗺️ Occurrence Haritası":
        page_map(inv, df, offline_map)
    elif current == "⚖️ Tür Karşılaştırma":
        page_compare(df)


if __name__ == "__main__":
    main()
