
import joblib

MODEL_PATH = "app/ml/artifacts/best_crop_price_model.joblib"

print("Loading model...")
bundle = joblib.load(MODEL_PATH)

model = bundle["model"]

preprocessor = model.named_steps["preprocessor"]

categorical_pipeline = (
    preprocessor.named_transformers_["categorical"]
)

encoder = None

for step_name, step in categorical_pipeline.steps:
    if hasattr(step, "categories_"):
        encoder = step
        break

if encoder is None:
    raise RuntimeError("Could not find categorical encoder.")

categorical_features = bundle["categorical_features"]

print("\n========== TRAINING CATEGORIES ==========")

for feature, categories in zip(
    categorical_features,
    encoder.categories_
):
    print(f"\n{feature}:")
    print("Total categories:", len(categories))
    print("Available values:")

    for value in categories:
        print(" -", value)

print("\n========== COMPLETE ==========")
