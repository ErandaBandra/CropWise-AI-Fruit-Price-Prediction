
from pathlib import Path

import joblib
import pandas as pd

from app.core.config import settings
from app.ml.feature_engineering import make_features


_model = None
_preprocessor = None


def load_model():
    global _model, _preprocessor

    model_path = Path(settings.model_path)
    preprocessor_path = Path(settings.preprocessor_path)

    try:
        if not model_path.exists():
            raise FileNotFoundError(
                f"Model file not found: {model_path}"
            )

        if not preprocessor_path.exists():
            raise FileNotFoundError(
                f"Preprocessor file not found: {preprocessor_path}"
            )

        _model = joblib.load(model_path)
        _preprocessor = joblib.load(preprocessor_path)

        print(f"CropWise model loaded: {model_path}")
        print(f"CropWise preprocessor loaded: {preprocessor_path}")

    except Exception as e:
        print("Model loading failed:", e)
        _model = None
        _preprocessor = None


def predict(p):

    # Use the final trained Extra Trees model
    if _model is not None and _preprocessor is not None:

        # Generate input features
        features = make_features(p)

        # Apply the same preprocessing used during training
        transformed_features = _preprocessor.transform(features)

        # Generate prediction
        value = float(
            _model.predict(transformed_features)[0]
        )

        return {
            "price": max(0, value),
            "model_name": "CropWise Final Extra Trees",
            "demo": False,
            "note": "Prediction generated using the trained Extra Trees model."
        }

    if settings.model_required:
        raise RuntimeError(
            "CropWise trained model or preprocessor is not loaded."
        )

    # Historical mean / demo fallback
    path = Path(settings.dataset_path)

    value = None

    try:
        df = pd.read_csv(path, low_memory=False)

        if p["crop_category"].casefold() == "fruit":
            nc = "fruit_Commodity"
            pc = "fruit_Price per Unit (LKR/kg)"
        else:
            nc = "vegitable_Commodity"
            pc = "vegitable_Price per Unit (LKR/kg)"

        vals = pd.to_numeric(
            df.loc[
                df[nc].astype(str).str.strip().str.casefold()
                == p["crop"].strip().casefold(),
                pc
            ],
            errors="coerce"
        ).dropna()

        if len(vals):
            value = float(vals.mean())

    except Exception as e:
        print("Demo fallback error:", e)

    if value is None:
        value = 150.0

    return {
        "price": value,
        "model_name": "Historical mean / demo fallback",
        "demo": True,
        "note": "Not an ML prediction. Trained model is not loaded."
    }
