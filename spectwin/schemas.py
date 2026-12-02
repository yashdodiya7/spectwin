"""Shared data contracts. Every module talks to every other module only through these types.

Units: lengths in mm, mass in g, density in kg/m^3, volume in mm^3.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class PartClass(str, Enum):
    HEX_BOLT = "hex_bolt"  # DIN 933
    HEX_NUT = "hex_nut"  # DIN 934
    WASHER = "washer"  # DIN 125

    @property
    def din(self) -> str:
        return {"hex_bolt": "DIN 933", "hex_nut": "DIN 934", "washer": "DIN 125"}[self.value]


class Source(str, Enum):
    """Where a value came from (provenance)."""

    PHOTO = "photo"
    DATASHEET = "datasheet"
    DIN_TABLE = "din_table"
    VLM = "vlm"
    LLM = "llm"
    DEFAULT = "default"
    HUMAN = "human"


class Value(BaseModel):
    """A number with its provenance and confidence."""

    value: float
    unit: str = "mm"
    source: Source
    ref: str | None = None  # e.g. "DIN 933 M8 row", "datasheet p.2", "photo_003.jpg"
    confidence: float = Field(1.0, ge=0.0, le=1.0)


# --- perception -------------------------------------------------------------
class Measurement(BaseModel):
    image_path: str
    mm_per_px: float
    length_mm: float  # long side of minAreaRect
    width_mm: float  # short side of minAreaRect
    head_width_mm: float | None = None  # bolts: max width near one end
    shank_width_mm: float | None = None  # bolts: median width along the shank
    inner_diameter_mm: float | None = None  # nuts/washers: hole, if visible
    mask_path: str | None = None
    segmenter: str = "otsu"  # otsu | sam
    confidence: float = Field(1.0, ge=0.0, le=1.0)


# --- classification ---------------------------------------------------------
class Classification(BaseModel):
    part_class: PartClass
    attributes: dict[str, Any] = Field(default_factory=dict)  # e.g. {"finish": "zinc"}
    confidence: float = Field(1.0, ge=0.0, le=1.0)
    model: str = ""


# --- spec -------------------------------------------------------------------
class PartSpec(BaseModel):
    """Fully resolved geometry for a CAD template.

    dims keys per class (DIN symbols):
      hex_bolt: d (thread), l (length), s (across flats), k (head height)
      hex_nut:  d, s, m (nut height)
      washer:   d1 (inner), d2 (outer), h (thickness)
    """

    part_class: PartClass
    din: str
    designation: str  # e.g. "M8x30", "M8", "8.4"
    dims: dict[str, Value]
    material: str = "steel"
    density_kg_m3: Value | None = None
    datasheet_mass_g: Value | None = None
    article_no: str | None = None

    def dim(self, key: str) -> float:
        return self.dims[key].value


# --- CAD --------------------------------------------------------------------
class MassProps(BaseModel):
    volume_mm3: float
    mass_g: float
    center_of_mass_mm: tuple[float, float, float]
    inertia_kg_m2: list[list[float]]  # 3x3 about COM, SI units for URDF


# --- verification -----------------------------------------------------------
class CheckResult(BaseModel):
    name: str  # silhouette_iou | din_tolerance | physics_mass
    passed: bool
    score: float  # normalised 0..1 contribution to confidence
    value: float | None = None
    threshold: float | None = None
    detail: str = ""
    skipped: bool = False  # e.g. no datasheet weight available


class VerificationReport(BaseModel):
    checks: list[CheckResult]

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks if not c.skipped)

    @property
    def confidence(self) -> float:
        active = [c.score for c in self.checks if not c.skipped]
        return sum(active) / len(active) if active else 0.0


# --- output -----------------------------------------------------------------
class TwinStatus(str, Enum):
    ACCEPTED = "accepted"
    HUMAN_REVIEW = "human_review"
    FAILED = "failed"


class GraspPoint(BaseModel):
    position_mm: tuple[float, float, float]
    approach: tuple[float, float, float]  # unit vector
    width_mm: float
    kind: str = "parallel_jaw"


class TwinRecord(BaseModel):
    twin_id: str
    status: TwinStatus
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    classification: Classification
    measurement: Measurement
    spec: PartSpec
    mass_props: MassProps | None = None
    verification: VerificationReport
    attempts: int = 1
    revision_log: list[str] = Field(default_factory=list)
    grasp_points: list[GraspPoint] = Field(default_factory=list)
    files: dict[str, str] = Field(default_factory=dict)  # {"step": ..., "glb": ..., "ifc": ..., "urdf": ...}
