# ALA 26-2 Study Hub — rules for anyone (or any Claude) changing this site

Most people open this site on a phone. Bob's standard: every change ships looking
polished on a phone, not just working. Layout problems he has to spot himself are a miss.

## Before every push

1. Run the layout check and get a PASS:

   ```
   python3 build/ui_check.py          # every screen, 360/375/393/430 px phones + desktop, dark and light
   python3 build/ui_check.py --quick  # one phone size, while iterating
   ```

   It fails on: sideways scrolling, text or buttons cut off at the screen edge,
   labels clipped in their box, header pieces overlapping, nav labels packed
   together or jammed against their button edge, one-line buttons whose label
   wrapped, and JS errors. Small tap targets are listed as warnings.

2. Look at the screenshots in `build/ui/` (at least the 360 and 393 phone shots of
   every screen you touched). The script catches mechanical problems, not ugliness.

3. If you add a new screen, tab or route, add it to `SCREENS` in `build/ui_check.py`
   in the same change. If the check missed a problem a person noticed, teach the
   check to catch it (that's how the header test got added) and then fix it.

4. The check also plays every quiz, Review my misses and the Missing step drill to the end, and opens the app with
   no signal. New quizzes on the Quiz tab get played automatically; new screens need a `SCREENS` entry.

## Home-screen app on iPhone

iOS 26 blurs and fades the top of home-screen apps unless a fixed, full-width, solid-color element sits at the very
top. That's `.bar` in `index.html` and `#edge` in `drive.html`. Don't make them see-through, narrower, non-fixed, or
give them a `backdrop-filter`, and don't set the status bar style to `black-translucent`. No desktop browser shows
the fade, so a change here needs a look on a real iPhone.

## Common-sense polish checklist (phone first)

- Nothing wraps that should be one line: tab labels, buttons, chips, titles in the header.
- Equal breathing room: at least ~6 px between a label and its button edge, ~14 px between nav labels.
- Tap targets 40 px or bigger for anything a thumb hits.
- No sideways scroll on the page; strips that scroll sideways (filter chips) fade at the edge.
- Works at 360 px wide (small Androids, iPhone SE/mini) as well as 430 px.
- Dark and light mode both readable.
- Desktop unchanged unless the change was meant for desktop.

## Layout notes

- `index.html` is the whole app (no build step). The header is `.bar`: `.brand`, `#tabs`,
  `.search`, `.tools`. On phones (≤760 px) it's a grid: name + theme button on top,
  full-width section tabs under it, search under that (search hidden on Skills and Directory).
- `drive.html` is Drive mode.
- Serve locally with `python3 -m http.server 8000`; the check starts its own server.
