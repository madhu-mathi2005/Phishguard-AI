# PhishGuard AI

PhishGuard AI is a next-generation, explainable phishing detection system. It leverages a tool-augmented Large Language Model (LLM) agent to perform a comprehensive, real-time analysis of URLs. The system provides not just a verdict, but a clear, human-readable explanation of its reasoning.

This project was built step-by-step, from scratch, simulating a professional software engineering workflow.

## Features

-   **Agentic Classifier**: A LangChain agent uses a suite of 8 specialized tools to gather evidence about a URL.
-   **Multi-Tool Analysis**: The agent performs WHOIS lookups, SSL verification, HTML parsing, ML classification, domain age checks, brand mismatch detection, Punycode detection, and content analysis.
-   **Explainable AI (XAI)**: Predictions from the machine learning model are explained using SHAP values, which are then translated into natural language by Google's Gemini model.
-   **Real-Time Trace**: The frontend dashboard visualizes the agent's step-by-step reasoning process as it happens, using a WebSocket connection.
-   **Continuous Learning**: A feedback loop allows users to mark verdicts as correct or incorrect. This feedback is stored and can be used to retrain and improve the ML model over time.
-   **Modern Tech Stack**: Built with a Python FastAPI backend and a React.js frontend, following modern development practices.

## Project Structure

```
phishguard-ai/
├── backend/            # FastAPI application
│   ├── app/
│   ├── tests/
│   └── requirements.txt
├── frontend/            # React.js application
│   ├── public/
│   ├── src/
│   └── package.json
├── data/                # Datasets for training and feedback
│   ├── raw/
│   ├── processed/
│   └── feedback/
├── models/              # Trained ML model artifacts
├── scripts/             # Data download and model training scripts
└── README.md
```

## Setup and Installation

Follow these steps to set up and run the PhishGuard AI project locally.

### Prerequisites

-   Python 3.11+
-   Node.js and npm

### 1. Backend Setup

First, set up and activate a Python virtual environment to keep dependencies isolated.

```
# Navigate to the project root
cd phishguard-ai

# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
.\venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

Next, install the required Python packages.

```
# Navigate to the backend directory
cd backend

# Install dependencies
pip install -r requirements.txt
```

Finally, create a `.env` file inside the `backend` directory and add your Google API key.

**`backend/.env`**
```
GOOGLE_API_KEY="your_google_api_key_here"
```

### 2. Frontend Setup

In a separate terminal, navigate to the `frontend` directory and install the Node.js dependencies.

```
# Navigate to the frontend directory from the project root
cd frontend

# Install dependencies
npm install
npm install uuid
```

## Running the Application

The application consists of three main parts that must be run: the initial data pipeline, the backend server, and the frontend server.

### Step 1: Download Data and Train the Model

Before running the application for the first time, you must download the training data and train the initial machine learning model.

Run these scripts from the project's root directory (`phishguard-ai/`).

```
# Ensure your Python virtual environment is active

# 1. Download raw phishing and benign URLs
python scripts/download_data.py

# 2. Preprocess the raw data into a clean dataset
python scripts/preprocess_data.py

# 3. Train the ML model and save it to the 'models/' directory
python scripts/train_model.py
```

### Step 2: Start the Backend Server

With the model trained, start the FastAPI server. Run this command from the `phishguard-ai/backend` directory.

```
# Make sure your Python virtual environment is active
cd backend
uvicorn app.main:app --reload
```

The backend API will now be running on `http://127.0.0.1:8000`.

### Step 3: Start the Frontend Server

In a new terminal, start the React development server. Run this command from the `phishguard-ai/frontend` directory.

```
cd frontend
npm start
```

This will automatically open your web browser to `http://localhost:3000`, where you can access the PhishGuard AI dashboard.

## How to Use

1.  **Analyze a URL**: Enter a URL into the input field and click "Analyze".
2.  **View Real-Time Trace**: Watch the "Agent Reasoning Trace" box to see the agent call its tools and gather evidence in real-time.
3.  **Review Verdict**: Once the analysis is complete, the "Final Analysis" card will appear with the verdict, confidence score, and a clear, human-readable explanation of the result.
4.  **Provide Feedback**: Help improve the system by clicking the "✔️ Correct" or "❌ Incorrect" buttons on the verdict card.
5.  **Retrain the Model (Optional)**: After collecting some user feedback, you can run the retraining script to create an even more accurate model.

    ```
    # From the project root, with venv active
    python scripts/retrain_model.py
    ```