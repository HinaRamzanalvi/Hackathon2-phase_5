# Todo AI Chatbot Architecture (Phase V)

This document describes the evolved architecture of the Todo AI Chatbot after implementing Phase V features, focusing on event-driven patterns with Kafka, Dapr integration, and cloud deployment on DigitalOcean Kubernetes.

## 1. High-Level Overview

The system now adopts a microservices-oriented, event-driven architecture. The core application (Frontend, Backend) is augmented by new services for recurring tasks and notifications, all communicating asynchronously via Kafka (managed by Redpanda Cloud) and leveraging Dapr for simplified inter-service communication and external system integration.

```mermaid
graph TD
    User(User) --> Frontend(Frontend - Next.js)
    Frontend -- REST/HTTP --> Backend(Backend - FastAPI + Dapr Sidecar)
    Backend -- Pub/Sub (Dapr/Kafka) --> KafkaTopics(Kafka Topics - Redpanda Cloud)

    KafkaTopics -- task-events --> RecurringTaskService(Recurring Task Service - FastAPI + Dapr Sidecar)
    KafkaTopics -- reminders --> NotificationService(Notification Service - FastAPI + Dapr Sidecar)

    RecurringTaskService -- Creates new tasks --> Database(Neon Serverless PostgreSQL)
    NotificationService -- Sends reminders --> ExternalNotification(External Notification Service - e.g., Email/SMS API)

    subgraph Kubernetes Cluster (DigitalOcean Kubernetes)
        subgraph Dapr Control Plane
            DaprSidecarInjector
            DaprPlacement
            DaprOperator
        end

        subgraph Applications
            Frontend
            Backend
            RecurringTaskService
            NotificationService
        end

        subgraph Dapr Components
            KafkaPubSub(kafka-pubsub)
            ReminderCron(reminder-cron)
            K8sSecrets(kubernetes-secrets)
        end
    end

    Database -.-> Backend
    Database -.-> RecurringTaskService
```

## 2. Component Breakdown

### 2.1. Frontend (Next.js 16)

*   **Technology:** Next.js 16, React, TypeScript.
*   **Purpose:** User interface for task management. Interacts with the Backend API.
*   **Deployment:** Containerized, deployed on DOKS. Scaled via HPA.

### 2.2. Backend (FastAPI)

*   **Technology:** FastAPI, Python, SQLModel, Dapr SDK.
*   **Purpose:** Core API for CRUD operations on tasks, user authentication, and AI chatbot integration.
*   **Event Publishing:** Now publishes events (`task-events`, `reminders`) to Kafka via Dapr's Pub/Sub building block upon task creation, updates, completion, and deletion.
*   **MCP Tools:** Extends MCP tools to include advanced features like priorities, tags, search, filter, and sort.
*   **Deployment:** Containerized, deployed on DOKS with a Dapr sidecar. Scaled via HPA.

### 2.3. Recurring Task Service (New - FastAPI)

*   **Technology:** FastAPI, Python, SQLModel, Dapr SDK.
*   **Purpose:** Consumes `task-events` from Kafka. When a recurring task is marked complete, it calculates and creates the next occurrence in the database.
*   **Dapr Integration:** Uses Dapr's Pub/Sub for consuming events and potentially for publishing new "task created" events.
*   **Deployment:** Containerized, deployed on DOKS with a Dapr sidecar.

### 2.4. Notification Service (New - FastAPI)

*   **Technology:** FastAPI, Python, SQLModel, Dapr SDK.
*   **Purpose:** Consumes `reminders` events from Kafka. When a reminder event is received, it triggers a notification (e.g., logging to console, in a real scenario, sending email/SMS).
*   **Dapr Integration:** Uses Dapr's Pub/Sub for consuming events. Could use Dapr's Bindings (e.g., `cron`) to periodically check for due reminders if the reminder logic isn't purely event-driven.
*   **Deployment:** Containerized, deployed on DOKS with a Dapr sidecar.

### 2.5. Kafka (Redpanda Cloud)

*   **Technology:** Redpanda Cloud (Kafka-compatible).
*   **Purpose:** Central message broker for asynchronous communication between services.
*   **Topics:**
    *   `task-events`: Carries events related to task lifecycle changes (created, updated, completed, deleted).
    *   `reminders`: Carries events for scheduled task reminders.
    *   `task-updates` (Optional): Could be used for real-time synchronization of task lists across connected frontend clients via WebSockets.

### 2.6. DigitalOcean Kubernetes (DOKS)

*   **Purpose:** Managed Kubernetes cluster for hosting all application components.
*   **Networking:** DigitalOcean Load Balancer provides external access via Ingress.
*   **Scaling:** Horizontal Pod Autoscalers (HPA) automatically adjust replica counts based on CPU utilization.

### 2.7. Dapr (Distributed Application Runtime)

*   **Purpose:** Simplifies building microservices by providing common building blocks for distributed applications.
*   **Building Blocks Used:**
    *   **Pub/Sub:** Abstracting Kafka for event publishing and subscription.
    *   **Secrets Management:** Securely accessing Kafka and database credentials from Kubernetes secrets.
    *   **Bindings (Cron):** (Potentially used by Notification Service) for scheduled tasks.
    *   **Service Invocation:** (Implicitly used) for internal service-to-service communication.
*   **Deployment:** Dapr control plane runs within the DOKS cluster, and sidecars are injected into application pods.

### 2.8. Neon Serverless PostgreSQL

*   **Technology:** Fully managed, serverless PostgreSQL database.
*   **Purpose:** Persistent storage for tasks, user data, and other application-related information.

### 2.9. CI/CD (GitHub Actions)

*   **Purpose:** Automates the build, push, and deployment process.
*   **Workflow:** Triggers on push to `main` branch, builds Docker images, pushes to Docker Hub, and deploys updated Helm charts to DOKS.

## 3. Data Flow Example: Completing a Recurring Task

1.  **User Action:** User marks a recurring task as "completed" in the Frontend.
2.  **API Call:** Frontend calls the Backend's `/tasks/{task_id}/complete` endpoint.
3.  **Backend Processing:**
    *   Backend updates the task status in Neon DB.
    *   Backend publishes a "completed" event to the `task-events` Kafka topic via its Dapr sidecar.
    *   If the task has a `reminder_time`, the Backend also publishes a `reminders` event to the `reminders` Kafka topic via its Dapr sidecar.
4.  **Recurring Task Service:**
    *   The Recurring Task Service, subscribed to `task-events`, consumes the "completed" event.
    *   It detects the `recurrence_pattern` and calculates the `next_due_date` and `next_reminder_time`.
    *   It creates a new task entry in the Neon DB for the next occurrence, linking it to the parent task.
    *   (Optional) It could publish a "created" event for the new recurring task.
5.  **Notification Service:**
    *   The Notification Service, subscribed to `reminders`, consumes the reminder event.
    *   It processes the event and simulates (or actually sends) a notification to the user.
6.  **Frontend Update:** The Frontend might poll for updates, or a future `task-updates` Kafka topic could be used for real-time updates via WebSockets.

This revised architecture provides scalability, resilience, and extensibility, allowing for easier integration of future features and services.
