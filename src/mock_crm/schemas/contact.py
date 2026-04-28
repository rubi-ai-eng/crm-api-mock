import datetime as dt

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ContactBase(BaseModel):
    company_id: str
    first_name: str = Field(..., min_length=1, max_length=128)
    last_name: str = Field(..., min_length=1, max_length=128)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=64)
    title: str | None = Field(default=None, max_length=255)


class ContactCreate(ContactBase):
    pass


class ContactUpdate(BaseModel):
    company_id: str | None = None
    first_name: str | None = Field(default=None, min_length=1, max_length=128)
    last_name: str | None = Field(default=None, min_length=1, max_length=128)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=64)
    title: str | None = Field(default=None, max_length=255)


class ContactRead(ContactBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: dt.datetime
    updated_at: dt.datetime
    deleted_at: dt.datetime | None = None
