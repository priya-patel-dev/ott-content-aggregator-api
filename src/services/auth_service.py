from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.user import User
from src.schemas.user import UserCreate
from src.core.security import hash_password


async def register_user(
    db: AsyncSession,
    user_data: UserCreate
) -> User:

    # Check whether email already exists
    result = await db.execute(
        select(User).where(
            User.email == str(user_data.email)
        )
    )

    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise ValueError("Email already registered")

    # Hash the password
    hashed_password = hash_password(user_data.password)

    # Create new user
    new_user = User(
        username=user_data.username,
        email=str(user_data.email),
        hashed_password=hashed_password
    )

    # Save user in database
    db.add(new_user)

    await db.commit()

    await db.refresh(new_user)

    return new_user