import json
import os
from fastmcp import FastMCP

# Chemin vers le fichier JSON
JSON_PATH = os.path.join(os.path.dirname(__file__), "conferences.json")

# Création du serveur MCP
mcp = FastMCP("Conference Assistant")

# -----------------------
# Tool 1 : lister toutes les conférences
# -----------------------
@mcp.tool()
async def list_conferences() -> str:
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    conferences = data.get("conferences", [])
    if not conferences:
        return "No conferences found."
    return "\n".join([f"- {c['name']} ({c['start_date']} to {c['end_date']})" for c in conferences])

# -----------------------
# Tool 2 : détails d'une conférence
# -----------------------
@mcp.tool()
async def get_conference_details(name: str) -> str:
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    conferences = data.get("conferences", [])
    matches = [c for c in conferences if name.lower() in c['name'].lower()]

    if not matches:
        return f"Conference '{name}' not found."
    if len(matches) > 1:
        return f"Multiple conferences found matching '{name}'. Please be more specific."

    c = matches[0]
    return (
        f"Name: {c['name']}\n"
        f"Theme: {c['theme']}\n"
        f"Location: {c['location']}\n"
        f"Dates: {c['start_date']} to {c['end_date']}\n"
        f"Description: {c['description']}"
    )

# -----------------------
# Tool 3 : lister les sessions d'une conférence
# -----------------------
@mcp.tool()
async def list_sessions(conference_name: str) -> str:
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    conferences = data.get("conferences", [])
    matches = [c for c in conferences if conference_name.lower() in c['name'].lower()]

    if not matches:
        return f"Conference '{conference_name}' not found."
    if len(matches) > 1:
        return f"Multiple conferences found matching '{conference_name}'. Please be more specific."

    sessions = matches[0].get("sessions", [])
    if not sessions:
        return f"No sessions found for conference '{matches[0]['name']}'."

    result = []
    for s in sessions:
        result.append(
            f"- {s['title']} ({s['start_time']} - {s['end_time']}) in {s['room']}\n"
            f"  Topic: {s['topic']}"
        )
    return "\n".join(result)

# -----------------------
# Tool 4 : logique métier personnalisée
# -----------------------
@mcp.tool()
async def filter_conferences_by_theme_or_date(theme: str = None, start_date=None, end_date=None) -> str:
    """
    Filtre les conférences par thème et/ou plage de dates.
    """
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    conferences = data.get("conferences", [])
    filtered = conferences

    if theme:
        filtered = [c for c in filtered if theme.lower() in c['theme'].lower()]
    if start_date:
        filtered = [c for c in filtered if c['start_date'] >= start_date]
    if end_date:
        filtered = [c for c in filtered if c['end_date'] <= end_date]

    if not filtered:
        return "Aucune conférence ne correspond aux critères."

    return "\n".join([f"- {c['name']} ({c['start_date']} to {c['end_date']}) - Theme: {c['theme']}" for c in filtered])

# -----------------------
# Lancement du serveur MCP
# -----------------------
if __name__ == "__main__":
    mcp.run(transport="stdio")
