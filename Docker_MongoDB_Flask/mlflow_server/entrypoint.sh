#!/bin/bash
echo "Starting MLflow Tracking Server..."

# Create directories if they don't exist
mkdir -p /mlflow/artifacts
mkdir -p /mlflow/db

# Ensure proper permissions
chmod -R 755 /mlflow

# Start MLflow server with database in a directory
mlflow server \
    --backend-store-uri sqlite:////mlflow/db/mlflow.db \
    --default-artifact-root /mlflow/artifacts \
    --host 0.0.0.0 \
    --port 5000

