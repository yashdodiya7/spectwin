"""Central configuration: paths, thresholds, model ids. Values can be overridden via .env."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

# --- paths -----------------------------------------------------------------
DATA_DIR = ROOT / "data"
PHOTOS_DIR = DATA_DIR / "photos"
DATASHEETS_DIR = DATA_DIR / "datasheets"
MARKERS_DIR = DATA_DIR / "markers"
OUTPUT_DIR = Path(os.getenv("SPECTWIN_OUTPUT_DIR", ROOT / "outputs"))
DIN_DB_PATH = ROOT / "spectwin" / "specs" / "data" / "din.sqlite"

# --- perception ------------------------------------------------------------
ARUCO_DICT = os.getenv("SPECTWIN_ARUCO_DICT", "DICT_4X4_50")
ARUCO_MARKER_MM = float(os.getenv("SPECTWIN_ARUCO_MARKER_MM", "40.0"))  # printed edge length
USE_SAM = os.getenv("SPECTWIN_USE_SAM", "0") == "1"

# --- verification thresholds ----------------------------------------------
IOU_MIN = float(os.getenv("SPECTWIN_IOU_MIN", "0.85"))
MASS_REL_TOL = float(os.getenv("SPECTWIN_MASS_REL_TOL", "0.10"))  # +/-10 % vs datasheet
DIM_ABS_TOL_MM = float(os.getenv("SPECTWIN_DIM_ABS_TOL_MM", "0.5"))  # photo measurement slack
MAX_RETRIES = int(os.getenv("SPECTWIN_MAX_RETRIES", "3"))
ACCEPT_CONFIDENCE = float(os.getenv("SPECTWIN_ACCEPT_CONFIDENCE", "0.7"))

# --- materials (kg/m^3) ----------------------------------------------------
DENSITY_KG_M3: dict[str, float] = {
    "steel": 7850.0,
    "steel_zinc_plated": 7850.0,
    "stainless_a2": 7900.0,
    "stainless_a4": 8000.0,
    "brass": 8500.0,
    "aluminium": 2700.0,
}
DEFAULT_MATERIAL = "steel"

# --- LLM / VLM -------------------------------------------------------------
LLM_PROVIDER = os.getenv("SPECTWIN_LLM_PROVIDER", "anthropic")  # anthropic | gemini | offline
ANTHROPIC_MODEL = os.getenv("SPECTWIN_ANTHROPIC_MODEL", "claude-sonnet-5-5")
GEMINI_MODEL = os.getenv("SPECTWIN_GEMINI_MODEL", "gemini-2.5-flash")
