
from app.ml import predictor

print("Loading trained Extra Trees model...")

predictor.load_model()

if predictor._bundle is None:
    raise RuntimeError(
        "ERROR: Trained model was not loaded. "
        "Do not use the demo fallback."
    )

print("SUCCESS: Trained model loaded.")

test_input = {
    "crop": "Banana",
    "crop_category": "Fruit",
    "region": "Colombo",
    "prediction_date": "2025-06-15",
    "temperature": 28.0,
    "rainfall": 10.0,
    "humidity": 70.0,
    "yield_impact": 0.0
}

print("\nTesting prediction...")

result = predictor.predict(test_input)

print("\n========== PREDICTION RESULT ==========")
print("Crop:", test_input["crop"])
print("Region:", test_input["region"])
print("Predicted price:", result["price"], "LKR/kg")
print("Model:", result["model_name"])
print("Demo fallback:", result["demo"])
print("Note:", result["note"])

if result["demo"]:
    raise RuntimeError("Unexpected demo fallback!")

print("\nSUCCESS: Real model prediction completed.")
