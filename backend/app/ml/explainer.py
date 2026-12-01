
import joblib
import numpy as np
import pandas as pd
import shap

from app.core.config import settings
from app.ml.feature_engineering import make_features


_explainer_bundle = None


def load_explainer():
    """Load the trained model and initialise SHAP TreeExplainer."""
    global _explainer_bundle

    bundle = joblib.load(settings.model_path)

    if not isinstance(bundle, dict) or "model" not in bundle:
        raise ValueError("Invalid trained model bundle.")

    pipeline = bundle["model"]

    preprocessor = pipeline.named_steps["preprocessor"]
    model = pipeline.named_steps["model"]

    feature_names = preprocessor.get_feature_names_out()

    explainer = shap.TreeExplainer(model)

    _explainer_bundle = {
        "pipeline": pipeline,
        "preprocessor": preprocessor,
        "model": model,
        "explainer": explainer,
        "feature_names": feature_names,
        "feature_clipping_bounds": bundle.get(
            "feature_clipping_bounds", {}
        ),
    }

    return True


def explain_prediction(p):
    """Generate SHAP feature contributions for one prediction."""

    if _explainer_bundle is None:
        load_explainer()

    bundle = _explainer_bundle

    # Generate the same raw features used by the prediction model.
    raw_features = make_features(p)

    # Apply the saved training-time clipping bounds.
    for column, bounds in bundle["feature_clipping_bounds"].items():
        if column in raw_features.columns:
            lower, upper = bounds
            raw_features[column] = pd.to_numeric(
                raw_features[column], errors="coerce"
            ).clip(lower, upper)

    # Apply the original fitted preprocessing pipeline.
    transformed = bundle["preprocessor"].transform(raw_features)

    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()

    transformed = np.asarray(transformed, dtype=np.float64)

    # Generate SHAP values.
    shap_values = bundle["explainer"].shap_values(
        transformed,
        check_additivity=False
    )

    shap_values = np.asarray(shap_values)

    if shap_values.ndim == 3:
        shap_values = shap_values[0, :, 0]
    else:
        shap_values = shap_values[0]

    feature_names = bundle["feature_names"]

    explanation = pd.DataFrame({
        "feature": feature_names,
        "shap_value": shap_values
    })

    explanation["impact"] = np.where(
        explanation["shap_value"] > 0,
        "increases_predicted_price",
        np.where(
            explanation["shap_value"] < 0,
            "decreases_predicted_price",
            "no_impact"
        )
    )

    explanation["absolute_impact"] = (
        explanation["shap_value"].abs()
    )

    explanation = explanation.sort_values(
        "absolute_impact",
        ascending=False
    )

    # Calculate the model prediction and baseline.
    prediction = float(
        bundle["pipeline"].predict(raw_features)[0]
    )

    base_value = float(
        np.asarray(bundle["explainer"].expected_value).reshape(-1)[0]
    )

    return {
        "predicted_price": prediction,
        "base_value": base_value,
        "price_unit": "LKR/kg",
        "explanation_method": "SHAP TreeExplainer",
        "features": explanation[
            ["feature", "shap_value", "impact"]
        ].to_dict(orient="records")
    }
