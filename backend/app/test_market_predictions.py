
from app.ml import predictor

predictor.load_model()

if predictor._bundle is None:
    raise RuntimeError("Trained model not loaded.")

districts = [
    "Colombo",
    "Gampaha",
    "Matale",
    "Kandy",
    "Kurunegala",
    "Anuradhapura",
    "Galle"
]

print("\n===== MARKET REGION PREDICTION TEST =====")

for district in districts:

    test_input = {
        "crop": "Banana",
        "crop_category": "Fruit",
        "region": district,
        "prediction_date": "2026-11-15",
        "temperature": 28.0,
        "rainfall": 0.0,
        "humidity": 70.0,
        "yield_impact": 0.0
    }

    result = predictor.predict(test_input)

    print(
        f"{district:15} : "
        f"LKR {result['price']:.2f}/kg"
    )

print("\n===== TEST COMPLETE =====")
