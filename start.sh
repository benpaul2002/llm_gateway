#!/bin/bash
set -e

echo ">>> Starting minikube..."
minikube start --memory=12288

echo ">>> Enabling metrics-server addon..."
minikube addons enable metrics-server

echo ">>> Building images..."
eval $(minikube docker-env)
docker build -t llm-gateway:latest -f gateway/Dockerfile .
docker build -t llm-cost-tracker:latest -f cost_tracker/Dockerfile .

echo ">>> Applying manifests..."
kubectl apply -f k8s/secrets.yml
kubectl apply -f k8s/

echo ">>> Waiting for pods to be ready..."
kubectl rollout status deployment/redpanda --timeout=300s
kubectl rollout status deployment/llm-gateway --timeout=300s
kubectl rollout status deployment/llm-cost-tracker --timeout=300s

echo ">>> All done! Run './load_test.sh' to start a load test."
