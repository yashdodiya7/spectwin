"""Smoke test: heavy dependencies import and core contracts validate."""
from spectwin.schemas import PartClass, PartSpec, Source, Value


def test_imports():
    import cadquery  # noqa: F401
    import cv2
    import ifcopenshell  # noqa: F401
    import langgraph  # noqa: F401
    import trimesh  # noqa: F401

    assert hasattr(cv2, "aruco")


def test_partspec_roundtrip():
    spec = PartSpec(
        part_class=PartClass.HEX_BOLT,
        din="DIN 933",
        designation="M8x30",
        dims={k: Value(value=v, source=Source.DIN_TABLE) for k, v in
              {"d": 8, "l": 30, "s": 13, "k": 5.3}.items()},
    )
    assert PartSpec.model_validate_json(spec.model_dump_json()).dim("s") == 13
