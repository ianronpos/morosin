from pydantic import BaseModel, ConfigDict, Field, field_validator
from  datetime import datetime
from .payment_split_schema import PaymentSplitOut

class PaymentBase(BaseModel): 
    pass

class PaymentSummary(PaymentBase):  
    model_config = ConfigDict(from_attributes=True)

    trip_id: int
    payment_id: int
    created_by: int 
    paid_by: int
    amount: int 
    name: str

class PaymentOut(PaymentSummary): 
    description: str | None
    createdAt: datetime
    participants: list[int] = []

    @field_validator("participants", mode="before")
    @classmethod
    def splits_to_id(cls, v): 
        return [s.user_id if hasattr(s, "user_id") else s for s in v]

class PaymentCreate(PaymentBase): 
    # The created_by field is taken from the user 
    paid_by: int
    amount: int  = Field(gt=0) 
    name: str
    description: str | None = None 
    participants: list[int] = Field(min_length=1)
    
    @field_validator("participants")
    @classmethod
    def unique_participants(cls, v): 
        if len(set(v)) != len(v): 
            raise ValueError("Hay participantes repetidos")
        return v

class PaymentUpdate(PaymentBase): 
    paid_by: int | None = None
    amount: int | None = Field(gt=0, default=None)
    name: str | None = None 
    description: str | None = None 