import sys 
from plyer import notification
message=sys.argv[1]
notification.notify(
    title="Reminder",
    message=message,
    app_name="MCP Reminder",
    timeout=10
)