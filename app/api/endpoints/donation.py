from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.user import current_superuser, current_user
from app.crud import donation_crud
from app.models import User
from app.schemas import DonationCreate, DonationDB, DonationDBShort
from app.services import investment_process


router = APIRouter()


@router.post(
    '/',
    response_model=DonationDBShort,
    response_model_exclude_none=True,
    summary='Создать пожертвование',
)
async def create_donation(
    donation_in: DonationCreate,
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_async_session),
):
    new_donation = await donation_crud.create(
        donation_in,
        user,
        session,
    )

    return await investment_process(new_donation, session)


@router.get(
    '/my',
    response_model=List[DonationDBShort],
    summary='Получить свои пожертвования',
)
async def get_my_donations(
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_async_session),
):
    return await donation_crud.get_by_user(user, session)


@router.get(
    '/',
    response_model=List[DonationDB],
    dependencies=[Depends(current_superuser)],
    summary='Получить список всех пожертвований',
)
async def get_all_donations(
    session: AsyncSession = Depends(get_async_session),
):
    return await donation_crud.get_multi(session)
