FROM python:3.10

WORKDIR /mlflow

# Install curl for healthcheck
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Upgrade pip and set longer timeout
RUN pip install --upgrade pip --default-timeout=100

# Install MLflow and dependencies with longer timeout
RUN pip install --default-timeout=100 mlflow==2.14 psycopg2-binary boto3

# Expose port 5000 (MLflow UI)
EXPOSE 5000

# Copy entrypoint script
COPY entrypoint.sh .

# Make script executable
RUN chmod +x entrypoint.sh

# Default command
CMD ["./entrypoint.sh"]

