# VigilNet AI

VigilNet AI is an AI-powered cyber threat intelligence and anomaly detection platform inspired by DRDO-style cyber defense systems. It uses machine learning (Random Forest and Isolation Forest) to detect suspicious traffic, classify attacks, and assign threat scores. The platform features a real-time, military-themed dashboard built with Streamlit.

## Features

- **Anomaly Detection**: Uses Isolation Forest to identify zero-day or abnormal network behavior.
- **Attack Classification**: Uses Random Forest to classify known attack types (DDoS, Brute force, Port scanning, Bot activity, Unauthorized access).
- **Threat Intelligence**: Calculates a dynamic threat score and assigns severity levels (Low, Medium, High, Critical).
- **Real-time Dashboard**: A dark, military-themed Streamlit UI displaying live traffic analytics, alerts, and threat summaries.
- **Data Simulation**: Generates realistic network traffic matching CICIDS2017 features for testing and demonstration.

## Setup Instructions

1. **Install Dependencies**:
   It is recommended to use a virtual environment.
   ```bash
   pip install -r requirements.txt
   ```

2. **Generate Data & Train Models**:
   First, simulate the network dataset and train the Machine Learning models.
   ```bash
   python models/train_models.py
   ```
   *Note: This script will automatically call the data simulator, preprocess the data, train the Random Forest and Isolation Forest models, and save them in the `models/` directory.*

3. **Run the Dashboard**:
   Start the Streamlit application to view the real-time threat intelligence dashboard.
   ```bash
   streamlit run dashboard/app.py
   ```

## Architecture

- **`dataset/`**: Contains the data simulator script.
- **`preprocessing/`**: Handles feature scaling and transformation.
- **`models/`**: Stores training scripts and trained `.joblib` model files.
- **`detection_engine/`**: The core engine that loads models, predicts anomalies, and calculates threat scores.
- **`alerts/`**: Generates and manages alert notifications.
- **`dashboard/`**: Streamlit frontend and custom styling.
- **`utils/`**: Shared utilities like customized logging.
