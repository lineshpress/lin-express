# Ideas, not decisions

The data saver and the ecosystem were explained to the owner with the sample; their answer is still open.

## A planner that saves data

| Layer | Data | What it does |
|---|---|---|
| Always there | none | route, guide, which train stops here, stay-on-this-train, exits, usual times, last trains; exact times where the licence allows it (Toei) |
| A look at the alerts | about 1.5 KB | is a line stopped? If so, **plan again around the stopped part, offline** |
| Only on a tap | about 2 MB | "Check live times" opens the trip in Google Maps |

- The second layer is what could make it stand in for Google Maps: a tiny message, and the thinking happens on the phone.
- One setting is enough: alerts off, when I tap, or by itself. The button shows its size.
- Be honest about what Google keeps: live times on every line, buses, street-by-street walking, opening hours, reviews. The last stretch could get small offline maps around stations later.
- Toei allows its exact timetables to be stored (a whole day of the Asakusa Line is 85 KB, the Oedo Line 118 KB compressed). Other lines would have usual times.

Already told the owner, first three first: "Does this train stop at my station?"; "Stay on this train"; big station codes such as G09; "New ticket here" when the company changes (later).

## The ecosystem

- One shared core (planner, guide, look, languages), so that one improvement reaches both apps. The core must be separated from the China data first.
- The same settings, guide and words, so whoever knows one app knows the other.
- A small China / Japan switch that opens the other app.
- Trip links that open the right app. China's format is `#_CITY.Station-Name`; keep the same idea.
- The owner's travel website as the front door: its "Plan how to get here" buttons open the app for that country.
- On Android both apps could share text size and theme, since browsers see one site. On iPhone not.

## Open

- Name and address of the app. Working name "Lin Express Japan"; a repository `lin-express-japan` would give `lineshpress.github.io/lin-express-japan/`. The owner decides, and creates it.
- Which cities. The earlier advice was: only the cities of a trip, one city first; stop if the sample doesn't beat Google Maps for them.
- What the owner means by an ecosystem.
