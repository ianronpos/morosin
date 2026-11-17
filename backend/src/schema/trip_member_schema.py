from pydantic import BaseModel, ConfigDict, Field

class TripMemberBase(BaseModel): 
    trip_id: int

class TripMemberOut(TripMemberBase): 
    user_id: int
    trip_member_id: int

    model_config = ConfigDict(from_attributes=True)
    
class TripMemberCreate(TripMemberBase): 
    pass