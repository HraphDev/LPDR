"""Enforce the YOLO import boundary."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {Path("src/pipeline/detector.py"), *Path("ml/detection").rglob("*.py")}


def test_ultralytics_only_imported_in_detection_modules() -> None:
    """Reject ultralytics imports outside the detector and detection package."""
    for path in ROOT.rglob("*.py"):
        relative = path.relative_to(ROOT)
        if ".git" in relative.parts or ".venv" in relative.parts or relative in ALLOWED:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            assert not any(name.startswith("ultralytics") for name in names), (
                f"{relative} importe ultralytics hors du module de détection"
            )


TORCH_ALLOWED = {*Path("ml/detection").rglob("*.py"), *Path("ml/segmentation").rglob("*.py"), *Path("ml/ocr").rglob("*.py"),
                 Path("src/pipeline/box_scorer.py"), Path("src/pipeline/crnn_reader.py")}


def test_torch_only_imported_for_detection_and_segmentation() -> None:
    """PyTorch : détection YOLO, segmentation et second lecteur CRNN (décisions du 2026-12-21) ; pas ailleurs."""
    for path in ROOT.rglob("*.py"):
        relative = path.relative_to(ROOT)
        if ".git" in relative.parts or ".venv" in relative.parts or relative in TORCH_ALLOWED or relative.parts[0] == "tests":
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            assert not any(name == "torch" or name.startswith("torch.") for name in names), (
                f"{relative} importe torch hors de la détection, de la segmentation et du second lecteur"
            )


def test_easyocr_only_imported_in_second_reader_package() -> None:
    """EasyOCR : second lecteur seulement (décision du 2026-12-21), confiné à ml/ocr/."""
    allowed = set(Path("ml/ocr").rglob("*.py"))
    for path in ROOT.rglob("*.py"):
        relative = path.relative_to(ROOT)
        if ".git" in relative.parts or ".venv" in relative.parts or relative in allowed:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            assert not any(name.split(".")[0] in {"easyocr", "paddleocr"} for name in names), (
                f"{relative} importe un OCR externe hors de ml/ocr/"
            )
