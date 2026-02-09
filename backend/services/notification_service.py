import os
import json
from typing import Dict, Any
from dapr.clients import DaprClient
from datetime import datetime
import sys

# Adjust the path to import database configurations
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'backend'))
from database.config import DATABASE_URL

# Dapr configurations
DAPR_PUBSUB_NAME = os.getenv("DAPR_PUBSUB_NAME", "kafka-pubsub")
REMINDERS_TOPIC = os.getenv("REMINDERS_TOPIC", "reminders")

def send_notification(reminder_data: Dict[str, Any]):
    """
    Simulates sending a notification based on reminder data.
    In a real application, this would integrate with a notification service.
    """
    task_id = reminder_data.get("task_id")
    user_id = reminder_data.get("user_id")
    title = reminder_data.get("title")
    due_at = reminder_data.get("due_at")
    remind_at = reminder_data.get("remind_at")

    print(f"--- NOTIFICATION ---")
    print(f"To User: {user_id}")
    print(f"Task ID: {task_id}")
    print(f"Title: {title}")
    print(f"Due At: {due_at}")
    print(f"Remind At: {remind_at}")
    print(f"--------------------")


def process_reminder_event(event_data: Dict[str, Any]):
    """Processes incoming reminder events."""
    print(f"Received reminder event: {event_data}")
    # In a real scenario, you'd add logic here to check if the reminder is due
    # For this example, we'll assume the event is triggered when it's time to remind.
    send_notification(event_data)


def main():
    print("Notification Service Started...")
    from dapr.ext.fastapi import DaprApp
    from fastapi import FastAPI, Request

    app = FastAPI()
    dapr_app = DaprApp(app)

    @app.post(f"/{REMINDERS_TOPIC}")
    async def reminder_event_subscriber(request: Request):
        data = await request.json()
        print(f"Received reminder from Dapr: {data}")
        process_reminder_event(data)
        return {"status": "SUCCESS"}
    
    # Run the FastAPI app
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000) # Dapr sidecar expects app on port 3000

if __name__ == "__main__":
    main()
