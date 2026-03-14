"""
Mapa de servicios financieros y salud en Venezuela.
Vistas: por estado, pines, círculos y mapa de calor.
"""
import streamlit as st
import pandas as pd
import json
import urllib.request

st.set_page_config(
    page_title="Mapa Servicios Financieros | Actuarial Cortex",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Datos desde Overpass (con cache) ---
@st.cache_data(ttl=3600)
def cargar_datos():
    from data_financieros import fetch_servicios_financieros
    return fetch_servicios_financieros()

@st.cache_data(ttl=86400)
def cargar_geojson_venezuela():
    """Carga GeoJSON de estados de Venezuela (Natural Earth)."""
    url = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_1_states_provinces.geojson"
    with urllib.request.urlopen(url, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    features = [f for f in data.get("features", []) if (f.get("properties") or {}).get("ADM0_A3") == "VEN" or (f.get("properties") or {}).get("adm0_a3") == "VEN"]
    for f in features:
        p = f.get("properties") or {}
        p["name"] = (p.get("NAME") or p.get("name") or "").strip().upper()
        f["properties"] = p
    return {"type": "FeatureCollection", "features": features}


# --- Sidebar: filtros ---
st.sidebar.markdown("### Filtros")

try:
    df = cargar_datos()
except Exception as e:
    st.error(f"No se pudieron cargar los datos: {e}")
    st.stop()

if df.empty:
    st.warning("No se encontraron puntos en OpenStreetMap para Venezuela. Pruebe más tarde.")
    st.stop()

# Mostrar solo un tipo a la vez: bancos, cajeros, aseguradoras o centros de salud
tipos_disponibles = []
if "banco" in df["tipo"].values:
    tipos_disponibles.append("Bancos")
if "cajero" in df["tipo"].values:
    tipos_disponibles.append("Cajeros automáticos")
if "aseguradora" in df["tipo"].values:
    tipos_disponibles.append("Aseguradoras")
if "hospital" in df["tipo"].values or "clinica" in df["tipo"].values:
    tipos_disponibles.append("Hospitales y clínicas")
if "farmacia" in df["tipo"].values:
    tipos_disponibles.append("Farmacias")
if not tipos_disponibles:
    tipos_disponibles = ["Bancos", "Cajeros automáticos", "Aseguradoras", "Hospitales y clínicas", "Farmacias"]

tipo_elegido = st.sidebar.radio(
    "Qué mostrar",
    options=tipos_disponibles,
    key="tipo_servicio",
)
# Mapear a valor interno (hospitales y clínicas = dos tipos en uno)
tipo_map = {
    "Bancos": "banco",
    "Cajeros automáticos": "cajero",
    "Aseguradoras": "aseguradora",
    "Hospitales y clínicas": "salud",
    "Farmacias": "farmacia",
}
tipo_interno = tipo_map.get(tipo_elegido, "banco")
if tipo_interno == "salud":
    df_f = df[df["tipo"].isin(("hospital", "clinica"))].copy()
else:
    df_f = df[df["tipo"] == tipo_interno].copy()

# Filtro por entidad: solo el multiselect correspondiente al tipo elegido
selected_banks = []
selected_insurers = []
if tipo_interno == "salud":
    # Opcional: filtrar por nombre de centro (búsqueda libre o multiselect de nombres)
    pass
elif tipo_interno == "banco":
    bancos = sorted(df_f["operador"].dropna().unique().tolist())
    bancos = [b for b in bancos if (b or "").strip()]
    selected_banks = st.sidebar.multiselect(
        "Filtrar por banco (vacío = todos)",
        options=bancos,
        default=[],
        key="banks",
    )
    if selected_banks:
        df_f = df_f[df_f["operador"].isin(selected_banks)]
elif tipo_interno == "aseguradora":
    aseguradoras = sorted(df_f["operador"].dropna().unique().tolist())
    aseguradoras = [a for a in aseguradoras if (a or "").strip()]
    selected_insurers = st.sidebar.multiselect(
        "Filtrar por aseguradora (vacío = todas)",
        options=aseguradoras,
        default=[],
        key="insurers",
    )
    if selected_insurers:
        df_f = df_f[df_f["operador"].isin(selected_insurers)]
# Para cajeros no hay filtro por entidad (o se podría añadir por operador si OSM lo tiene)

st.sidebar.markdown("---")
st.sidebar.caption("[Actuarial Cortex](https://actuarial-cortex.pages.dev/) — Observatorio")

# --- Selector de vista ---
vista = st.radio(
    "Tipo de mapa",
    ["Por estado", "Pines", "Círculos", "Mapa de calor"],
    horizontal=True,
    key="vista",
)

# --- Título ---
st.title(f"Mapa de {tipo_elegido.lower()} — Venezuela")
st.caption(f"Solo {tipo_elegido.lower()} (OpenStreetMap). Use la barra lateral para filtrar por entidad.")
st.markdown(f"**{len(df_f)}** puntos mostrados.")

# --- Vista por puntos: pines, círculos o heatmap ---
if vista in ("Pines", "Círculos", "Mapa de calor"):
    import folium
    from folium.plugins import HeatMap

    m = folium.Map(location=[8, -66], zoom_start=5, tiles="OpenStreetMap", control_scale=True)

    if vista == "Mapa de calor":
        heat_data = [[row["lat"], row["lon"], 1] for _, row in df_f.iterrows()]
        HeatMap(heat_data, min_opacity=0.35, max_zoom=14, radius=25, blur=20,
                gradient={0.2: "blue", 0.4: "lime", 0.6: "yellow", 0.8: "orange", 1.0: "red"}).add_to(m)
    else:
        colores = {"banco": "blue", "cajero": "green", "aseguradora": "orange", "hospital": "red", "clinica": "darkred", "farmacia": "purple"}
        for _, row in df_f.iterrows():
            color = colores.get(row["tipo"], "gray")
            popup = f"<b>{row['tipo'].upper()}</b><br>{row['nombre']}<br>Operador: {row['operador']}"
            if vista == "Círculos":
                folium.CircleMarker(
                    location=[row["lat"], row["lon"]],
                    radius=6,
                    popup=popup,
                    tooltip=row["nombre"],
                    color="#333",
                    fill=True,
                    fill_color=color,
                    fill_opacity=0.7,
                    weight=1,
                ).add_to(m)
            else:
                folium.Marker(
                    location=[row["lat"], row["lon"]],
                    popup=popup,
                    tooltip=row["nombre"],
                    icon=folium.Icon(color=color, icon="info-sign"),
                ).add_to(m)

    st.components.v1.html(m._repr_html_(), height=550)

# --- Vista por estado (choropleth) ---
else:
    import pydeck as pdk
    import geopandas as gpd
    from shapely.geometry import Point

    geojson = cargar_geojson_venezuela()
    gdf = gpd.GeoDataFrame.from_features(geojson["features"], crs="EPSG:4326")
    if "NAME" in gdf.columns:
        gdf["name"] = gdf["NAME"].fillna("").astype(str).str.strip().str.upper()
    else:
        gdf["name"] = gdf.get("name", "").fillna("").astype(str).str.strip().str.upper()

    # Puntos filtrados
    points = gpd.GeoDataFrame(
        df_f,
        geometry=[Point(x, y) for x, y in zip(df_f["lon"], df_f["lat"])],
        crs="EPSG:4326",
    )
    points = points.to_crs(gdf.crs)
    join = gpd.sjoin(points, gdf[["geometry", "name"]], how="left", predicate="within")
    counts = join.groupby("name", dropna=False).size().reindex(gdf["name"], fill_value=0).astype(int)

    gdf["count"] = gdf["name"].map(counts).fillna(0).astype(int)
    max_count = max(gdf["count"].max(), 1)
    gdf["pct_norm"] = (gdf["count"] / max_count).clip(0, 1) ** 0.4  # suavizado

    geojson_out = json.loads(gdf.to_json())
    for f in geojson_out["features"]:
        p = f["properties"]
        p["count"] = int(p.get("count", 0))
        p["pct_norm"] = round(float(p.get("pct_norm", 0)), 3)

    layer = pdk.Layer(
        "GeoJsonLayer",
        geojson_out,
        get_fill_color="[5 + 235*(1-properties.pct_norm), 35 + 213*(1-properties.pct_norm), 75 + 180*(1-properties.pct_norm)]",
        get_line_color=[30, 50, 80],
        line_width_min_pixels=1.2,
        pickable=True,
        auto_highlight=True,
    )
    view = pdk.ViewState(latitude=8, longitude=-66, zoom=4.2, pitch=0)
    tooltip = {"html": "<b>{name}</b><br>Puntos: {count}", "style": {"backgroundColor": "#1a365d", "color": "white", "fontSize": "13px"}}
    deck = pdk.Deck(layers=[layer], initial_view_state=view, map_style="road", tooltip=tooltip)
    st.pydeck_chart(deck)

st.caption("Actuarial Cortex — Observatorio.")
