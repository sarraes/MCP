from mcp.server.fastmcp import FastMCP
import os
import json

mcp = FastMCP(name="flightInfo")

FLIGHTS_PATH = os.path.join(os.path.dirname(__file__), "flights.json")

# --- Helper pour charger les vols ---
def _load_flights():
    with open(FLIGHTS_PATH, "r", encoding="utf-8") as f:
        return json.load(f).get("flights", [])

# --- Resource exposée ---
@mcp.resource("flights://today")
def flights_resource():
    """Resource qui expose la liste des vols du jour."""
    with open(FLIGHTS_PATH, "r", encoding="utf-8") as f:
        return f.read()

# --- Tool 1 : Trouver un vol par numéro ---
@mcp.tool()
def find_flight(flight_number: str) -> str:
    flights = _load_flights()
    for flight in flights:
        if flight.get("flight_number", "").upper() == flight_number.upper():
            return f"""✈️ Vol {flight["flight_number"]} ({flight["airline"]})
{flight["departure_city"]} → {flight["arrival_city"]}
Départ : {flight["departure_time"]} | Arrivée : {flight["arrival_time"]}
Statut : {flight["status"]}"""
    return f"Vol {flight_number} non trouvé aujourd'hui."

# --- Tool 2 : Vols vers une destination ---
@mcp.tool()
def flights_to(destination: str) -> str:
    flights = _load_flights()
    matches = [f for f in flights if destination.lower() in f["arrival_city"].lower()]
    if not matches:
        return f"Aucun vol trouvé vers {destination.title()} aujourd'hui."
    result = f"Vols vers {destination.title()} ({len(matches)} trouvé(s)) :\n\n"
    for f in matches:
        result += f"• {f['flight_number']} ({f['airline']}) → {f['arrival_city']} à {f['arrival_time']} – {f['status']}\n"
    return result.strip()

# --- Tool 3 : Filtrer par statut (texte lisible) ---
@mcp.tool()
def filter_by_status(status: str) -> str:
    flights = _load_flights()
    matches = [f for f in flights if f["status"].lower() == status.lower()]
    if not matches:
        return f"Aucun vol trouvé avec le statut '{status}'."
    
    result = f"✈️ Vols avec statut '{status}' aujourd'hui :\n\n"
    for f in matches:
        result += f"• {f['flight_number']} ({f['airline']})\n"
        result += f"  {f['departure_city']} → {f['arrival_city']}\n"
        result += f"  Départ : {f['departure_time']} | Arrivée : {f['arrival_time']}\n"
        result += f"  Statut : {f['status']}\n\n"
    return result.strip()

# --- Tool 4 : Logique métier personnalisée (texte lisible) ---
@mcp.tool()
def custom_logic(items: list) -> str:
    """Vols retardés au départ de Londres, format lisible."""
    matches = [f for f in items if f.get("status", "").lower() == "retardé" and f.get("departure_city", "").lower() == "paris"]
    if not matches:
        return "Aucun vol retardé au départ de Londres."
    
    result = "✈️ Vols retardés au départ de Londres :\n\n"
    for f in matches:
        result += f"• {f['flight_number']} ({f['airline']})\n"
        result += f"  {f['departure_city']} → {f['arrival_city']}\n"
        result += f"  Départ : {f['departure_time']} | Arrivée : {f['arrival_time']}\n"
        result += f"  Statut : {f['status']}\n\n"
    return result.strip()

# --- Lancer le serveur MCP ---
if __name__ == "__main__":
    mcp.run(transport="stdio")
