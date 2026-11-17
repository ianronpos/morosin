from pydantic import BaseModel, ConfigDict, Field, model_validator
from datetime import datetime 
from crud.exceptions import TripDateCoherence

class TripBase(BaseModel): 
    trip_name: str
    currency: str | None = Field(default=None, max_length=10)
    start_date: datetime | None = Field(default=None)
    end_date: datetime | None = Field(default=None)

class TripCreate(TripBase): 
    creator_id: int

    @model_validator(mode="after")
    def validate_dates(self): 
        if self.start_date is not None and self.end_date is not None: 
            if self.start_date >= self.end_date: 
                raise TripDateCoherence(self.start_date, self.end_date)
        return self

class TripUpdate(TripBase): 
    trip_id: int
    trip_name: str | None = Field(default=None)
    currency: str | None = Field(default=None, max_length=10)
    start_date: datetime | None = Field(default=None)
    end_date: datetime | None = Field(default=None)

class TripOut(TripBase): 
    trip_id: int
    creator_id: int

    model_config = ConfigDict(from_attributes=True)