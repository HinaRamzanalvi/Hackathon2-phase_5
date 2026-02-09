# Todo AI Chatbot - Phase V: Advanced Cloud Deployment

This document outlines the implementation and deployment details for Phase V of the Todo AI Chatbot, focusing on advanced features, event-driven architecture with Kafka and Dapr, and cloud deployment on DigitalOcean Kubernetes.

## Current Status (Phase IV Completed)

*   ✅ Frontend: Next.js 16 with Better Auth, containerized
*   ✅ Backend: FastAPI with Gemini API integration and MCP SDK, containerized
*   ✅ Database: Neon Serverless PostgreSQL (external)
*   ✅ Local Deployment: Running on Minikube with Helm charts
*   ✅ Docker Images: Built and tested locally
*   ✅ Basic Features: Add, Delete, Update, View, Mark Complete tasks

## Phase V Overview

Phase V introduces significant enhancements:

*   **Advanced Features:** Priorities, Tags, Search, Filter, Sort, Recurring Tasks, Due Dates, Reminders.
*   **Event-Driven Architecture:** Utilizes Apache Kafka (via Redpanda Cloud) for asynchronous communication between services.
*   **Dapr Integration:** Leverages Dapr building blocks for Pub/Sub, Secrets Management, and Bindings, abstracting distributed systems complexities.
*   **Cloud Deployment:** Production deployment on DigitalOcean Kubernetes (DOKS) with Helm charts, HPA, and Ingress.
*   **CI/CD:** Automated build and deployment pipeline using GitHub Actions.

## Project Structure (Phase V Additions)

```
phase5/
├── backend/
│   ├── main.py (updated with Kafka publishing)
│   ├── services/
│   │   ├── recurring_task_service.py (new)
│   │   └── notification_service.py (new)
│   ├── models/
│   │   └── task.py (updated schema)
│   └── requirements.txt (add dapr-sdk)
├── k8s/
│   ├── dapr-components/
│   │   ├── kafka-pubsub.yaml
│   │   ├── cron-binding.yaml
│   │   └── secret-store.yaml
│   ├── services/
│   │   ├── recurring-task-deployment.yaml
│   │   └── notification-deployment.yaml
│   └── production/
│       ├── ingress-loadbalancer.yaml
│       └── hpa.yaml
├── helm/
│   └── todo-chatbot-v2/
│       ├── values-production.yaml
│       ├── values.yaml
│       └── templates/ (updated Helm templates for all services and infrastructure)
├── .github/
│   └── workflows/
│       └── deploy.yml (CI/CD pipeline)
├── docker/
│   ├── recurring-task.Dockerfile
│   └── notification.Dockerfile
├── docs/
│   ├── KAFKA-SETUP.md
│   ├── DAPR-SETUP.md
│   ├── DOKS-DEPLOYMENT.md
│   ├── ARCHITECTURE-v2.md
│   └── README-PHASE5.md (this file)
```

## Key Implementations

### Database Schema Updates

The `tasks` table has been extended with new columns for `priority`, `tags`, `due_date`, `reminder_time`, `recurrence_pattern`, and `parent_task_id`. A new `task_events` table is introduced for auditing and event sourcing.

### MCP Tools Updates

The AI Agent's capabilities have been significantly enhanced:

*   **Existing Tools Modified:** `add_task`, `list_tasks`, `update_task` now support new fields.
*   **New Tools Added:** `search_tasks` (full-text search), `filter_tasks` (by priority, tags, date range), `sort_tasks` (by various criteria).

### Event-Driven Architecture with Kafka (Redpanda Cloud)

*   **Kafka Topics:**
    *   `task-events`: Publishes all CRUD operations on tasks.
    *   `reminders`: Publishes events for scheduled task reminders.
    *   `task-updates`: (Optional, for real-time client sync).
*   **New Services:**
    *   **Recurring Task Service:** Consumes `task-events`, creates next occurrences for recurring tasks.
    *   **Notification Service:** Consumes `reminders`, sends notifications.

### Dapr Integration

Dapr is used to abstract Kafka and other distributed system concerns:

*   **Pub/Sub:** `kafka-pubsub` component for seamless event publishing/consumption.
*   **Secrets Management:** `kubernetes-secrets` component to securely manage credentials.
*   **Bindings:** `reminder-cron` (cron binding) to trigger scheduled checks.

### Kubernetes Deployment (Minikube & DigitalOcean)

*   **Minikube:** Used for local development and testing Dapr integration.
*   **DigitalOcean Kubernetes (DOKS):** Production environment with:
    *   External Ingress with LoadBalancer.
    *   Horizontal Pod Autoscaling (HPA) for Frontend and Backend.
    *   Production-grade resource limits, readiness, and liveness probes.
    *   All services (Frontend, Backend, Recurring Task, Notification) deployed with Dapr sidecars.

### CI/CD Pipeline (GitHub Actions)

An automated pipeline (`.github/workflows/deploy.yml`) is configured to:

1.  Trigger on `push` to the `main` branch.
2.  Build Docker images for all services.
3.  Push images to Docker Hub.
4.  Deploy updated Helm charts to the DOKS cluster.

## Setup and Deployment

Refer to the following detailed documentation for setup and deployment:

*   [KAFKA-SETUP.md](docs/KAFKA-SETUP.md): Setting up Redpanda Cloud and Kafka topics.
*   [DAPR-SETUP.md](docs/DAPR-SETUP.md): Installing and configuring Dapr on Kubernetes.
*   [DOKS-DEPLOYMENT.md](docs/DOKS-DEPLOYMENT.md): Deploying the application to DigitalOcean Kubernetes.
*   [ARCHITECTURE-v2.md](docs/ARCHITECTURE-v2.md): Detailed architectural overview.

---

**Note:** Remember to replace placeholder values like Docker Hub usernames, domain names, and API keys in configuration files and Helm charts before deployment. Ensure Kubernetes secrets for `DATABASE_URL`, `OPENAI_API_KEY`, and Kafka credentials are created in your cluster.
