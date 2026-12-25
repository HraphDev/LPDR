"""Accès objet MinIO sans dépendance vers le backend FastAPI."""

from io import BytesIO

from minio import Minio
from minio.error import S3Error


class FileManager:
    """Stocke et récupère des octets dans un bucket MinIO."""

    def __init__(
        self,
        endpoint: str,
        access_key: str,
        secret_key: str,
        bucket: str,
        secure: bool = False,
        client: Minio | None = None,
    ) -> None:
        if not bucket:
            raise ValueError("Le nom du bucket MinIO est obligatoire.")
        if client is None and not all((endpoint, access_key, secret_key)):
            raise ValueError("Les paramètres de connexion MinIO doivent être configurés.")
        self._client = client or Minio(
            endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure,
        )
        self._bucket = bucket

    def upload_bytes(self, object_key: str, content: bytes, content_type: str) -> str:
        """Crée le bucket si nécessaire et téléverse le contenu."""

        self._validate_object_key(object_key)
        if not content:
            raise ValueError("Un fichier vide ne peut pas être téléversé.")
        if not content_type:
            raise ValueError("Le type MIME est obligatoire.")
        self._ensure_bucket()
        result = self._client.put_object(
            self._bucket,
            object_key,
            BytesIO(content),
            length=len(content),
            content_type=content_type,
        )
        return result.etag

    def download_bytes(self, object_key: str) -> bytes:
        """Télécharge un objet et ferme la réponse réseau."""

        self._validate_object_key(object_key)
        response = self._client.get_object(self._bucket, object_key)
        try:
            return response.read()
        finally:
            response.close()
            response.release_conn()

    def delete_object(self, object_key: str) -> None:
        """Supprime un objet du bucket."""

        self._validate_object_key(object_key)
        self._client.remove_object(self._bucket, object_key)

    def _ensure_bucket(self) -> None:
        """Crée le bucket uniquement s'il n'existe pas."""

        if not self._client.bucket_exists(self._bucket):
            try:
                self._client.make_bucket(self._bucket)
            except S3Error as exc:
                if exc.code not in {"BucketAlreadyExists", "BucketAlreadyOwnedByYou"}:
                    raise

    @staticmethod
    def _validate_object_key(object_key: str) -> None:
        """Refuse les clés absolues et les segments de remontée."""

        segments = object_key.split("/")
        if (
            not object_key
            or object_key.startswith("/")
            or "\\" in object_key
            or any(segment in {"", ".", ".."} for segment in segments)
        ):
            raise ValueError("La clé MinIO doit être relative et sans segment interdit.")
