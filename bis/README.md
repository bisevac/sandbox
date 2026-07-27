# Türkiye Weather Map

A single-page app showing current weather for all 81 Turkish provinces on a map of
Türkiye. Hover a province for a summary, click it for a 7-day forecast.

The interface itself is in Turkish.

## Running it

Double-click `index.html`. No build step, no server, no npm, no API key.

## Features

- **81 provinces** on a hand-built SVG map (no dependency on an external map service)
- **Hover** → temperature, humidity, precipitation, wind
- **Click** → 7-day forecast (max/min, chance of rain, wind, weather icon)
- **Three modes** → temperature / precipitation / wind; map colouring and legend change with the mode
- **Province search** → insensitive to Turkish diacritics (`istanbul` → İstanbul, `sanli` → Şanlıurfa)
- **Ranking** → top 5 / bottom 5 provinces for the active mode, each clickable
- **Offline behaviour** → the map renders in grey, with an error bar and a "retry" action

## Files

| File | Purpose |
|---|---|
| `index.html` | The whole app: styles, state, data layer, rendering |
| `map-data.js` | **Generated file.** SVG path + centre coordinate per province. Do not edit by hand. |
| `data/tr-cities.json` | Source GeoJSON (province boundaries) |
| `tools/build_map_data.py` | Converts `data/tr-cities.json` → `map-data.js` |
| `docs/superpowers/specs/` | Design document (written in Turkish) |
| `docs/superpowers/plans/` | Implementation plan (written in Turkish) |

To regenerate the map:

```bash
python3 tools/build_map_data.py
```

## Data source

[Open-Meteo](https://open-meteo.com/) Forecast API — free, no API key required.
On load, data for all 81 provinces is fetched in a **single request**; switching
modes does not trigger another one.

Provinces are matched to results by the **order** of the coordinates sent in the
request, not by name. If the returned array length does not match the number of
provinces sent, no data is displayed at all — this prevents a shifted (wrong
province) value from ever reaching the screen.

## Colour choices

- **Temperature** — diverging: neutral grey at 0 °C (freezing point), blue when
  colder, red when warmer. Lightness is held constant against the dark background;
  hue and saturation carry the signal (saturation is lowest at 0 °C and rises in
  both directions).
- **Precipitation / wind** — sequential, single hue (blue / purple), muted → bright.
- Thresholds are **fixed**. They are not rescaled to the data, so the same colour
  keeps the same meaning throughout the day.
- Ramps were measured in OKLab rather than eyeballed: lightness steps are
  monotonic, and the lowest stop stays far enough from the background that
  provinces do not disappear when precipitation is 0 mm.

## Known limitations

- No automated tests — left out of scope as this was a short exercise. The output
  of `tools/build_map_data.py` is machine-verified; the interface was checked by hand.
- No keyboard navigation on the map itself; keyboard access to any province goes
  through the search box.
- Desktop-first. Below 900px the detail panel drops beneath the map.
