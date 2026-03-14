# Mapa de servicios financieros y salud — Venezuela

Aplicación del **Observatorio** de Actuarial Cortex que muestra en mapa interactivo la ubicación de **bancos**, **cajeros automáticos**, **aseguradoras** y **hospitales y clínicas** en Venezuela usando datos de **OpenStreetMap** (Overpass API).

## Funcionalidades

- **Una capa a la vez:** elija solo bancos, solo cajeros, solo aseguradoras o solo hospitales y clínicas.
- **Filtros:** por banco o por aseguradora cuando aplique; hospitales y clínicas se muestran todos (o se puede filtrar por nombre en futuras versiones).
- **Vista 1 — Pines (Folium):** marcadores por punto, color por tipo (azul=banco, verde=cajero, naranja=aseguradora, rojo=hospital/clínica).
- **Vista 2 — Círculos (Folium):** mismos puntos como círculos coloreados.
- **Vista 3 — Mapa de calor (Folium):** densidad de puntos.
- **Vista 4 — Por estado (Pydeck):** choropleth por estado venezolano (cantidad de puntos por estado).

## Requisitos

- Python 3.10+
- Ver `requirements.txt`

## Ejecución local

```bash
cd apps/mapa-servicios-financieros
pip install -r requirements.txt
streamlit run app.py
```

Abre en el navegador la URL que indique Streamlit (por defecto http://localhost:8501).

## Despliegue y embedding

Se puede desplegar en **Streamlit Cloud** o **Hugging Face Spaces** (SDK Streamlit) apuntando al directorio y a `app.py`.

Para **mostrar la app embebida** en la página del Observatorio (sin salir del sitio):

1. Despliegue la app y anote la URL (ej. `https://su-app.streamlit.app`).
2. En la página **Observatorio** del sitio (`observatorio.qmd`), edite el `src` del iframe y ponga esa URL + `?embed=true` (ej. `https://su-app.streamlit.app/?embed=true`).
3. La carpeta `.streamlit/config.toml` ya deja la app preparada para ser embebida (CORS y headless).

## Datos

- Fuente: [OpenStreetMap](https://www.openstreetmap.org/) vía [Overpass API](https://overpass-api.de/).
- Etiquetas: `amenity=bank`, `amenity=atm`, `office=insurance`, `amenity=hospital`, `amenity=clinic`, `healthcare=hospital`, `healthcare=clinic`.
- Los datos se cachean 1 hora para no saturar la API.

## Otras capas que se podrían añadir (OSM)

- **Farmacias** (`amenity=pharmacy`) — útil para seguros de salud y cobertura territorial.
- **Colegios y universidades** (`amenity=school`, `amenity=university`) — educación y demografía.
- **Bomberos y defensa civil** (`amenity=fire_station`) — riesgo y cobertura.
- **Oficinas de gobierno** (`office=government`) — trámites y servicios públicos.

## Enlace

Parte del [Observatorio](https://actuarial-cortex.pages.dev/observatorio.html) de [Actuarial Cortex](https://actuarial-cortex.pages.dev/).
