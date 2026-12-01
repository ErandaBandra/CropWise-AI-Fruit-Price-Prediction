# CropWise – AI-Based Fruit Price Prediction and Market Recommendation System

CropWise is an AI-assisted decision-support application designed for Sri Lanka's fruit and vegetable market. It combines crop-price prediction with market, transport, and cost information to help users compare selling opportunities using estimated net profit rather than price alone.

## Project Overview

Agricultural prices can vary between markets and over time. A market offering a higher selling price may not provide the best return after transportation and other costs are considered. CropWise aims to make this comparison easier through a web application with a Python API and a React-based interface.

## Main Features

- **Crop price prediction:** Predicts an estimated price in LKR per kg using the trained Extra Trees model and its matching preprocessing pipeline when those model artifacts are available.
- **Market recommendations:** Compares market opportunities using estimated revenue, transport cost, other costs, and estimated net profit.
- **Explainable predictions:** Provides feature-contribution explanations using SHAP where supported by the installed explanation component. SHAP values describe model influence; they do not prove causation.
- **Market information:** Provides a list of available markets and their location details.
- **Transport distance:** Calculates route distance between an origin and a selected market.
- **Weather information:** Provides district-level weather data through the backend integration.
- **Fuel-price information:** Attempts to retrieve the current diesel price from the configured live source.
- **Location search:** Supports searching for a place to use as an origin location.

> **Model note:** The trained model and preprocessor files are not included in this repository because they are large generated artifacts. Place the matching files in `backend/app/ml/artifacts/` using the filenames configured in `backend/app/core/config.py`. If they are unavailable, the backend can use its clearly labelled historical-mean/demo fallback when `MODEL_REQUIRED=False`. A fallback result is not an ML model prediction.

## Technology Stack

### Backend
- Python
- FastAPI and Uvicorn
- Pydantic Settings
- SQLAlchemy with SQLite
- Pandas and NumPy
- Scikit-learn and Joblib
- SHAP-based prediction explanation component

### Frontend
- React
- Vite
- Axios
- React Router
- Leaflet and React-Leaflet
- Recharts
- Lucide React

## Repository Structure

```text
CropWise-AI-Fruit-Price-Prediction/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── ml/
│   │   ├── models/
│   │   ├── integrations.py
│   │   ├── main.py
│   │   ├── markets.py
│   │   └── schemas.py
│   ├── requirements.txt
│   └── .env.example
├── data/
│   └── raw/
│       └── HARTI_CropWise_Price_Weather_Final.csv
├── docs/
│   └── API.md
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── .env.example
├── .gitignore
├── check_columns.py
└── start.bat
```

## Getting Started

### Prerequisites

- Python 3.10 or later (use a version compatible with the pinned packages in `backend/requirements.txt`)
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/ErandaBandra/CropWise-AI-Fruit-Price-Prediction.git
cd CropWise-AI-Fruit-Price-Prediction
```

### 2. Configure the backend

Open a terminal in the project root, then run:

**Windows PowerShell**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation, use the appropriate execution-policy setting for your environment or activate the virtual environment from Command Prompt with `.venv\\Scripts\\activate.bat`.

The backend reads optional settings from `backend/.env`. Use `backend/.env.example` as a reference and add any required API credentials locally. Do not commit real API keys or passwords.

The dataset path is configured relative to the project location in `backend/app/core/config.py`.

### 3. Start the backend

From the `backend` directory:

```powershell
uvicorn app.main:app --reload
```

Backend base URL: http://127.0.0.1:8000

Interactive API documentation: http://127.0.0.1:8000/docs

### 4. Configure and start the frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Vite prints the local frontend URL in the terminal (normally http://localhost:5173).

If the frontend API URL needs to be customised, configure `VITE_API_BASE_URL` in the local frontend environment file, following `frontend/.env.example`.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Backend and model status |
| GET | `/api/crops` | Crop list from the dataset |
| GET | `/api/markets` | Available market information |
| POST | `/api/predictions/predict` | Predict crop price |
| POST | `/api/predictions/explain` | Explain a price prediction |
| GET | `/api/fuel/current` | Retrieve current fuel-price information |
| POST | `/api/weather/district` | Retrieve district weather information |
| GET | `/api/location/search` | Search for a location |
| POST | `/api/transport/distance` | Calculate transport distance |
| POST | `/api/recommendations` | Compare market recommendations |

See [API documentation](docs/API.md) and the interactive FastAPI documentation at `/docs` when the backend is running.

## Dataset

The repository includes the project dataset:

`data/raw/HARTI_CropWise_Price_Weather_Final.csv`

The dataset is used by the backend to populate crop choices and support the historical-mean fallback when the trained model artifacts are not available. Check the dataset's original source and usage terms before redistributing it outside this project.

## Model Artifacts

The trained Extra Trees model and preprocessing pipeline are intentionally excluded from this Git repository. To enable trained-model predictions, place the corresponding files at the paths configured by:

- `model_path`
- `preprocessor_path`

in `backend/app/core/config.py`.

The model and preprocessor must be a compatible pair produced by the same training workflow. Do not substitute unrelated model files.

## Security and Configuration

- Keep real `.env` files, API keys, credentials, local databases, virtual environments, Node dependencies, and generated model artifacts out of version control.
- Use the supplied `.env.example` files as configuration templates.
- Never publish private credentials in source code, screenshots, issues, or commit history.

## Current Project Status

This repository contains the CropWise backend source, frontend source, API documentation, startup script, and the selected price/weather dataset. Trained model artifacts are not included; see the Model Artifacts note above.

## Author

**Eranda Bandara**

- GitHub: https://github.com/ErandaBandra
- LinkedIn: https://www.linkedin.com/in/eranda-bandara-388680431/

---

If you encounter an issue running the project, please include the relevant error message, the command you ran, and your Python and Node.js versions when reporting it.
