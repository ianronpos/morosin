from pydantic import BaseModel, EmailStr, ConfigDict, Field, model_validator

class UserBase(BaseModel): 
    user_name: str = Field(min_length=3, max_length=255)

class UserOut(UserBase): 
    user_id: int
    email: EmailStr = Field(max_length=255)
    model_config = ConfigDict(from_attributes=True)

class UserUpdate(UserBase): 
    current_password: str = Field(min_length=1, max_length=72, repr=False)

    user_name: str | None = Field(default=None, min_length=3, max_length=255) 
    email: EmailStr | None = Field(default=None, max_length=255)
    password: str | None = Field(default=None, min_length=10, max_length=72, repr=False)

    @model_validator(mode="after")
    def something_to_change(self): 
        if self.user_name is None and self.email is None and self.password is None: 
            raise ValueError("Nothing to change")
        return self 

class CreateUserRequest(UserBase): 
    email: EmailStr = Field(max_length=255)
    password: str = Field(min_length=10, max_length=72, repr=False)

class UserLogued(BaseModel): 
    user_name: str | None = Field(default=None, min_length=3, max_length=255)
    user_id: int

class UserLogin(BaseModel): 
    user_name: str | None = Field(default=None, min_length=3, max_length=255)
    password: str = Field(min_length=10, max_length=72, repr=False)
    email: EmailStr | None = Field(default=None, max_length=255)

    @model_validator(mode="after")
    def user_name_or_email(self): 
        if self.user_name is None and self.email is None: 
            raise ValueError("Hay que indicar user_name o email")
        return self


