from pydantic import BaseModel, ConfigDict, Field, model_validator
from datetime import date
from crud.exceptions import TripDateCoherence

class TripBase(BaseModel): 
    trip_name: str
    currency: str | None = Field(default=None, max_length=10)
    start_date: date | None = Field(default=None)
    end_date: date | None = Field(default=None)

class TripCreate(TripBase): 

    @model_validator(mode="after")
    def validate_dates(self): 
        if self.start_date is not None and self.end_date is not None: 
            if self.start_date >= self.end_date: 
                raise TripDateCoherence(self.start_date, self.end_date)
        return self

class TripUpdate(TripBase): 
    trip_name: str | None = Field(default=None)
    currency: str | None = Field(default=None, max_length=10)
    start_date: date | None = Field(default=None)
    end_date: date | None = Field(default=None)

class TripOut(TripBase): 
    trip_id: int
    creator_id: int

    model_config = ConfigDict(from_attributes=True)