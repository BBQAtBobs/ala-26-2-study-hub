# SCCFD ALA 26-2 Study Hub

An interactive map and study tool for Santa Clara County Fire Department stations,
apparatus, hospitals and landmarks, built for academy class ALA 26-2.
(Formerly the SCCFD Field Atlas.)

**Live site:** https://bbqatbobs.github.io/ala-26-2-study-hub/

## Disclaimer

Unofficial study aid built from public documents. **Not an SCCFD product**, not
endorsed by the department, and not a dispatch or operational reference. Station
data, staffing and unit assignments are still being fact-checked against academy
materials — verify anything that matters against official sources.

## What's in it

- **Map** — 19 stations with battalion colors and toggles for every apparatus type
  (engines, trucks, rescues, USAR, haz mat, breathing support, Type 3 and Type 6
  wildland engines, water tenders, chiefs, OES, utility). Matching units are tagged
  on the map (e.g. R73). Overlapping stations group into tap-to-zoom bubbles.
  11 hospitals (shown when zoomed in, with designation filters) and 42 landmarks. Street map (Esri World Street Map) tinted to match the theme:
  Night in dark mode, Muted in light mode, with Vivid, Satellite and Gray options in
  the layers menu. If tiles can't load, it falls back to county,
  city, highway and water outlines drawn from Census TIGER data.
- **Phone layout** — a drag-anywhere bottom sheet with Stations, Apparatus and
  Hospitals tabs. Tapping a station opens it at half height with the map above.
- **Station cards** — address, on-duty staffing, every unit, nearest stations,
  building details, photo, and Street View. Every address (stations, Old HQ, hospitals)
  is tappable and opens turn-by-turn directions in Google Maps.
- **Files** — class handouts, slides and videos, listed from `data/files.json`. The files live in Bob's
  SCCFD Google Drive ("ALA 26-2 Class Files"), never in this public repo. To add one: put it in the
  Drive folder, then add a line to `data/files.json`. `#files`.
- **Directory** — one page with all 19 stations, the SCCFD sites (Admin HQ with its main
  line, McCormack Training Center, Old HQ) and the 11 hospitals: address, directions, and a
  tap on the name to jump to it on the map. Filter by name, number or town. `#directory`.
- **Home** — tap the logo or name to reset to the full map.
- **Back** — every screen that has somewhere to go back to shows the same red-chevron pill
  ("‹ All stations", "‹ Study", "‹ Directory"), and it stays pinned at the top of the panel while
  you scroll. The phone's back gesture / browser back button does the same thing instead of
  leaving the site.
- **Study** — split into **Learn** and **Quiz**.
  - *Learn*: a page for each town SCCFD protects (Campbell, Cupertino, Monte Sereno, Los Altos,
    Saratoga, Los Gatos, Los Altos Hills, Lexington Basin & Summit) with key facts, what makes it
    hard to protect, and history, plus a station risk-ratings table (low to maximum, seven call
    types). From the 2025 CRA/SOC; South County isn't in it yet. Data: `data/district.json`.
  - *Quiz*, grouped by topic: Stations (Drop the pin, Name that station, Numbers & names),
    Apparatus (Where's the fleet? — with map labels set to number + name, number only, or none for hard mode), Towns & areas (Whose area is this?), Places on the map
    (Find it on the map), and Hospitals (Hospital designations).
- **Review my misses** (Study → Quiz) — anything you get wrong in a quiz or the Missing step drill goes on a list
  kept on your device. Right twice in a row and it drops off. Regular quizzes also pull up to half their questions
  from the list. For the pin games, within 1.5 miles counts as right.
- **Skills** — all 76 Fire Fighter 1 skill sheets (1A Structure 48, 1B HazMat 10,
  1C Wildland 18), word for word from the official CAL FIRE OSFM State Fire
  Training sheets. Each one is a tap-to-check checklist with spoken lines
  highlighted and a method picker where the sheet has alternate methods, plus
  an Official PDF view, plus a **Missing step** drill: one step is hidden, you see the steps
  around it and pick it from four steps on the same sheet. Also reachable from Study → Quiz. Progress is saved on your device.

- **Drive mode** (`drive.html`, opened from the Drive tab) — a turn-by-turn style map for the car. The
  closest station ahead glows and gets called out by voice with its frontline units, and town lines stand up off the
  map as glowing walls that announce the new town when you cross. Keeps the screen on while open. Works across the
  Bay Area (town lines from `data/drive-towns.json`) and also knows Oakland Fire's 26 stations (`data/ofd-stations.json`,
  copied from OFDHandbook.com). Has a demo drive from Campbell to Saratoga.
  Callouts are recorded clips (ElevenLabs, voice "Eryn") in `audio/drive/`, written in `build/voice_scripts.py`;
  any line without a recording stays silent. Only Santa Clara County lines are recorded so far.
- **Fast on phones** — map tiles ride on their own GPU layer and slide with one CSS transform, so
  panning doesn't repaint them; markers only rebuild when the view really changes. The first visit
  quietly saves a copy of the app and its data (`sw.js`), so repeat visits open fast and still work on
  weak or no signal. Nobody has to install anything, though "Add to Home Screen" now gives a proper app icon.

## Structure

| Path | What it is |
|---|---|
| `index.html` | The entire app. One file, no build step, no framework. |
| `sw.js` | Service worker: saves the app, data and photos for fast repeat visits and offline use. Pages and data always load fresh when online. |
| `manifest.webmanifest`, `icons/` | Home-screen name and icons. |
| `data/stations.json` | Source of truth: stations, battalions, apparatus, staffing, photos. |
| `data/places.json` | Hospitals with EMS designations, plus landmarks. |
| `data/district.json` | Town write-ups, quiz clues and station risk ratings from SCCFD's 2025 Community Risk Assessment / Standards of Cover. |
| `data/geo.json` | County, city, highway and water geometry (Census TIGER). |
| `images/stations/` | Station photos from the SCCFD facilities page. |
| `data/skills.json` | Skill sheet text, required/random flags, and the `scripts` slot for class verbalization scripts (keyed by sheet, e.g. `"8-3"`). |
| `limit`, `limitNote` in `data/skills.json` | Time limit in seconds from the official sheet. Any sheet with a `limit` gets the stopwatch; times save on that device only (`fa-sk-times`). |
| `skills/pdf/`, `skills/img/` | Official skill sheet PDFs and page images for the Official PDF view. |
| `fonts/` | Barlow and Barlow Semi Condensed (SIL Open Font License), served from the site so they work offline. |
| `build/` | One-off scripts used to geocode, fetch geometry and test. Not needed to run the site. |
| `build/ui_check.py` | Phone layout check: run before every push (see `CLAUDE.md`). Screenshots land in `build/ui/`. |

Edit `data/stations.json` and every screen updates.

## Running it locally

It fetches its data files, so open it through a server rather than as a `file://` URL:

```
python3 -m http.server 8000
```

Then visit http://localhost:8000

## Sources

- SCCFD Facilities and Fire Stations page (stations, photos)
- SCCFD 2025 Annual Report (org chart, station list)
- SCCFD Fire Suppression & Rescue page (apparatus)
- Santa Clara County EMS Policy 602, Table B, eff. Sept 1 2025 (hospital designations)
- US Census TIGER (geometry)
- CAL FIRE OSFM State Fire Training, Fire Fighter 1 skill sheets (1A May 2025–Mar 2026, 1B and 1C June 2025)
