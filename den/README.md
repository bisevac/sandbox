# Anatomy of a House

A scale drawing of a house. Hover any part of the drawing and its name, what it
does, what it is made of and how it is built open in the spec panel on the right.

The interface itself is in Turkish.

## Running it

Double-click `index.html`. No build step, no server, no npm, no API key — one file.

## Features

- **Two views**, switched by tabs: *exterior* (facade, 6 parts) and *interior*
  (living room, 7 parts).
- **11 entries** — roof, chimney, door, window, brick wall, television, armchair,
  table, chair, floor, interior wall. Each with its function, a materials list and
  numbered construction steps.
- **Hover / click-to-pin** — the panel follows the cursor while it is over a part;
  clicking pins it, `Esc` releases it.
- **Keyboard access** — `Tab` moves between parts, `Enter`/`Space` pins.
- **Light/dark theme** — follows the system theme, and can be forced via `data-theme`.

## Origin

This page was first published as a Claude artifact:
<https://claude.ai/code/artifact/f5035740-5af8-4802-908e-9d75a575db38>

The `index.html` here is a standalone version of that artifact — the artifact's
iframe runtime wrapper was stripped and a proper `<head>` added. The content
(styles, SVG drawings, spec database, interactions) is identical. Edits made to
the artifact do not propagate to this file; the two have to be kept in sync by hand.
