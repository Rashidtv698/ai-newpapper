from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import User
from app.schemas.user import PreferencesUpdate, UserOut
from app.services.categories import get_categories_by_ids

router = APIRouter()

CurrentUser = Annotated[User, Depends(get_current_user)]
DbSession = Annotated[Session, Depends(get_db)]


@router.get("", response_model=UserOut)
def read_me(current_user: CurrentUser) -> User:
    return current_user


@router.put("/preferences", response_model=UserOut)
def update_preferences(
    payload: PreferencesUpdate, current_user: CurrentUser, db: DbSession
) -> User:
    categories = get_categories_by_ids(db, payload.category_ids)
    if len(categories) != len(set(payload.category_ids)):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="One or more category ids are invalid",
        )

    current_user.categories = categories
    db.commit()
    return current_user
