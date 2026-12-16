
import os
from functools import lru_cache

from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()


class StorageService:

    def __init__(self):
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_SECRET_KEY")
        bucket_name = os.getenv("SUPABASE_STORAGE_BUCKET")

        if not url or not key or not bucket_name:
            raise RuntimeError(
                "Supabase storage configuration is missing."
            )

        self.client: Client = create_client(url, key)
        self.bucket_name = bucket_name
        self.bucket = self.client.storage.from_(bucket_name)

    def check_connection(self) -> bool:
        """Verify storage connectivity and bucket privacy."""

        bucket_info = self.client.storage.get_bucket(
            self.bucket_name
        )

        if bucket_info.public:
            raise RuntimeError(
                "Storage bucket must not be public."
            )

        return True

    def upload_file(
        self,
        storage_path: str,
        file_data: bytes,
        content_type: str = "application/pdf"
    ):
        """Upload a file without overwriting existing files."""

        return self.bucket.upload(
            path=storage_path,
            file=file_data,
            file_options={
                "content-type": content_type,
                "upsert": "false"
            }
        )

    def download_file(self, storage_path: str) -> bytes:
        """Download a file from private storage."""

        return self.bucket.download(storage_path)

    def delete_file(self, storage_path: str):
        """Remove a file from storage."""

        return self.bucket.remove([storage_path])


@lru_cache(maxsize=1)
def get_storage_service() -> StorageService:
    return StorageService()
