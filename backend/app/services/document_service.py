
import hashlib


class DocumentService:

    @staticmethod
    def generate_checksum(file_data: bytes) -> str:
        """Generate a SHA-256 checksum for a document."""

        return hashlib.sha256(file_data).hexdigest()

