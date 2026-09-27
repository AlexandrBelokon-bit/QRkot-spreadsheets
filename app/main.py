from fastapi import FastAPI

from app.routers import main_router
from app.core.config import settings


app = FastAPI(
    title=settings.app_title,
    description=(
        'API благотворительного фонда QRKot для управления '
        'целевыми проектами и пожертвованиями.'
    ),
)

app.include_router(main_router)
