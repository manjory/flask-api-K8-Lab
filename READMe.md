Kubernetes & AWS Debugging Lab — Step by Step
Phase 0 — Setup Environment
1️⃣ Tools Required

Docker

Kubernetes (kind / minikube)

kubectl

Helm (optional for Prometheus/Grafana)

Python 3.11

2️⃣ Clone / Create Project Structure
k8s-debug-lab/
├── Dockerfile
├── app.py
├── requirements.txt
├── deployment.yaml
└── __pycache__/

3️⃣ Build Docker Image
docker build -t flask-api:latest .

Phase 1 — Base Flask API Deployment
1️⃣ Minimal Deployment YAML (deployment.yaml)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: flask-api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: flask-api
  template:
    metadata:
      labels:
        app: flask-api
    spec:
      containers:
      - name: flask-api
        image: flask-api:latest
        ports:
        - containerPort: 8080
        livenessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 10
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 5
          periodSeconds: 5

2️⃣ Apply Deployment
kubectl apply -f deployment.yaml
kubectl get pods -w

3️⃣ Verify
kubectl get svc
kubectl exec -it <pod-name> -- curl http://localhost:8080/health
kubectl logs <pod-name>

4️⃣ Intentional Break

Change app: flask-api label in Deployment template so Service can’t find pods

Debug path:

kubectl get endpoints
kubectl describe svc flask-api


Key learning: Service healthy ≠ pod reachable

Phase 2 — Add Worker Service
1️⃣ Worker Flask App (worker.py)
from flask import Flask, jsonify
import time

app = Flask(__name__)

@app.route("/work", methods=["GET"])
def work():
    time.sleep(0.2)
    return jsonify(status="done"), 200

2️⃣ Deployment YAML (worker-deployment.yaml)
apiVersion: apps/v1
kind: Deployment
metadata:
  name: worker
spec:
  replicas: 2
  selector:
    matchLabels:
      app: worker
  template:
    metadata:
      labels:
        app: worker
    spec:
      containers:
      - name: worker
        image: worker-api:latest
        ports:
        - containerPort: 8080

3️⃣ Test Service Discovery
kubectl exec -it <api-pod> -- curl http://worker:8080/work

4️⃣ Intentional Break

Change Service selector labels → timeout

Debug path:

kubectl get svc
kubectl get endpoints


Key learning: DNS working ≠ traffic allowed

Phase 3 — ConfigMaps & Secrets
1️⃣ ConfigMap
apiVersion: v1
kind: ConfigMap
metadata:
  name: api-config
data:
  WORKER_URL: "http://worker:8080/work"

2️⃣ Inject into API Pod
env:
- name: WORKER_URL
  valueFrom:
    configMapKeyRef:
      name: api-config
      key: WORKER_URL

3️⃣ Intentional Break

Remove WORKER_URL key

Debug path:

kubectl describe pod <pod-name>
kubectl logs <pod-name>


Key learning: Missing config → CrashLoopBackOff

4️⃣ Secrets
apiVersion: v1
kind: Secret
metadata:
  name: api-secret
stringData:
  API_KEY: "supersecret"


Inject via:

env:
- name: API_KEY
  valueFrom:
    secretKeyRef:
      name: api-secret
      key: API_KEY


Intentional Break: Reference wrong secret → pod fails to start

Phase 4 — Resource Limits & Node Pressure
1️⃣ Add requests/limits
resources:
  requests:
    memory: "128Mi"
    cpu: "100m"
  limits:
    memory: "128Mi"
    cpu: "200m"

2️⃣ Intentional Break

Lower memory limit → OOMKilled

Debug path:

kubectl describe pod <pod-name>
kubectl get events

3️⃣ Node pressure simulation

Deploy many pods to exceed node capacity

Observe PodPending and NodeNotReady

Phase 5 — Network & Security
1️⃣ NetworkPolicy example
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-api-to-worker
spec:
  podSelector:
    matchLabels:
      app: worker
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: flask-api
    ports:
    - protocol: TCP
      port: 8080

2️⃣ Intentional Break

Remove ingress rule → traffic blocked

Debug path:

kubectl exec -it <api-pod> -- curl http://worker:8080/work
kubectl describe networkpolicy

Phase 6 — Observability
1️⃣ Add Prometheus metrics

Instrument Flask using prometheus_client

Track request count & latency

2️⃣ Structured Logging

Log request ID, downstream latency

3️⃣ Intentional Break

Add artificial time.sleep(2) → latency high, CPU low

Debug path:
Check metrics → logs → traces

Phase 7 — AWS Deployment (Optional Advanced)
1️⃣ Move to EKS

Create cluster, deploy same YAML

Use IAM roles for service accounts (IRSA)

2️⃣ Intentional Breaks

Remove S3 permission → AccessDenied

Wrong ALB health check → no external traffic

Debug path:
CloudWatch logs, metrics, pod logs, events

Debugging Checklist

Always follow this order:

Pod running?

Liveness/readiness healthy?

Service reachable?

Network allowed?

IAM correct?

Resource constraints?

Dependencies slow/failing?

This Step-by-Step Lab gives you all the real-world debugging scenarios in Kubernetes + AWS you might encounter in an interview.

I can also create a ready-to-use repo structure with all YAMLs and Dockerfiles so you can literally run kubectl apply -f and start practicing without writing anything extra.

Do you want me to do that next?
