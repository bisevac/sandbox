# Oceans of the World

A rotatable globe. Hover an ocean to see its name and stats; the species living in
it are marked on the globe and listed in the side panel.

The interface itself is in Turkish.

## Running it

Double-click `index.html`. No build step, no server, no npm, no API key.

## Features

- **Five oceans** — Pacific, Atlantic, Indian, Southern, Arctic. Area, deepest
  point, average depth and a short introduction for each.
- **40 species** — each with an emoji, common name, Latin name, length, the depth
  range it lives at, and a position on the globe.
- **Coastlines** generated from Natural Earth 110m land data, so there is no
  dependency on an external map service.

## Files

| File | Purpose |
|---|---|
| `index.html` | The whole app: ocean and species data, globe rendering, side panel |
| `ocean-map-data.js` | **Generated file.** Coastline rings. Do not edit by hand. |
| `data/land-110m.json` | Source TopoJSON (Natural Earth 110m land) |
| `tools/build_ocean_data.py` | Converts `data/land-110m.json` → `ocean-map-data.js` |

To regenerate the coastlines, run this **from the project root** — the script
resolves its paths relative to the working directory:

```bash
python3 tools/build_ocean_data.py
```

## Note

This project used to live as `okyanuslar.html` alongside the weather map. When it
was split into its own folder it was renamed to `index.html` so that it resolves
at the root of its published URL.
