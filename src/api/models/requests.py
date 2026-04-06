from pydantic import BaseModel, Field, EmailStr


class LeadRequest(BaseModel):
    company_name: str = Field(min_length=2, max_length=200)
    contact_name: str = Field(min_length=2, max_length=100)
    contact_email: EmailStr
    industry: str
    company_size: str
    message: str = Field(min_length=10, max_length=2000)
