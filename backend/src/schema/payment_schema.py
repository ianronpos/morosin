from pydantic import BaseModel, ConfigDict, Field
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
    splits: list[PaymentSplitOut] = []

class PaymentCreate(PaymentBase): 
    # The created_by field is taken from the user 
    paid_by: int
    amount: int  = Field(gt=0) 
    name: str
    description: str | None = None 


class PaymentUpdate(PaymentBase): 
    payment_id: int
    paid_by: int | None = None
    amount: int | None = Field(gt=0, default=None)
    name: str | None = None 
    description: str | None = None 