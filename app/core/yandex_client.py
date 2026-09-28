from collections.abc import AsyncGenerator
from typing import Optional, Tuple

import httpx
from fastapi import HTTPException, status

from app.core.config import settings


YANDEX_DISK_API_URL = 'https://cloud-api.yandex.net/v1/disk/resources'
REPORTS_FOLDER = 'QRKot Reports'


class YandexDiskClient:

    def __init__(self, token: str):
        self.headers = {'Authorization': f'OAuth {token}'}
        self._client: Optional[httpx.AsyncClient] = None

    async def __aenter__(self) -> 'YandexDiskClient':
        self._client = httpx.AsyncClient(headers=self.headers)
        return self

    async def __aexit__(self, exc_type, exc_value, traceback) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            raise RuntimeError(
                'YandexDiskClient должен использоваться '
                'как асинхронный контекстный менеджер.'
            )
        return self._client

    async def _create_folder(self) -> None:
        response = await self.client.put(
            YANDEX_DISK_API_URL,
            params={'path': REPORTS_FOLDER},
        )
        if response.status_code == status.HTTP_409_CONFLICT:
            return
        response.raise_for_status()

    async def create_excel_file(self, filename: str) -> Tuple[str, str]:
        await self._create_folder()
        file_path = f'{REPORTS_FOLDER}/{filename}'
        response = await self.client.get(
            f'{YANDEX_DISK_API_URL}/upload',
            params={
                'path': file_path,
                'overwrite': True,
            },
        )
        response.raise_for_status()
        upload_url = response.json().get('href')
        if not upload_url:
            raise ValueError(
                'Яндекс Диск не вернул ссылку для загрузки файла.'
            )
        return upload_url, file_path

    async def upload_file(self, upload_url: str, content: bytes) -> None:
        response = await self.client.put(
            upload_url,
            content=content,
        )
        response.raise_for_status()

    async def publish_file(self, file_path: str) -> str:
        response = await self.client.put(
            f'{YANDEX_DISK_API_URL}/publish',
            params={'path': file_path},
        )
        response.raise_for_status()

        response = await self.client.get(
            YANDEX_DISK_API_URL,
            params={'path': file_path},
        )
        response.raise_for_status()
        public_url = response.json().get('public_url')
        if not public_url:
            raise ValueError(
                'Яндекс Диск не вернул публичную ссылку на файл.'
            )
        return public_url


async def get_yandex_client() -> AsyncGenerator[YandexDiskClient, None]:
    if not settings.yandex_disk_token:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail='Токен Яндекс Диска не настроен.',
        )

    async with YandexDiskClient(settings.yandex_disk_token) as client:
        yield client
