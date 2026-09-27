from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models import Donation, User
from app.schemas import DonationCreate


class CRUDDonation(
    CRUDBase[
        Donation,
        DonationCreate,
        DonationCreate,
    ]
):
    async def create(
        self,
        obj_in: DonationCreate,
        user: User,
        session: AsyncSession,
    ) -> Donation:
        obj_data = obj_in.model_dump()
        db_obj = Donation(**obj_data, user_id=user.id)
        session.add(db_obj)
        await session.flush()
        return db_obj

    async def get_by_user(
        self,
        user: User,
        session: AsyncSession,
    ) -> List[Donation]:
        donations = await session.execute(
            select(Donation)
            .where(Donation.user_id == user.id)
            .order_by(Donation.id)
        )
        return list(donations.scalars().all())


donation_crud = CRUDDonation(Donation)
