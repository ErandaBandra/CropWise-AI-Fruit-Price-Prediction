
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    frontend_origin: str = "http://localhost:5173"
    database_url: str = "sqlite:///./crop_market.db"

    model_path: str = "app/ml/artifacts/cropwise_final_extra_trees.joblib"
    preprocessor_path: str = "app/ml/artifacts/cropwise_final_preprocessor.joblib"

    dataset_path: str = str(
    PROJECT_ROOT / "data" / "raw" / "HARTI_CropWise_Price_Weather_Final.csv"
)

    ors_api_key: str = ""
    fuel_price_lkr_per_litre: float = 360
    fuel_price_source: str = "Manual fallback - verify current official price"

    model_required: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()
