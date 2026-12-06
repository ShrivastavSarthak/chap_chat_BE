import json
from datetime import datetime, timezone
from langchain_core.tools import tool


@tool
async def get_current_time(timezone_name:str = "UTC")->str:
    """Returns the current UTC date and time for the requested timezone."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    return json.dumps({"timezone":timezone_name, "current_time":now})

