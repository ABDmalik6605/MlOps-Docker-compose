from flask import Flask, request, render_template, jsonify
from pymongo import MongoClient
import os
import mlflow
import mlflow.sklearn
import numpy as np

app = Flask(__name__)

# Use the Mongo URI from environment variable
mongo_uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017/flaskdb")
client = MongoClient(mongo_uri)
db = client["flaskdb"]
collection = db["predictions"]

# Set MLflow tracking URI
mlflow_uri = os.environ.get("MLFLOW_TRACKING_URI", "http://mlflow:5000")
mlflow.set_tracking_uri(mlflow_uri)

def get_latest_model():
    """Fetch the latest model from MLflow"""
    try:
        # Get the latest run
        client = mlflow.tracking.MlflowClient(tracking_uri=mlflow_uri)
        
        # Get all experiments - use search_experiments() instead of list_experiments()
        experiments = client.search_experiments()
        if not experiments:
            print("No experiments found")
            return None
        
        # Try to find the latest run across all experiments
        latest_run = None
        latest_time = 0
        
        for exp in experiments:
            try:
                runs = client.search_runs(experiment_ids=[exp.experiment_id], order_by=["start_time desc"], max_results=1)
                if runs and len(runs) > 0:
                    run_time = runs[0].info.start_time
                    if run_time > latest_time:
                        latest_time = run_time
                        latest_run = runs[0]
            except Exception as e:
                print(f"Error searching runs in experiment {exp.experiment_id}: {e}")
                continue
        
        if not latest_run:
            print("No runs found in any experiment")
            return None
        
        print(f"Found latest run: {latest_run.info.run_id} in experiment {latest_run.info.experiment_id}")
        
        # Load model directly from shared artifacts directory
        # The model files are directly in the run directory, not in an artifacts subdirectory
        # Structure: /mlflow/artifacts/{experiment_id}/{run_id}/model
        artifact_path = f"/mlflow/artifacts/{latest_run.info.experiment_id}/{latest_run.info.run_id}/model"
        
        if os.path.exists(artifact_path):
            # Model exists in shared volume, load directly
            print(f"Loading model from shared volume: {artifact_path}")
            model = mlflow.sklearn.load_model(artifact_path)
            return model
        else:
            # Fallback: try downloading via HTTP
            print(f"Model not found at {artifact_path}, trying HTTP download...")
            import tempfile
            with tempfile.TemporaryDirectory() as tmp_dir:
                model_path = client.download_artifacts(latest_run.info.run_id, "model", dst_path=tmp_dir)
                model = mlflow.sklearn.load_model(model_path)
                return model
            
    except Exception as e:
        print(f"Error loading model: {e}")
        import traceback
        traceback.print_exc()
        return None

@app.route('/')
def index():
    predictions = list(collection.find({}, {"_id": 0}).sort("_id", -1).limit(10))
    return render_template('index.html', predictions=predictions)

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    study_hours = data.get('study_hours')
    sleep_hours = data.get('sleep_hours')

    if study_hours is None or sleep_hours is None:
        return jsonify({"error": "Missing data: study_hours and sleep_hours are required"}), 400

    try:
        study_hours = float(study_hours)
        sleep_hours = float(sleep_hours)
    except ValueError:
        return jsonify({"error": "Invalid data: study_hours and sleep_hours must be numbers"}), 400

    # Get the latest model from MLflow
    model = get_latest_model()
    if model is None:
        return jsonify({"error": "Model not available. Please train the model first."}), 500

    # Make prediction
    input_data = np.array([[study_hours, sleep_hours]])
    prediction = model.predict(input_data)[0]
    prediction_proba = model.predict_proba(input_data)[0]

    # Store in MongoDB
    record = {
        "study_hours": study_hours,
        "sleep_hours": sleep_hours,
        "prediction": int(prediction),
        "probability_passed": float(prediction_proba[1]),
        "probability_failed": float(prediction_proba[0])
    }
    collection.insert_one(record)

    result = {
        "message": "Prediction made successfully!",
        "prediction": "Passed" if prediction == 1 else "Failed",
        "probability_passed": float(prediction_proba[1]),
        "probability_failed": float(prediction_proba[0])
    }
    return jsonify(result), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
