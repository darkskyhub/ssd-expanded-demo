# Solar System Drive, expanded demo

Proposed, demonstration only. A pitch demo of the full expanded Solar System Drive for Destination NSW. Nothing here is approved or committed, and nothing here changes the live app.

Live demo: https://darkskyhub.github.io/ssd-expanded-demo/
Current app: https://darkskyhub.github.io/solar-system-drive/

## What it shows

- A map of all seven legs from Siding Spring Observatory, with existing boards (squares) and proposed boards (circles), the 22 July 2028 path of totality, and a leg filter.
- A card for every board stop: 50 in all (the Sun, 17 existing and 32 proposed).
- Four full knowledge cards: the termination shock, the heliopause, interstellar space near Voyager 1, and New Horizons at Nyngan.
- The 2028 eclipse note, including the Anglo-Australian Telescope dome in totality.

## How it is built

The site is data driven, in the same way as the current app:

- `data/boards.json` holds every board (slug, object, name, leg, km, AU, latitude, longitude, status, eclipse, links) and the objects and knowledge cards. Add a board by adding an entry.
- `tools/build_demo.py` is the page template. It reads the data file and writes `index.html` and the knowledge card pages.
- A board photo can be dropped in at `photos/<board-slug>.jpg`. It appears on that board's card with no rebuild.
- Styles come from the current app's stylesheet (`assets/styles.css`), so the look matches.

`tools/` is kept for reference. The map geometry comes from the pitch working files, which are held outside this repository.

## Facts and sources

Scale is 1 to 38,000,000, so 1 AU is 3.94 km. Spacecraft distances are NASA/JPL Horizons values for 28 November 2026. Images are from NASA/JPL-Caltech and NASA/JHUAPL, with credits on each page.
