from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.category import CategoryOut


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    categories: list[CategoryOut]


class PreferencesUpdate(BaseModel):
    category_ids: list[int] = Field(default_factory=list)
