# Scraper Twitter/Reddit con Análisis de Sentimiento – Mercado Asegurador Argentino (2026)

Sistema de extracción de datos desde Reddit (y opcionalmente Twitter/X), procesamiento, análisis de sentimiento en español y dashboard, según la especificación técnica para monitoreo de menciones sobre extorsión y prácticas del sector asegurador en Argentina.

## Requisitos

- **Python 3.11+**
- Red: acceso a Reddit (y opcionalmente Twitter si se habilita)

## Instalación

```bash
cd insurance-extortion-scraper
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate   # Linux/Mac
pip install -r requirements.txt
```

Opcional para mejor cobertura en español (sentimiento):

```bash
pip install pysentimiento
```

Opcional para usar ScrapiReddit en lugar del fallback por requests:

```bash
pip install scrapi-reddit
```

## Estructura del proyecto

- **config/** – Keywords, fuentes, umbrales de sentimiento y `settings.py`
- **scrapers/** – Reddit (ScrapiReddit o fallback requests), Twitter (stub)
- **processing/** – Limpieza de texto, deduplicación (SimHash), validadores
- **analysis/** – Sentimiento (VADER + pysentimiento), detección de tendencias, alertas
- **storage/** – Checkpoint, SQLite, Parquet
- **scheduling/** – Pipeline diario (`daily_job`), health checker
- **dashboards/** – App Streamlit

## Uso

### Ejecutar pipeline diario (scraping + procesamiento + análisis)

```bash
# Desde la raíz del proyecto (insurance-extortion-scraper)
python -m scheduling.daily_job
```

Se obtienen datos de Reddit (últimas ~26 h), se normalizan, deduplican, analizan con VADER (y pysentimiento si está instalado) y se guardan en:

- `data/raw/reddit/YYYY/MM/DD/posts.jsonl`
- SQLite en `data/scraper.db`
- `data/processed/posts_unified.parquet`
- `data/analyzed/sentiment_scores.parquet`

### Programar ejecución diaria (02:00 ART)

**Windows (Task Scheduler):** Crear tarea que ejecute `python -m scheduling.daily_job` con inicio en la carpeta del proyecto, diaria a las 02:00.

**Linux/Mac (cron):**

```bash
0 2 * * * cd /ruta/insurance-extortion-scraper && python -m scheduling.daily_job >> logs/daily.log 2>&1
```

### Dashboard

```bash
streamlit run dashboards/app.py
```

Abrir http://localhost:8501.

### Health check

```bash
python -m scheduling.health_checker
```

### Docker

```bash
docker-compose build
docker-compose run --rm scraper
# Dashboard (perfil ui):
docker-compose --profile ui up dashboard
```

## Reddit

- **Sin API key:** se usa ScrapiReddit si está instalado, o un fallback con la API JSON pública de Reddit (`/r/subreddit/search.json`).
- Subreddits por defecto: `argentina`, `merval`. Búsquedas definidas en `config/keywords.json`.

## Twitter/X

- Por defecto **deshabilitado** (baja viabilidad en 2026 y requisitos de mantenimiento altos). El módulo existe como stub; ver especificación sección 3 para alternativas (Nitter, agregadores, Bluesky/Mastodon).

## Consideraciones legales y éticas

- Respetar `robots.txt` y límites de tasa (delays configurados).
- Uso interno y análisis agregado; no redistribución masiva de contenido crudo.
- Anonimización de autores (hash) en la capa procesada.
- Twitter/X: términos de servicio actuales desaconsejan scraping automatizado; evaluar riesgo legal antes de habilitar.

## Licencia y autoría

Proyecto de uso interno / educativo. Adaptado a la especificación técnica proporcionada.
