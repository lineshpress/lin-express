# Step-free exits — design (short)

Date: 2026-12-23. Approved by the owner in conversation ("Let's do it").

## Why
Travellers in China usually carry luggage between the railway station or airport and the hotel. Most metro stations
have a lift at one or more exits, but which one isn't obvious. Lin Express already knows each station's exits; it should
say which ones are step-free where that is known, and help everywhere else.

## Finding that shaped it
OpenStreetMap marks step-free access (`wheelchair=*`, `elevator=*` on `railway=subway_entrance`) on ~13% of entrances
in the app's cities (2,163 of ~16,900): Xi'an 70%, Hong Kong 48%, Dalian 28%, Shanghai/Beijing ~15%, Guangzhou 11%,
Shenzhen 6%, most others 0–5%. The data grows as people map; the monthly check refreshes it.

## What the traveller sees
1. **Which exit? list:** exits known to be step-free get a **♿ lift** tag; exits known to have only steps get a small
   "steps" note. When a station has no step-free exit known, the list ends with: "Most stations have a lift at one exit:
   follow the 无障碍电梯 (accessible lift) signs."
2. **With luggage?** On the arrival (route list and step-by-step) of a trip that starts at a railway station, ferry pier
   or airport station: "With luggage? Exit B has a lift ♿" (up to two exits; the place's own exit first if it is
   step-free), or, when none is known, the generic 无障碍电梯 line.
3. **Signs & words** gains 无障碍电梯 (accessible lift) and 电梯在哪里? (Where is the lift?); **Ask for help** gains a
   "Where is the lift?" card to show staff (请问,电梯在哪里?).
4. **Monthly check:** unchanged command; the entrance download now carries the step-free tags, so they refresh with exits.

## Rules
- Step-free = `wheelchair` yes/designated/limited, or `elevator` yes/only on the entrance. Steps = `wheelchair=no`
  (and no elevator yes/only). Anything else: unknown, shown as nothing.
- Flags attach to every exit list the app has (Wikipedia lists for Guangdong/HK/Macau, OpenStreetMap lists for
  downloads) by station + exact exit letter. No guessing from nearby lifts.
- Offline as before; no new hosts; a few bytes per flagged exit.

## Non-goals / anti-goals
- No "luggage mode" setting; no routing changes; no claims about lifts inside the station (platform lifts).
- Anti-goal: marking an exit step-free that isn't. Only the entrance's own tags count.

## Approaches
- Entrance tags only (chosen): reliable, simple, matches by letter.
- Also nearby `highway=elevator` nodes: more coverage but often platform lifts or ones in malls — rejected (anti-goal).
- Official operator accessibility pages: per-city scraping, hosts blocked — rejected.
