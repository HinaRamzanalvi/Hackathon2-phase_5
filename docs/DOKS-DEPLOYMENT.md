# DigitalOcean Kubernetes (DOKS) Deployment Guide

This guide provides step-by-step instructions for deploying the Todo AI Chatbot to a DigitalOcean Kubernetes (DOKS) cluster, including Dapr integration and production-grade configurations.

## 1. Create a DigitalOcean Kubernetes Cluster

1.  **Sign up for DigitalOcean:** If you don't have an account, sign up at [DigitalOcean](https://www.digitalocean.com/). You may use the provided $200 free credit.
2.  **Create a Kubernetes Cluster:**
    *   Log in to your DigitalOcean account.
    *   Navigate to the "Kubernetes" section in the left sidebar.
    *   Click "Create Kubernetes Cluster".
    *   **Choose a Kubernetes version:** Select a recent stable version.
    *   **Choose a datacenter region:** Select a region close to your users or where you want your application to be hosted.
    *   **Choose node pool configuration:**
        *   For initial testing, a node pool with 1-2 small nodes (e.g., `s-2vcpu-4gb`) should suffice.
        *   For production, consider larger nodes and at least 3 nodes for high availability.
    *   **Enable High Availability (HA) Control Plane:** Recommended for production.
    *   **Give your cluster a name:** (e.g., `todo-chatbot-doks`).
    *   Click "Create Cluster". This process can take several minutes.

## 2. Configure `kubectl`

1.  **Install `doctl`:** If you haven't already, install the DigitalOcean CLI tool, `doctl`. Follow the instructions on the [DigitalOcean documentation](https://docs.digitalocean.com/reference/doctl/how-to/install/).
2.  **Authenticate `doctl`:**
    ```bash
    doctl auth init
    ```
    Follow the prompts to generate and paste your DigitalOcean API token.
3.  **Save Kubernetes Config:** Connect `kubectl` to your new DOKS cluster. Replace `your-cluster-name` with the actual name of your DOKS cluster.
    ```bash
    doctl kubernetes cluster kubeconfig save your-cluster-name
    ```
4.  **Verify Connection:**
    ```bash
    kubectl get nodes
    ```
    You should see your DOKS cluster nodes listed.

## 3. Install Dapr to DOKS Cluster

Follow the steps outlined in the `DAPR-SETUP.md` document to initialize Dapr on your DOKS cluster.

```bash
dapr init -k
```

Then deploy the Dapr components:

```bash
kubectl apply -f phase5/k8s/dapr-components/kafka-pubsub.yaml
kubectl apply -f phase5/k8s/dapr-components/cron-binding.yaml
kubectl apply -f phase5/k8s/dapr-components/secret-store.yaml
```

**Remember to create the `kafka-secrets` Kubernetes secret in your DOKS cluster** as described in `KAFKA-SETUP.md` before deploying the Dapr components.

## 4. Deploy Services using Helm

Use the updated Helm charts (`phase5/helm/todo-chatbot-v2/`) to deploy all services to your DOKS cluster. We will use the `values-production.yaml` for production-grade settings.

**Prerequisites:**
*   Ensure your Docker images are pushed to Docker Hub (or another container registry accessible by DOKS).
*   Create the `db-credentials` secret in your Kubernetes cluster. This secret should contain your Neon Serverless PostgreSQL connection string.
    ```yaml
    apiVersion: v1
    kind: Secret
    metadata:
      name: db-credentials
    type: Opaque
    data:
      DATABASE_URL: <BASE64_ENCODED_NEON_DATABASE_URL> # e.g., echo -n "postgres://user:password@host:port/database" | base64
    ```
    Apply this secret: `kubectl apply -f db-credentials.yaml`
*   Create the `openai-api-key` secret.
    ```yaml
    apiVersion: v1
    kind: Secret
    metadata:
      name: openai-api-key
    type: Opaque
    data:
      OPENAI_API_KEY: <BASE64_ENCODED_OPENAI_API_KEY> # e.g., echo -n "YOUR_OPENAI_KEY" | base64
    ```
    Apply this secret: `kubectl apply -f openai-api-key.yaml`

**Perform the Helm deployment:**

```bash
helm upgrade --install todo-chatbot-v2 ./phase5/helm/todo-chatbot-v2 
  --namespace default 
  -f ./phase5/helm/todo-chatbot-v2/values-production.yaml 
  --set global.dbSecretName=db-credentials 
  --set global.openaiSecretName=openai-api-key 
  --set frontend.image.repository=your-dockerhub-username/todo-chatbot-frontend 
  --set backend.image.repository=your-dockerhub-username/todo-chatbot-backend 
  --set recurringTaskService.image.repository=your-dockerhub-username/recurring-task-service 
  --set notificationService.image.repository=your-dockerhub-username/notification-service 
  --set ingress.frontend.host=todo-frontend.yourdomain.com 
  --set ingress.backend.host=todo-backend.yourdomain.com 
  --atomic --timeout 5m
```

**Important:**
*   Replace `your-dockerhub-username` with your actual Docker Hub username.
*   Replace `todo-frontend.yourdomain.com` and `todo-backend.yourdomain.com` with your desired domains.
*   Ensure you have a TLS secret (`todo-chatbot-tls`) configured in your cluster if you enabled TLS in `values-production.yaml`.

## 5. Configure DNS

Once the Ingress is deployed, DigitalOcean will provision a LoadBalancer and assign it an external IP address.

1.  Get the Ingress external IP:
    ```bash
    kubectl get ingress todo-app-ingress -o jsonpath='{.status.loadBalancer.ingress[0].ip}'
    ```
2.  Go to your domain registrar (e.g., DigitalOcean DNS, GoDaddy, Cloudflare) and create A records for `todo-frontend.yourdomain.com` and `todo-backend.yourdomain.com` pointing to this external IP address.

Your application should now be accessible via your configured domains!
