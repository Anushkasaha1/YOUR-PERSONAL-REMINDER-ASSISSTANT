from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("weather")

# constants
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "weather-app/1.0"

async def get_nws_response(url: str) -> dict[str, Any]:
    """Make a request to the NWS API with proper error handling"""  
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/geo+json"
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, follow_redirects=True)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise Exception(f"Error fetching data from NWS API: {e}")

def format_alert(feature: dict) -> str:
    """Format an alert feature into a readable string"""
    props = feature["properties"]
    return (
        f"Alert: {props.get('headline', 'No headline')}\n"
        f"Severity: {props.get('severity', 'Unknown')}\n"
        f"Urgency: {props.get('urgency', 'Unknown')}\n"
        f"Event: {props.get('event', 'Unknown')}\n"
        f"Description: {props.get('description', 'No description')}\n"
        f"Instruction: {props.get('instruction', 'No instructions')}\n"
        f"Onset: {props.get('onset', 'Unknown')}\n"
        f"Expires: {props.get('expires', 'Unknown')}"
    )

@mcp.tool()
async def get_alerts(state: str) -> str:
    """Get active weather alerts for a given state (e.g., 'CA', 'NY')
    Args:
        state: The state to get alerts for (e.g., 'CA', 'NY')
    Returns:
        A string containing the active weather alerts for the given state
    """
    # Clean the state input
    state = state.strip().upper()
    
    # Build URL
    grid_url = f"{NWS_API_BASE}/alerts/active/area/{state}"
    
    # Fetch data
    data = await get_nws_response(grid_url)

    if not data or "features" not in data:
        return "No active weather alerts."
    if not data["features"]:
        return "No active weather alerts."

    alerts = [format_alert(feature) for feature in data["features"]]
    return "\n\n".join(alerts)