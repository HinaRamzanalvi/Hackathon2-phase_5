import os
import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from sqlmodel import Session, create_engine, select
from dapr.clients import DaprClient
import sys

# Adjust the path to import models and database configurations
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'backend'))
from models.task import Task
from database.config import DATABASE_URL

# Dapr configurations
DAPR_PUBSUB_NAME = os.getenv("DAPR_PUBSUB_NAME", "kafka-pubsub")
TASK_EVENTS_TOPIC = os.getenv("TASK_EVENTS_TOPIC", "task-events")
REMINDERS_TOPIC = os.getenv("REMINDERS_TOPIC", "reminders")

# Database setup
engine = create_engine(DATABASE_URL)

def get_session():
    with Session(engine) as session:
        yield session

def calculate_next_occurrence(task: Task) -> Optional[datetime]:
    if not task.due_date or not task.recurrence_pattern:
        return None

    current_due_date = task.due_date
    next_due_date = None

    if task.recurrence_pattern == "daily":
        next_due_date = current_due_date + timedelta(days=1)
    elif task.recurrence_pattern == "weekly":
        next_due_date = current_due_date + timedelta(weeks=1)
    elif task.recurrence_pattern == "monthly":
        # Simple monthly recurrence: add one month, keep day the same
        # This might need more sophisticated logic for end-of-month cases
        next_month = current_due_date.month % 12 + 1
        next_year = current_due_date.year + (current_due_date.month // 12)
        next_due_date = current_due_date.replace(year=next_year, month=next_month)
    
    return next_due_date

def create_next_recurring_task(session: Session, completed_task: Task):
    next_due_date = calculate_next_occurrence(completed_task)
    if not next_due_date:
        return

    # Calculate next reminder time if applicable
    next_reminder_time = None
    if completed_task.reminder_time and completed_task.due_date:
        time_difference = completed_task.due_date - completed_task.reminder_time
        next_reminder_time = next_due_date - time_difference

    new_task = Task(
        user_id=completed_task.user_id,
        title=completed_task.title,
        description=completed_task.description,
        priority=completed_task.priority,
        tags=completed_task.tags,
        due_date=next_due_date,
        reminder_time=next_reminder_time,
        recurrence_pattern=completed_task.recurrence_pattern,
        parent_task_id=completed_task.id, # Link to the task it recurs from
        completed=False # New recurring task is not completed
    )
    session.add(new_task)
    session.commit()
    session.refresh(new_task)
    print(f"Created next recurring task: {new_task.title} due on {new_task.due_date}")

    # Publish task created event for the new task
    with DaprClient() as d:
        task_event_data = {
            "event_type": "created",
            "task_id": new_task.id,
            "user_id": new_task.user_id,
            "task_data": new_task.dict(),
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
        d.publish_event(
            pubsub_name=DAPR_PUBSUB_NAME,
            topic_name=TASK_EVENTS_TOPIC,
            data=json.dumps(task_event_data),
            data_content_type='application/json',
        )
        print(f"Published 'created' event for new recurring task {new_task.id}")


def process_task_event(event_data: Dict[str, Any]):
    """Processes incoming task events."""
    event_type = event_data.get("event_type")
    task_id = event_data.get("task_id")
    # user_id = event_data.get("user_id") # Not directly used here, but could be for other logic

    if event_type == "completed":
        with next(get_session()) as session:
            task = session.get(Task, task_id)
            if task and task.recurrence_pattern and task.completed:
                print(f"Processing completed recurring task: {task.title}")
                create_next_recurring_task(session, task)
    
    # Logic for handling other event types can be added here if needed by this service

def main():
    print("Recurring Task Service Started...")
    from dapr.ext.fastapi import DaprApp
    from fastapi import FastAPI, Request

    app = FastAPI()
    dapr_app = DaprApp(app)

    @app.post(f"/{TASK_EVENTS_TOPIC}")
    async def task_event_subscriber(request: Request):
        data = await request.json()
        print(f"Received task event: {data}")
        process_task_event(data)
        return {"status": "SUCCESS"}
    
    # Run the FastAPI app
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000) # Dapr sidecar expects app on port 3000

if __name__ == "__main__":
    main()
