"""
Dashboard Streamlit: resumen, tendencias, sentimiento, alertas.
Ejecutar: streamlit run dashboards/app.py
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
import streamlit as st
from config.settings import PROCESSED_DIR, ANALYZED_DIR, ensure_dirs

st.set_page_config(page_title="Mercado Asegurador - Sentimiento", layout="wide")
ensure_dirs()

# Datos desde Parquet
def load_data():
    try:
        path = PROCESSED_DIR / "posts_unified.parquet"
        if not path.exists():
            path = ANALYZED_DIR / "sentiment_scores.parquet"
        if path.exists():
            return pd.read_parquet(path)
    except Exception as e:
        st.warning(f"No hay datos aún o error de lectura: {e}")
    return None

df = load_data()

st.title("Scraper Twitter/Reddit - Análisis de sentimiento (mercado asegurador AR)")

if df is not None and len(df) > 0:
    st.metric("Total posts", len(df))
    if "sentiment_label" in df.columns:
        st.subheader("Distribución de sentimiento")
        counts = df["sentiment_label"].value_counts()
        st.bar_chart(counts)
    if "created_utc" in df.columns:
        df["created_utc"] = pd.to_datetime(df["created_utc"], errors="coerce")
        st.subheader("Posts por fecha")
        daily = df.set_index("created_utc").resample("D").size()
        st.line_chart(daily.rename("posts"))
    st.subheader("Muestra de datos")
    st.dataframe(df.head(50), use_container_width=True)
else:
    st.info("Ejecutá el pipeline diario (python -m scheduling.daily_job) para cargar datos.")
