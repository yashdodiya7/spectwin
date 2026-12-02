# SpecTwin

Spec-grounded digital twin agent: **photo + product spec → verified parametric CAD twin**.

Photos identify and measure the part; DIN norms / datasheets provide exact geometry; a verifier
(silhouette IoU, DIN tolerance, physics/mass) must pass before a twin is accepted. Every value
carries provenance and a confidence score; low-confidence parts go to human review.

## Pipeline

```
photo ─► perception (ArUco scale, mask, minAreaRect) ─┐
photo ─► classify (VLM: bolt / nut / washer) ─────────┼─► spec (datasheet LLM + DIN SQL lookup)
                                                      │        │
                                                      │        ▼
                                                      │   CAD build (CadQuery template)
                                                      │        │
                                                      └──► verify: IoU · DIN tolerance · mass
                                                               │
                                       pass ◄──────────────────┤──► fail: revise spec (≤3) ─► human review
                                         │
                     STEP · GLB · IFC · URDF · twin.json
```

## Layout

```
spectwin/
  config.py        settings (.env), paths, thresholds
  schemas.py       shared Pydantic contracts between all modules
  perception/      aruco.py, segment.py, measure.py
  specs/           din_db.py, seed_din.py, extract.py, data/din.sqlite
  classify/        vlm.py
  cad/             builder.py, templates/{hex_bolt,hex_nut,washer}.py
  verify/          silhouette.py, tolerance.py, physics.py
  agent/           state.py, graph.py (LangGraph)
  export/          geometry.py (STEP/GLB), ifc.py, urdf.py, twin_json.py
  sim/             optional PyBullet drop test
eval/              run_eval.py
data/              photos/, datasheets/, markers/
outputs/           generated twins
app.py             Streamlit UI
```

## Setup (Windows, Python 3.11)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"          # core
pip install -e ".[sim]"          # optional: PyBullet
pip install -e ".[sam]"          # optional: Segment Anything (torch, large)
copy .env.example .env           # add ANTHROPIC_API_KEY
```

## Results

_To be filled from `eval/run_eval.py`: dimension error (mm) per class, silhouette IoU,
first-pass vs. after-refinement acceptance rate, runtime per part, blur/lighting robustness._
