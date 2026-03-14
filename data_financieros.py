"""
Obtiene puntos de interés financieros (bancos, cajeros, aseguradoras) en Venezuela
vía Overpass API (OpenStreetMap) y los devuelve como DataFrame.
"""
import json
import urllib.request
import urllib.parse
import pandas as pd

# Bbox Venezuela (sur, oeste, norte, este) aprox.
BBOX_VE = (1.0, -74.0, 13.0, -59.0)
OVERPASS_URL = "https://overpass-api.de/api/interpreter"


def _overpass_query(query: str) -> dict:
    """Ejecuta una consulta Overpass y devuelve el JSON."""
    data = urllib.parse.urlencode({"data": query}).encode("utf-8")
    req = urllib.request.Request(OVERPASS_URL, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _parse_nodes(elements: list, tipo: str, name_key: str = "name", operator_key: str = "operator") -> list[dict]:
    """Convierte nodos de Overpass en filas con lat, lon, tipo, nombre, operador."""
    rows = []
    for el in elements:
        if el.get("type") != "node" or "lat" not in el or "lon" not in el:
            continue
        tags = el.get("tags") or {}
        name = (tags.get(name_key) or tags.get("brand") or tags.get(operator_key) or "").strip()
        operator = (tags.get(operator_key) or tags.get("brand") or name or "").strip()
        rows.append({
            "lat": el["lat"],
            "lon": el["lon"],
            "tipo": tipo,
            "nombre": name or "Sin nombre",
            "operador": operator or name or "—",
        })
    return rows


def fetch_servicios_financieros() -> pd.DataFrame:
    """
    Consulta Overpass para bancos, cajeros, aseguradoras y centros de salud en Venezuela.
    Devuelve un DataFrame con columnas: lat, lon, tipo, nombre, operador.
    """
    south, west, north, east = BBOX_VE
    # Bancos, ATMs, seguros, salud (hospital/clínica) y farmacias
    query = f"""
    [out:json][timeout:120];
    (
      node["amenity"="bank"]({south},{west},{north},{east});
      node["amenity"="atm"]({south},{west},{north},{east});
      node["office"="insurance"]({south},{west},{north},{east});
      node["amenity"="hospital"]({south},{west},{north},{east});
      node["amenity"="clinic"]({south},{west},{north},{east});
      node["healthcare"="hospital"]({south},{west},{north},{east});
      node["healthcare"="clinic"]({south},{west},{north},{east});
      node["amenity"="pharmacy"]({south},{west},{north},{east});
    );
    out body;
    """
    data = _overpass_query(query)
    elements = data.get("elements") or []
    rows = []
    for el in elements:
        if el.get("type") != "node" or "lat" not in el or "lon" not in el:
            continue
        tags = el.get("tags") or {}
        tipo = None
        if tags.get("amenity") == "bank":
            tipo = "banco"
        elif tags.get("amenity") == "atm":
            tipo = "cajero"
        elif tags.get("office") == "insurance":
            tipo = "aseguradora"
        elif tags.get("amenity") == "hospital" or tags.get("healthcare") == "hospital":
            tipo = "hospital"
        elif tags.get("amenity") == "clinic" or tags.get("healthcare") == "clinic":
            tipo = "clinica"
        elif tags.get("amenity") == "pharmacy":
            tipo = "farmacia"
        if tipo is None:
            continue
        name = (tags.get("name") or tags.get("brand") or tags.get("operator") or "").strip()
        operator = (tags.get("operator") or tags.get("brand") or name or "").strip()
        rows.append({
            "lat": el["lat"],
            "lon": el["lon"],
            "tipo": tipo,
            "nombre": name or "Sin nombre",
            "operador": operator or name or "—",
        })
    return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["lat", "lon", "tipo", "nombre", "operador"])
