FROM python:3.11-slim

WORKDIR /trainer

# Upgrade pip and set longer timeout
RUN pip install --upgrade pip --default-timeout=100

# Install dependencies with longer timeout
RUN pip install --default-timeout=100 mlflow==2.14 scikit-learn==1.3.0 pandas==2.0.3 requests

# Copy training script
COPY train_model.py .

# Note: CSV file is mounted as volume in docker-compose.yml
# Run training script
CMD ["python", "train_model.py"]

