
from app.ml.explainer import explain_prediction

sample = {
    "crop": "Banana",
    "region": "Colombo",
    "crop_category": "Fruit",
    "prediction_date": "2026-11-25",
    "temperature": 28,
    "rainfall": 0,
    "humidity": 70,
    "yield_impact": 0
}

result = explain_prediction(sample)

print("\n========== CROPWISE SHAP EXPLANATION ==========")

print("Predicted Price:",
      round(result["predicted_price"], 2), "LKR/kg")

print("Base Value:",
      round(result["base_value"], 2), "LKR/kg")

print("\nTop 10 Influential Features:")

for feature in result["features"][:10]:
    print(
        feature["feature"],
        "| SHAP:",
        round(feature["shap_value"], 4),
        "| Impact:",
        feature["impact"]
    )

print("\n========== TEST COMPLETED ==========")

shap_total = sum(
    feature["shap_value"]
    for feature in result["features"]
)

reconstructed_price = result["base_value"] + shap_total
difference = abs(result["predicted_price"] - reconstructed_price)

print("\n========== SHAP CONSISTENCY TEST ==========")
print("Actual Prediction:", result["predicted_price"])
print("SHAP Reconstructed:", reconstructed_price)
print("Difference:", difference)

assert difference < 0.01, "SHAP consistency test failed!"
print("SHAP CONSISTENCY: PASSED")