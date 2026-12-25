"""Contrats HTTP pour les résultats de détection."""

from pydantic import BaseModel, Field, computed_field

from backend.app.province import province_name


class PlateDetectionResponse(BaseModel):
    """Résultat reconnu pour une seule boîte de plaque."""

    text: str
    confidence: float = Field(ge=0.0, le=1.0)
    bounding_box: tuple[int, int, int, int]
    status: str

    @computed_field
    @property
    def province(self) -> str | None:
        """Préfecture ou province du code de fin de plaque, à titre d'information."""

        return province_name(self.text)


class ImageDetectionResponse(BaseModel):
    """Réponse persistée d'une analyse image."""

    status: str
    detection_id: int
    detected: bool
    plate: PlateDetectionResponse | None
    plates: list[PlateDetectionResponse]
    processing_time_ms: int
