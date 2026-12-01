from pydantic import BaseModel, Field
from datetime import date
class PredictionInput(BaseModel):
    crop:str
    crop_category:str=Field(pattern="^(Fruit|Vegetable)$")
    region:str
    prediction_date:date
    temperature:float=28
    rainfall:float=0
    humidity:float=70
    yield_impact:float=0
class RecommendationInput(PredictionInput):
    quantity_kg:float=Field(gt=0)
    origin_latitude:float=Field(ge=-90,le=90)
    origin_longitude:float=Field(ge=-180,le=180)
    vehicle_efficiency_kmpl:float=Field(default=8,gt=0)
    other_costs_lkr:float=Field(default=0,ge=0)
class DistanceInput(BaseModel):
    origin_latitude:float
    origin_longitude:float
    destination_latitude:float
    destination_longitude:float

class WeatherRequest(BaseModel):
    region: str
    prediction_date: date


class LocationSearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=150)
