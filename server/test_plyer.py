from plyer import notification
import time

print("Attempting to send notification...")
try:
    notification.notify(
        title="Test Notification",
        message="This is a test notification from Plyer.",
        app_name="TestApp",
        timeout=10
    )
    print("Notification command sent.")
except Exception as e:
    print(f"Error sending notification: {e}")
    import traceback
    traceback.print_exc()

print("Script finished.")
