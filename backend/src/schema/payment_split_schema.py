from pydantic import BaseModel, ConfigDict, Field, field_validator
from datetime import datetime 

class PaymentSplitBase(BaseModel):  
    user_id: int

class PaymentSplitCreate(PaymentSplitBase): 
    user_ids = list[int] = Field(min_length=1)

    @field_validator("user_ids")
    @classmethod
    def unique_users(cls, v): 
        if len(set(v)) != len(v): 
            raise ValueError("Hay participantes repetidos")
        return v 

class PaymentSplitOut(PaymentSplitBase): 
    model_config = ConfigDict(from_attributes=True)

    payment_id: int 
    created_at: datetime