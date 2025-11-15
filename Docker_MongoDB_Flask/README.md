# MLOps Lab: Student Performance Prediction System

## 📋 What This System Does

This is a complete Machine Learning Operations (MLOps) system that:
1. **Trains a model** to predict if a student will pass/fail based on study hours and sleep hours
2. **Tracks experiments** using MLflow (model versions, accuracy, parameters)
3. **Serves predictions** via a Flask web interface
4. **Stores predictions** in MongoDB database

## 🏗️ System Architecture

The system consists of **4 Docker containers**:

1. **MongoDB** - Database to store predictions
2. **MLflow Server** - Model tracking and versioning platform
3. **Trainer** - Container that trains the ML model and logs it to MLflow
4. **Flask Web App** - User interface to make predictions

## 📁 Project Structure

```
Docker_MongoDB_Flask/
├── app/                    # Flask web application
│   ├── app.py             # Main Flask application
│   ├── Dockerfile         # Container definition
│   ├── requirements       # Python dependencies
│   └── templates/
│       └── index.html     # Web interface
├── mlflow_server/         # MLflow tracking server
│   ├── Dockerfile
│   ├── entrypoint.sh
│   └── artifacts/         # Model storage
├── trainer/               # Model training container
│   ├── Dockerfile
│   └── train_model.py     # Training script
├── docker-compose.yml     # Orchestrates all containers
└── student_performance.csv # Training data
```

## 🚀 How to Run

### Prerequisites
- **Docker Desktop** installed and running
- **Docker Compose** (usually comes with Docker Desktop)

### Step 1: Navigate to Project Directory

Open PowerShell or Command Prompt and navigate to the project:

```powershell
cd D:\Sem7\MLOps\DockerComposeLab\Docker_MongoDB_Flask
```

### Step 2: Build and Start All Containers

Run this single command to build and start everything:

```powershell
docker-compose up --build
```

**What happens:**
- Downloads base images (MongoDB, Python)
- Builds custom containers (MLflow, Trainer, Flask)
- Installs all dependencies
- Starts all 4 services
- Trainer automatically trains the model
- Flask app becomes available

**Note:** First build may take 5-10 minutes due to downloading images and packages.

### Step 3: Access the Services

Once containers are running, you can access:

#### 🌐 Flask Web Application
- **URL:** http://localhost:5000
- **What to do:** 
  - Enter study hours and sleep hours
  - Click "Predict" to get pass/fail prediction
  - View recent predictions in the table

#### 📊 MLflow UI (Model Tracking)
- **URL:** http://localhost:5001
- **What to see:**
  - Model training runs
  - Accuracy metrics
  - Model parameters
  - Model artifacts

#### 🗄️ MongoDB
- **Port:** localhost:27017
- **Credentials:** 
  - Username: `root`
  - Password: `example`
  - Database: `flaskdb`
  - Collection: `predictions`

## 📝 Usage Workflow

1. **Start the system:**
   ```powershell
   docker-compose up --build
   ```

2. **Wait for training to complete:**
   - Watch the terminal output
   - Look for "Model logged to MLflow successfully!" message
   - This usually takes 1-2 minutes

3. **Make predictions:**
   - Open http://localhost:5000 in your browser
   - Enter study hours (e.g., 8.5)
   - Enter sleep hours (e.g., 7.0)
   - Click "Predict"
   - See the prediction result

4. **View model details:**
   - Open http://localhost:5001 in your browser
   - See all training runs, metrics, and model versions

## 🛑 Stopping the System

Press `Ctrl+C` in the terminal, then run:

```powershell
docker-compose down
```

To also remove volumes (clears MongoDB data):

```powershell
docker-compose down -v
```

## 🔄 Common Commands

### View running containers:
```powershell
docker-compose ps
```

### View logs:
```powershell
docker-compose logs
```

### View logs for specific service:
```powershell
docker-compose logs web
docker-compose logs trainer
docker-compose logs mlflow
```

### Rebuild a specific service:
```powershell
docker-compose up --build web
```

### Stop all services:
```powershell
docker-compose stop
```

### Start services (if stopped):
```powershell
docker-compose start
```

## 🐛 Troubleshooting

### Port already in use?
If port 5000 or 5001 is already in use:
- Change ports in `docker-compose.yml`
- Or stop the service using those ports

### Container fails to start?
- Check logs: `docker-compose logs <service-name>`
- Rebuild: `docker-compose up --build`
- Check Docker Desktop is running

### Model not found error?
- Wait for trainer to finish training
- Check MLflow UI at http://localhost:5001
- Restart web container: `docker-compose restart web`

### Network timeout during build?
- The Dockerfiles now have increased timeouts
- Try again, or check your internet connection
- Build may take longer on slow connections

## 📊 What Gets Stored

- **MongoDB:** All predictions with study_hours, sleep_hours, prediction result, and probabilities
- **MLflow:** Model artifacts, training parameters, accuracy metrics, experiment runs

## 🎯 Expected Results

- **Model Accuracy:** Should be around 60-80% (depending on data)
- **Predictions:** Binary classification (Passed = 1, Failed = 0)
- **Probabilities:** Shows confidence for each prediction

---

**Ready to start?** Run `docker-compose up --build` and wait for all containers to start!

