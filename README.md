# Sandbox

Three single-page apps. None of them has a build step, a server, npm or an API key.

Live at <https://bisevac.github.io/sandbox/>

| Folder | Project |
|---|---|
| [`bis/`](bis/) | [Türkiye Weather Map](https://bisevac.github.io/sandbox/bis/) — current weather for all 81 provinces on an SVG map |
| [`bad/`](bad/) | [Oceans of the World](https://bisevac.github.io/sandbox/bad/) — rotatable globe, 5 oceans, 40 species |
| [`den/`](den/) | [Anatomy of a House](https://bisevac.github.io/sandbox/den/) — scale drawing of a house, 11 annotated parts |

Each folder has its own README with the details. The apps themselves have Turkish
interfaces.

## Running them

Double-click `index.html` in the folder you want. All three also work over
`file://` — the one exception is the weather map, which needs a connection because
it calls the Open-Meteo API.
