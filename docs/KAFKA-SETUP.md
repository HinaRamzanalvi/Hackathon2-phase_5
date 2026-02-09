# Kafka Setup with Redpanda Cloud

This document outlines the steps to set up Kafka using Redpanda Cloud for the event-driven architecture of the Todo AI Chatbot.

## 1. Sign up for Redpanda Cloud

1.  Go to [Redpanda Cloud](https://redpanda.com/cloud).
2.  Sign up for a new account. They offer a generous free serverless tier.

## 2. Create a Redpanda Cluster

1.  Once logged in, navigate to the "Clusters" section.
2.  Click "Create Cluster".
3.  Choose the "Serverless" cluster type.
4.  Select a cloud provider (e.g., AWS, GCP) and a region close to your deployment.
5.  Give your cluster a meaningful name (e.g., `todo-chatbot-events`).
6.  Click "Create Cluster". This may take a few minutes.

## 3. Create a User and SCRAM-SHA-512 Credentials

1.  After the cluster is provisioned, go to the "Users" section.
2.  Click "Add User".
3.  Enter a username (e.g., `dapr-user`).
4.  Select `SCRAM-SHA-512` as the authentication mechanism.
5.  **Save the generated password securely.** This will be used in your Kubernetes secrets.

## 4. Get Broker Connection String

1.  Navigate back to your cluster overview.
2.  Find the "Connect" tab or similar.
3.  Copy the broker connection string(s). It will look something like `broker-xxxx.us-east-1.redpanda.cloud:9092`.

## 5. Create Kafka Topics

The following topics are required for the application:

*   `task-events`: For all CRUD operations (created, updated, deleted, completed).
*   `reminders`: For scheduled reminder notifications.
*   `task-updates`: (Optional, for real-time sync across clients - not directly implemented in Dapr pubsub here, but good to have a topic for it).

You can create these topics using the Redpanda Cloud UI or CLI:

**Using Redpanda Cloud UI:**

1.  Go to the "Topics" section of your cluster.
2.  Click "Create Topic".
3.  Enter each topic name and create them with default settings (e.g., 3 partitions, 1 replica).

**Using `rpk` (Redpanda CLI):**

1.  Install `rpk` (see Redpanda documentation).
2.  Configure `rpk` to connect to your Redpanda Cloud cluster.
3.  Run the following commands:
    ```bash
    rpk topic create task-events
    rpk topic create reminders
    rpk topic create task-updates
    ```

## 6. Prepare Kubernetes Secrets

You will need to create a Kubernetes secret to store your Kafka credentials. This secret will be referenced by the Dapr `kafka-pubsub` component.

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: kafka-secrets
type: Opaque
data:
  username: <BASE64_ENCODED_KAFKA_USERNAME> # e.g., echo -n "dapr-user" | base64
  password: <BASE64_ENCODED_KAFKA_PASSWORD> # e.g., echo -n "YOUR_KAFKA_PASSWORD" | base64
```

**Replace `<BASE64_ENCODED_KAFKA_USERNAME>` and `<BASE64_ENCODED_KAFKA_PASSWORD>` with your actual base64 encoded Redpanda user and password.**

Apply this secret to your Kubernetes cluster:

```bash
kubectl apply -f kafka-secrets.yaml
```

## 7. Update Dapr Component

Ensure your `phase5/k8s/dapr-components/kafka-pubsub.yaml` is updated with your Redpanda broker address:

```yaml
# ... (previous content)
  metadata:
  - name: brokers
    value: "YOUR-REDPANDA-BROKERS" # e.g., broker-xxxx.us-east-1.redpanda.cloud:9092
# ... (rest of the file)
```

By following these steps, your Kubernetes cluster will be able to connect to Redpanda Cloud for event publishing and consumption.
