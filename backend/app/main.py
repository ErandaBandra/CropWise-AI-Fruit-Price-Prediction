import asyncio
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(
        asyncio.WindowsProactorEventLoopPolicy()
    )

from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.database import Base,engine,SessionLocal,get_db
from app.models.entities import Market
from app.ml.predictor import load_model, predict
from app.ml.explainer import explain_prediction
from app.schemas import (
    PredictionInput,
    RecommendationInput,
    DistanceInput,
    WeatherRequest,
    LocationSearchRequest
)

from app.integrations import (
    distance,
    get_live_fuel_price,
    get_district_weather,
    search_location
)

from app.markets import seed,all_markets

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine)
    db=SessionLocal()
    try: seed(db)
    finally: db.close()
    load_model()
    yield
app=FastAPI(title="Crop Market Intelligence API",version="1.0.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=[settings.frontend_origin,"http://127.0.0.1:5173"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
@app.get("/")
def root(): return {"message":"Crop Market Intelligence API","docs":"/docs"}
@app.get("/api/health")
def health():
    from app.ml import predictor
    return {"status":"ok","model_loaded":predictor._bundle is not None,"model_status":"trained model" if predictor._bundle is not None else "demo fallback"}

@app.get("/api/crops")
def crops():
    import pandas as pd

    path = settings.dataset_path

    try:
        df = pd.read_csv(
            path,
            usecols=["Crop", "Category"],
            encoding="cp1252",
            low_memory=False
        )

        df["Crop"] = df["Crop"].astype(str).str.strip()
        df["Category"] = df["Category"].astype(str).str.strip()

        df = df[
            df["Crop"].ne("")
            & df["Crop"].str.casefold().ne("nan")
        ]

        items = []

        for category in ["Fruit", "Vegetable"]:
            crop_names = sorted(
                df.loc[
                    df["Category"].str.casefold() == category.casefold(),
                    "Crop"
                ].unique().tolist()
            )

            items.extend([
                {"name": crop, "category": category}
                for crop in crop_names
            ])

        return {"items": items}

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to load crop list from dataset: {str(e)}"
        )

@app.get("/api/markets")
def markets(db:Session=Depends(get_db)):
    return {"items":[{"id":m.id,"name":m.name,"district":m.district,"region":m.region,"latitude":m.latitude,"longitude":m.longitude} for m in all_markets(db)]}
@app.post("/api/predictions/predict")
def prediction(p:PredictionInput):
    try:
        r=predict(p.model_dump())
        return {"crop":p.crop,"region":p.region,"predicted_price_lkr_per_kg":round(r["price"],2),"model_name":r["model_name"],"is_demo_fallback":r["demo"],"note":r["note"]}
    except Exception as e: raise HTTPException(503,str(e))


@app.post("/api/predictions/explain")
def prediction_explanation(p: PredictionInput):
    try:
        result = explain_prediction(p.model_dump())

        return {
            "crop": p.crop,
            "region": p.region,
            "predicted_price_lkr_per_kg": round(
                result["predicted_price"], 2
            ),
            "base_value_lkr_per_kg": round(
                result["base_value"], 4
            ),
            "explanation_method": result["explanation_method"],
            "top_features": result["features"][:10],
            "note": (
                "SHAP values explain how model features "
                "influence the predicted price. "
                "They do not establish causal relationships."
            )
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))

@app.get("/api/fuel/current")
async def current_fuel():
    try:
        return await get_live_fuel_price()
    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail=f"CPC fuel price retrieval failed: {str(e)}"
        )


@app.post("/api/weather/district")
async def district_weather(p: WeatherRequest):
    try:
        return await get_district_weather(
            p.region,
            p.prediction_date
        )
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(502, f"Weather service error: {str(e)}")



@app.get("/api/location/search")
async def location_search(q: str):
    try:
        print("LOCATION SEARCH QUERY:", repr(q))
        print("FUNCTION FILE:", search_location.__code__.co_filename)

        results = await search_location(q)

        print("LOCATION SEARCH RESULTS:", results)

        return {"items": results}

    except Exception as e:
        print("LOCATION SEARCH ERROR:", repr(e))
        raise HTTPException(
            status_code=502,
            detail=f"Location search error: {str(e)}"
        )

@app.post("/api/transport/distance")
async def route(p:DistanceInput):
    return await distance(p.origin_latitude,p.origin_longitude,p.destination_latitude,p.destination_longitude)


def build_recommendation_explanation(rows):
    """Explain why the highest-profit market was selected."""

    if not rows:
        return {
            "method": "profit_based_rule_explanation",
            "decision_rule": "highest_estimated_net_profit",
            "selected_market": None,
            "summary": "No market recommendations available.",
            "factors": [],
            "comparison": None,
            "market_comparison": []
        }

    best = rows[0]
    runner_up = rows[1] if len(rows) > 1 else None

    gross_revenue = best["gross_revenue_lkr"]
    transport_cost = best["transport_cost_lkr"]
    other_costs = best["other_costs_lkr"]
    net_profit = best["estimated_net_profit_lkr"]

    round_trip_distance = best["transport"]["round_trip_distance_km"]
    predicted_price = best["predicted_price_lkr_per_kg"]

    factors = [
        {
            "factor": "predicted_market_price",
            "value": round(predicted_price, 2),
            "unit": "LKR/kg",
            "impact": "revenue_driver",
            "explanation": (
                f"The predicted selling price is "
                f"LKR {predicted_price:.2f} per kg."
            )
        },
        {
            "factor": "gross_revenue",
            "value": round(gross_revenue, 2),
            "unit": "LKR",
            "impact": "increases_profit",
            "explanation": (
                f"Estimated gross revenue is LKR {gross_revenue:.2f}."
            )
        },
        {
            "factor": "round_trip_distance",
            "value": round(round_trip_distance, 2),
            "unit": "km",
            "impact": "affects_transport_cost",
            "explanation": (
                f"The round-trip distance is {round_trip_distance:.2f} km."
            )
        },
        {
            "factor": "transport_cost",
            "value": round(transport_cost, 2),
            "unit": "LKR",
            "impact": "reduces_profit",
            "explanation": (
                f"Estimated transportation cost is LKR {transport_cost:.2f}."
            )
        },
        {
            "factor": "other_costs",
            "value": round(other_costs, 2),
            "unit": "LKR",
            "impact": "reduces_profit",
            "explanation": (
                f"Additional operating costs are LKR {other_costs:.2f}."
            )
        },
        {
            "factor": "estimated_net_profit",
            "value": round(net_profit, 2),
            "unit": "LKR",
            "impact": "final_decision",
            "explanation": (
                f"Estimated net profit after costs is LKR {net_profit:.2f}."
            )
        }
    ]

    comparison = None

    if runner_up:
        profit_difference = (
            net_profit - runner_up["estimated_net_profit_lkr"]
        )

        comparison = {
            "runner_up_market": runner_up["market_name"],
            "runner_up_net_profit_lkr": round(
                runner_up["estimated_net_profit_lkr"], 2
            ),
            "profit_difference_lkr": round(profit_difference, 2),
            "explanation": (
                f"{best['market_name']} offers an estimated "
                f"LKR {profit_difference:.2f} more profit "
                f"than {runner_up['market_name']}."
            )
        }

    market_comparison = [
        {
            "rank": index + 1,
            "market_name": market["market_name"],
            "estimated_net_profit_lkr": round(
                market["estimated_net_profit_lkr"], 2
            ),
            "difference_from_best_lkr": round(
                net_profit - market["estimated_net_profit_lkr"], 2
            )
        }
        for index, market in enumerate(rows)
    ]

    return {
        "method": "profit_based_rule_explanation",
        "decision_rule": "highest_estimated_net_profit",
        "selected_market": best["market_name"],
        "summary": (
            f"{best['market_name']} was selected because it has "
            f"the highest estimated net profit among "
            f"{len(rows)} evaluated markets."
        ),
        "factors": factors,
        "comparison": comparison,
        "market_comparison": market_comparison
    }

@app.post("/api/recommendations")
async def recommendations(p:RecommendationInput,db:Session=Depends(get_db)):
    rows=[]
    try:
        f = await get_live_fuel_price()
        
        for m in all_markets(db):
            pp = p.model_dump()
            pp["region"] = m.name

            try:
                pr = predict(pp)
            except ValueError as e:
                if (
                    "No historical Rs/kg data found" in str(e)
                    or "Insufficient historical observations" in str(e)
                ):
                    print(f"Skipping unsupported market: {m.name}")
                    continue
                raise

            dist = await distance(
                p.origin_latitude,
                p.origin_longitude,
                m.latitude,
                m.longitude
            )

            roundtrip = 2 * dist["distance_km"]
            litres = roundtrip / p.vehicle_efficiency_kmpl
            fuelcost = litres * f["price_lkr_per_litre"]
            revenue = pr["price"] * p.quantity_kg

            rows.append({
                "market_id": m.id,
                "market_name": m.name,
                "district": m.district,
                "region": m.region,
                "latitude": m.latitude,
                "longitude": m.longitude,
                "predicted_price_lkr_per_kg": pr["price"],
                "model_name": pr["model_name"],
                "is_demo_fallback": pr["demo"],
                "distance": dist,
                "transport": {
                    "round_trip_distance_km": roundtrip,
                    "fuel_litres": litres,
                    "fuel_cost_lkr": fuelcost
                },
                "gross_revenue_lkr": revenue,
                "transport_cost_lkr": fuelcost,
                "other_costs_lkr": p.other_costs_lkr,
                "total_costs_lkr": fuelcost + p.other_costs_lkr,
                "estimated_net_profit_lkr": (
                    revenue - fuelcost - p.other_costs_lkr
                )
            })

            
        rows.sort(
            key=lambda x: x["estimated_net_profit_lkr"],
            reverse=True
        )

        explanation = build_recommendation_explanation(rows)

        return {
            "crop": p.crop,
            "quantity_kg": p.quantity_kg,
            "fuel": f,
            "recommendations": rows,
            "best_market": rows[0] if rows else None,
            "recommendation_explanation": explanation,
            "disclaimer": (
                "Estimates only. Verify market prices, routes, "
                "market access and additional costs before selling."
            )
        }

    except Exception as e: raise HTTPException(502,str(e))
