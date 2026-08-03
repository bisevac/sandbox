# Sandbox

Four single-page projects. None of them has a build step, a server, npm or an API key.

Live at <https://bisevac.github.io/sandbox/>

| Folder | Project |
|---|---|
| [`bis/`](bis/) | [Türkiye Weather Map](https://bisevac.github.io/sandbox/bis/) — current weather for all 81 provinces on an SVG map |
| [`bad/`](bad/) | [Oceans of the World](https://bisevac.github.io/sandbox/bad/) — rotatable globe, 5 oceans, 40 species |
| [`den/`](den/) | [Anatomy of a House](https://bisevac.github.io/sandbox/den/) — scale drawing of a house, 11 annotated parts |
| [`yks/`](yks/) | [University Choice, Rank 402.652](https://bisevac.github.io/sandbox/yks/) — 174 reachable programs with costs, plus a 19-slide department deck, from official exam-board data |

Each folder has its own README with the details. The apps themselves have Turkish
interfaces.

## Running them

Double-click `index.html` in the folder you want. All of them also work over
`file://` — the one exception is the weather map, which needs a connection because
it calls the Open-Meteo API. The university-choice folder has a second page,
`sunum.html`, reachable from its own index.
