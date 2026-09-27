from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_async_session
from app.core.user import current_superuser
from app.core.yandex_client import YandexDiskClient, get_yandex_client
from app.crud import charity_project_crud
from app.services.yandex_api import create_simple_report


router = APIRouter()


@router.post(
    '/report',
    response_model=str,
    dependencies=[Depends(current_superuser)],
    summary='Создать отчёт по закрытым проектам',
)
async def create_report(
    session: AsyncSession = Depends(get_async_session),
    yandex_client: YandexDiskClient = Depends(get_yandex_client),
):
    projects = await charity_project_crud.get_projects_by_completion_rate(
        session
    )
    if not projects:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Нет закрытых проектов для формирования отчёта.',
        )

    try:
        return await create_simple_report(projects, yandex_client)
    except Exception as error:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Не удалось создать и загрузить отчёт на Яндекс Диск.',
        ) from error
