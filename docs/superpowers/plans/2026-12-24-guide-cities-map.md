# Glance-card guide, city list, smoother map

**Goal:** a guide you read instead of operate; a city found in two taps with everything downloaded; a map that drags smoothly.
Approved by the owner from the sample "Guide and city list samples", with one change: "Right train?" is on the card, not folded away.
Built inline, tests first, one independent review at the end.

## Guide
- One card per ride (metro, train, ferry, bus), one for each step between rides that needs doing (go to the railway station,
  leave it, border, taxi, walk), and the arrival with its exits. A change of line has no card of its own: the ride before it
  says "Then change to…", and the notices and the spoken words of the change go to the ride after it.
- Cards swipe sideways (scroll snap); a tab per card at the top; Back / Next at the bottom. Nothing to press at a stop.
- A metro card: board, "Get off at" very large, then the line: **first stop = "Right train?"**, N more stops, the stop just before
  yours, yours. Then the clock, what comes next, Read aloud / Show to staff, and folded: all stops and tips.
- A train card has no stops to count: "Right train?" says it must stop at yours and where that is printed.
- The clock is optional: one tap when the train leaves. Time left, clock time to get off, roughly where; yellow "Get ready" at the
  last stop or two minutes (five on a train), red at the end. Estimates, said as "about". Kept in `lin-clock`, so closing the guide
  or the app does not lose it; the guide opens again on that card. It is dropped 20 minutes after its end.
- Easy view keeps its one-step cards.

## City list
- `cityPick(host, items, cur, go)`: a button with the city's name, pinned cities beside it, and one shared popup (`#cpop`, in the body):
  search (English, 中文, province; traditional or simplified), Pinned, Recent, all A–Z. On Maps, Lines and the full-screen route map.
- A city that is not downloaded is found by the search too and offers the download.
- `lin-pins`, `lin-cities` are shared by the three. Maps and Lines open on the city last looked at (`lin-city`); choosing a new start
  station moves them to that city.

## Map
- `setVB` touches only what is on the screen; sizes change only with the zoom; label widths and ranks worked out once. Same picture as before.

## Review focus
1. The clock across midnight, after the app was closed, for another trip with the same line, with storage blocked.
2. Ride of 1, 2, 3 stops; loop lines; ferry; a trip of only a walk; 12+ cards; Large text at 320 px.
3. Popup with the keyboard up, in full screen, at Large text in Safari (zoomed boxes); a pinned city that was removed.
4. Everything new in Chinese; nothing cut off.
5. Labels and lines on the map after rotating, theme change, new trip, "Go here", every city downloaded.

## Tasks
- [x] 1 Map drawing + `guide.js g3`   - [x] 2 Guide + `g1`   - [x] 3 City list + `g2`   - [x] 4 Chinese, notice, docs, review, ship
