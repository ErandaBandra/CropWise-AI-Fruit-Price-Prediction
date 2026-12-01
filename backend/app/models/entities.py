from sqlalchemy import String, Float, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from app.models.database import Base
class Market(Base):
    __tablename__="markets"
    id: Mapped[int]=mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(120),unique=True)
    district: Mapped[str]=mapped_column(String(80))
    region: Mapped[str]=mapped_column(String(80))
    latitude: Mapped[float]=mapped_column(Float)
    longitude: Mapped[float]=mapped_column(Float)
    active: Mapped[bool]=mapped_column(Boolean,default=True)
