from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase
from app.models import CharityProject
from app.schemas import CharityProjectCreate, CharityProjectUpdate


class CRUDCharityProject(
    CRUDBase[
        CharityProject,
        CharityProjectCreate,
        CharityProjectUpdate,
    ]
):
    async def get_by_name(
        self,
        name: str,
        session: AsyncSession,
    ) -> Optional[CharityProject]:
        project = await session.execute(
            select(CharityProject).where(CharityProject.name == name)
        )
        return project.scalars().first()

    async def get_projects_by_completion_rate(
        self,
        session: AsyncSession,
    ) -> list[CharityProject]:
        close_date = func.julianday(CharityProject.close_date)
        create_date = func.julianday(CharityProject.create_date)
        collection_time = close_date - create_date

        projects = await session.execute(
            select(CharityProject)
            .where(
                CharityProject.fully_invested.is_(True),
                CharityProject.close_date.is_not(None),
            )
            .order_by(collection_time)
        )
        return list(projects.scalars().all())


charity_project_crud = CRUDCharityProject(CharityProject)
