
import joblib
import json

MODEL_PATH = "app/ml/artifacts/random_forest_feature_engineered_tuned.joblib"

print("Loading saved model...")
bundle = joblib.load(MODEL_PATH)

print("\n========== SAVED TRAINING INFORMATION ==========")

if isinstance(bundle, dict):

    for key in [
        "model_name",
        "features",
        "categorical_features",
        "numerical_features",
        "target",
        "price_unit",
        "validation_metrics",
        "test_metrics"
    ]:
        print(f"\n{key}:")
        print(bundle.get(key, "Not available"))

    model = bundle["model"]

else:
    model = bundle

print("\n========== PIPELINE DETAILS ==========")

print("Pipeline steps:")

for name, step in model.steps:
    print(f"\n{name}: {type(step)}")

    if hasattr(step, "transformers_"):
        print("ColumnTransformer details:")

        for transformer_name, transformer, columns in step.transformers_:
            print("\nTransformer:", transformer_name)
            print("Columns:", columns)
            print("Transformer type:", type(transformer))

print("\n========== MODEL INPUT INFORMATION ==========")

print("\n========== MODEL INPUT INFORMATION ==========")

if isinstance(bundle, dict):
    print("Saved features:", bundle.get("features", "Not available"))
    print("Categorical features:", bundle.get("categorical_features", "Not available"))
    print("Numerical features:", bundle.get("numerical_features", "Not available"))

print("Number of input features:", getattr(model, "n_features_in_", "Not available"))
print("Model feature names:", getattr(model, "feature_names_in_", "Not available"))

print("\n========== INSPECTION COMPLETE ==========")
