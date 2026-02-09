# Dapr Setup Guide for Kubernetes

This guide details how to install and configure Dapr on your Kubernetes cluster (Minikube for local development, and DigitalOcean Kubernetes for cloud deployment).

## 1. Install Dapr CLI

First, install the Dapr CLI on your local machine.

**Windows (using PowerShell):**

```powershell
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.ps1 -UseBasicParsing | Invoke-Expression
```

**macOS/Linux (using Homebrew):**

```bash
brew install dapr/dapr/dapr-cli
```

**Other methods:** Refer to the [official Dapr documentation](https://docs.dapr.io/getting-started/install-dapr-cli/).

Verify the installation:

```bash
dapr --version
```

## 2. Initialize Dapr on Kubernetes

Once the Dapr CLI is installed and your `kubectl` is configured to connect to your Kubernetes cluster (Minikube or DOKS), initialize Dapr. This will install the Dapr control plane components onto your cluster.

```bash
dapr init -k
```

This command will:
*   Install the Dapr control plane (sidecar injector, actor runtime, etc.).
*   Create the `dapr-system` namespace.
*   Deploy a Dapr Redis component for state management (you can replace this later).
*   Deploy a Dapr Zipkin component for tracing.

Verify Dapr installation:

```bash
kubectl get pods -n dapr-system
dapr status -k
```

You should see Dapr system pods running.

## 3. Deploy Dapr Components

Deploy the Dapr components (pub/sub, bindings, secret store) that you've defined for your application. These are located in `phase5/k8s/dapr-components/`.

```bash
kubectl apply -f phase5/k8s/dapr-components/kafka-pubsub.yaml
kubectl apply -f phase5/k8s/dapr-components/cron-binding.yaml
kubectl apply -f phase5/k8s/dapr-components/secret-store.yaml
```

**Important:** Before deploying the `kafka-pubsub.yaml`, ensure you have created the `kafka-secrets` Kubernetes secret as described in `KAFKA-SETUP.md` and updated the `YOUR-REDPANDA-BROKERS` placeholder in `kafka-pubsub.yaml`.

## 4. Enable Dapr for your Services

To enable Dapr for your application services (backend, recurring-task-service, notification-service), you need to add specific annotations to their Deployment configurations.

You've already done this in your Helm templates (e.g., `backend-deployment.yaml`, `recurring-task-deployment.yaml`, `notification-deployment.yaml`):

```yaml
      annotations:
        dapr.io/enabled: "true"
        dapr.io/app-id: "your-app-id" # e.g., "backend", "recurring-task-service"
        dapr.io/app-port: "your-app-port" # The port your application listens on (e.g., 8000 for FastAPI, 3000 for new services)
        dapr.io/app-protocol: "http"
```

When these deployments are applied to Kubernetes, the Dapr sidecar injector will automatically inject a Dapr sidecar container next to your application container. This sidecar handles all Dapr building block interactions (pub/sub, state management, etc.), abstracting them away from your application code.

## 5. Local Development with Dapr on Minikube

For local development, ensure Minikube is running:

```bash
minikube start
```

Then follow steps 1-4. You can then deploy your services to Minikube:

```bash
# Example for backend
kubectl apply -f phase5/helm/todo-chatbot-v2/templates/backend-deployment.yaml
kubectl apply -f phase5/helm/todo-chatbot-v2/templates/backend-service.yaml
# ... and similarly for other services
```

To run a Dapr-enabled service locally (e.g., for debugging) without deploying to Kubernetes:

```bash
dapr run --app-id backend --app-port 8000 --dapr-http-port 3500 --components-path ./phase5/k8s/dapr-components -- python backend/main.py
```
*Note: This local `dapr run` command is useful for quick testing, but for full Minikube integration, deploying via Kubernetes YAMLs is preferred.*

This comprehensive guide should help you get Dapr up and running with your application.
