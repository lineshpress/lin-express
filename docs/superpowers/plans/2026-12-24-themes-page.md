# Themes page and the picture in the top bar

**Goal:** the owner's four samples ("Top bar picture samples") all become choices, plus "No picture"; the one that is best on a small phone is
the default; the settings get short again: a Themes button opens a page only for themes.

## Rules
- `lin-pic`: `bar` (default: in the 62 px bar, takes no space), `tall` (108 px, folds), `fold` (banner, folds into the bar), `banner` (scrolls away), `off`.
  A saved `on` from before counts as the default; a saved `off` stays off.
- Original has no picture: the bar, the page and every colour stay as they were.
- The name and the buttons in the bar stay readable at every point of the folding: text 4.5, gear 3.
- Folding never moves the page under the finger: the header keeps its height, `position:sticky` does the folding (header `top:-E`, `.top` `top:0`);
  the script only scales the drawing.
- Themes page: light or dark, a tile with the drawing for each theme, the picture choices. Its own top bar shows the choice and folds too.
  Back goes to the settings, Done closes. The set-up has the same tiles. The settings fit on one screen (390 x 740).
- English and Chinese; Khmer untouched; line colours and station boards untouched.

## Review focus
1. Places that measure from the header (popups, search, map, focus, scrolling to a part) with a 108 or 166 px header, folded and not.
2. Name, gear, back and Done over the drawings: every theme, light and dark, every point of the scroll, 320 px and wide screens.
3. Focus, Escape, Tab and screen readers on the Themes page; going back and forth between settings, page and Help.
4. First paint, saved values from the version before, blocked storage, turning the phone, short screens.
5. Original exactly as before; the drawings are only put in when shown; scrolling stays smooth.

## Tasks
- [x] 1. Tests, failing. - [x] 2. Page, bar, styles, Chinese. - [x] 3. Notes, screenshots. - [x] 4. Review, fixes, ship.
