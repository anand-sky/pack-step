# Pack Step

CatBoost-based cardboard box packaging recommendation service for the corrugated packaging industry.

Given product dimensions and weight in SI units (meters, kilograms), the service recommends:

1. **Wrapping medium** — paper, plastic film, or flute medium
2. **Flute specification** — flute type (E/B/C/A) and paper grammage per layer (when flute medium)
3. **Wrapping rounds** — number of wrap layers
4. **Inner box dimensions** — estimated interior dimensions in mm
5. **FEFCO box style** — efficient corrugated box style code

## Requirements

- Python 3.12+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip

## Setup

```bash
cd pack-step
uv sync --dev
```

## Train models

Models are trained on synthetic data generated from physics-based rules (bootstrap labels). Retrain on real production data when available.

```bash
# Train all pipeline steps (~10k samples each)
uv run pack-step train --step all

# Train a single step
uv run pack-step train --step wrapping

# Generate dataset CSV only
uv run pack-step train-data --step wrapping
```

Check model status:

```bash
uv run pack-step status
```

## CLI usage

```bash
uv run pack-step recommend \
  --length 0.4 \
  --width 0.3 \
  --height 0.25 \
  --weight 8.5
```

Example output (abbreviated):

```json
{
  "inputs": {
    "length_m": 0.4,
    "width_m": 0.3,
    "height_m": 0.25,
    "weight_kg": 8.5
  },
  "calculations": {
    "derived_features": {
      "length_mm": 400.0,
      "volume_m3": 0.03,
      "density_kg_m3": 283.33,
      "fragility_proxy": 0.37
    },
    "wrapping_medium": { "medium": "paper", "confidence": 0.99 },
    "wrapping_rounds": { "rounds": 1, "confidence": 0.99 },
    "wrapping_weight": {
      "wrap_surface_area_m2": 0.59,
      "effective_gsm": 90.0,
      "rounds": 1,
      "wrapping_weight_kg": 0.0531,
      "weight_increase_kg": 0.0531
    },
    "inner_dimensions": {
      "clearance_per_side_mm": 5.15,
      "rule_inner_length_mm": 410.3,
      "predicted_inner_length_mm": 413.1,
      "length_increase_mm": 13.1
    },
    "weight_summary": {
      "product_weight_kg": 8.5,
      "wrapping_weight_kg": 0.0531,
      "total_packed_weight_kg": 8.5531,
      "weight_increase_percent": 0.62
    },
    "fefco": {
      "code": "0201",
      "product_volume_m3": 0.03,
      "inner_box_volume_m3": 0.034,
      "volume_waste_ratio": 0.14,
      "efficiency_score": 0.97
    }
  },
  "wrapping": { "medium": "paper", "rounds": 1 },
  "inner_dimensions": { "length_mm": 410.3, "width_mm": 310.3, "height_mm": 270.3 },
  "fefco": { "code": "0201", "name": "Regular Slotted Container", "efficiency_score": 0.97 }
}
```

Each pipeline step exposes named values under `calculations`: derived features, wrapping weight from gsm × surface area × rounds, inner dimension clearance breakdown, total packed weight, and FEFCO volume efficiency.

## API usage

Start the server:

```bash
uv run uvicorn pack_step.api.app:app --reload
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Recommend packaging:

```bash
curl -X POST http://127.0.0.1:8000/v1/recommend \
  -H "Content-Type: application/json" \
  -d '{"length_m": 0.4, "width_m": 0.3, "height_m": 0.25, "weight_kg": 8.5}'
```

## Pipeline architecture

```
ProductInput (SI) → feature engineering → wrapping medium
  → [flute + grammage if flute_medium] → wrapping rounds
  → inner dimensions → FEFCO style → PackagingRecommendation
```

Each step has its own CatBoost model (`.cbm` in `models/`). If models are missing, the service falls back to rule-based recommendations.

## Tests

```bash
uv run pytest
```

## Notes

- Synthetic training labels are heuristics, not production ground truth.
- FEFCO efficiency scores use simplified volume-waste heuristics, not full blank CAD optimization.
- Grammage values are snapped to standard gsm grades: 80, 90, 110, 120, 125, 140, 150, 175, 200.
