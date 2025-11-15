import pandas as pd
import mlflow
import mlflow.sklearn
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
import os
import time
import requests

# Silence git warnings
os.environ['GIT_PYTHON_REFRESH'] = 'quiet'

# Set MLflow tracking URI
mlflow_uri = os.environ.get("MLFLOW_TRACKING_URI", "http://mlflow:5000")
mlflow.set_tracking_uri(mlflow_uri)

# Wait for MLflow server to be ready
print("Waiting for MLflow server to be ready...")
max_retries = 60  # Increased to 60 retries (2 minutes total)
for i in range(max_retries):
    try:
        # Try both /health and the API endpoint
        response = requests.get(f"{mlflow_uri}/health", timeout=5)
        if response.status_code == 200:
            # Also check if API is accessible
            api_response = requests.get(f"{mlflow_uri}/api/2.0/mlflow/experiments/search", timeout=5)
            if api_response.status_code in [200, 400]:  # 400 is OK, means server is up
                print("MLflow server is ready!")
                break
    except Exception as e:
        if i < max_retries - 1:
            if i % 10 == 0:  # Print every 10 attempts
                print(f"Still waiting... (attempt {i+1}/{max_retries})")
            time.sleep(2)
        else:
            print(f"Warning: MLflow server may not be ready after {max_retries} attempts")
            print(f"Last error: {e}")
            print("Continuing anyway...")

# Load data
print("Loading data...")
df = pd.read_csv('student_performance.csv')

# Prepare features and target
X = df[['study_hours', 'sleep_hours']]
y = df['passed']

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Start MLflow run
with mlflow.start_run() as run:
    # Train model
    print("Training model...")
    model = LogisticRegression(random_state=42, max_iter=1000)
    model.fit(X_train, y_train)
    
    # Make predictions
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    # Log parameters
    mlflow.log_param("random_state", 42)
    mlflow.log_param("test_size", 0.2)
    mlflow.log_param("max_iter", 1000)
    
    # Log metrics
    mlflow.log_metric("accuracy", accuracy)
    
    # Log model - Save to temp location first, then log it
    # This ensures MLflow properly tracks and stores the artifact
    import tempfile
    with tempfile.TemporaryDirectory() as tmp_dir:
        model_tmp_path = os.path.join(tmp_dir, "model")
        
        # Save model to temp location
        mlflow.sklearn.save_model(model, model_tmp_path)
        
        # Log the model artifact - MLflow will handle storing it
        # If shared volume exists, we'll also copy it there for direct access
        mlflow.log_artifacts(model_tmp_path, "model")
        print(f"Model logged via MLflow. Run ID: {run.info.run_id}")
        
        # Also copy to shared artifacts directory if it exists (for direct access)
        artifact_base = "/mlflow/artifacts"
        if os.path.exists(artifact_base):
            artifact_dir = os.path.join(artifact_base, str(run.info.experiment_id), run.info.run_id, "artifacts", "model")
            os.makedirs(artifact_dir, exist_ok=True)
            import shutil
            shutil.copytree(model_tmp_path, artifact_dir, dirs_exist_ok=True)
            print(f"Model also copied to shared directory: {artifact_dir}")
    
    print(f"Model trained with accuracy: {accuracy}")
    print("Model logged to MLflow successfully!")
    print(f"Run ID: {run.info.run_id}")
    print(f"Model URI: runs:/{run.info.run_id}/model")

