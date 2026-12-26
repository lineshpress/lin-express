# Research, 26 December 2026

## Railway data and what may be done with it

| Source | Covers | May it be passed on? |
|---|---|---|
| Toei 都営 at ODPT, **CC BY 4.0** | 4 subway lines, Arakawa tram, Nippori-Toneri Liner: stations, routes, fares, full timetables, train positions, alerts | **Yes, with credit** |
| [ekidata.jp](https://ekidata.jp/agreement.php) | station list for all of Japan: names, positions, connections | **Yes**; unchanged copies must be free of charge. No timetables. Credit not required, welcome |
| ODPT [Basic License](https://developer.odpt.org/terms/data_basic_license.html) | Tokyo Metro, Yokohama subway, Kyoto city subway and buses, TX, Tama Monorail, Rinkai, Yurikamome | Not in a form others can reuse, changed or not. So not into a public repository |
| ODPT [contest licence](https://developer.odpt.org/challenge_license) | JR East (Tokyo area), Keikyu, Keio, Odakyu, Tokyu, Tobu, Seibu, Sotetsu | The same, and permission **ends 12 March 2027** |
| [Catalogue](https://ckan.odpt.org/dataset) | no Osaka metro found | |

Usual times, stop patterns and line facts can also be collected by hand from the operators' own pages, as for China, with a source for each.
Japan has about [9,100 stations and over 100 railway companies](https://en.wikipedia.org/wiki/Rail_transport_in_Japan); the China app has about 7,700 stations.

## Live data

- **Toei** needs no key and answers web pages from any site: `https://api-public.odpt.org/api/v4/odpt:TrainInformation?odpt:operator=odpt.Operator:Toei`. Also `odpt:Train` (positions, delay), `odpt:TrainTimetable`
  (add `odpt:railway=odpt.Railway:Toei.Asakusa` and `odpt:calendar=odpt.Calendar:Weekday` or `SaturdayHoliday`), `odpt:Station`, `odpt:RailwayFare`. Alert texts are in Japanese only: the app needs its own short English for the usual words (運転見合わせ stopped, 遅延 delays).
- **Tokyo Metro** alerts need a free account and a small server of ours to hide the key. Per-train delays not confirmed.
- **JR East**: skip, contest only. **NAVITIME's paid data**: [$200 a month](https://rapidapi.com/navitimejapan-navitimejapan/api/navitime-transport/pricing) above a small free part, skip.
- **Google Maps link** with start and end: [documented](https://developers.google.com/maps/documentation/urls/get-started), free, no key.

## Data use, measured

| What | Size |
|---|---|
| Toei alerts, all six lines | 866 bytes compressed + about 630 of headers, so about 1.5 KB |
| Train positions on the Asakusa Line | 687 bytes compressed + headers |
| A whole day's exact timetable | Asakusa 85 KB weekday, 74 KB weekend; Oedo 118 KB |
| The sample trip in Google Maps, phone browser, first visit | 2.06 MB, 249 files. One measurement; the Google Maps app may use less |
| First visit to the China app's site | 0.49 MB in the same test, then offline |

## The others

| | Google Maps | NAVITIME | Ours |
|---|---|---|---|
| New trip without internet | [No](https://support.google.com/maps/answer/6291838) | No, [says its own page](https://japantravel.navitime.com/en/jtp/) (Claude first told the owner the opposite and corrected it) | Yes |
| Exact times, delays | Yes | Yes | Toei only |
| Platform, best car | Often | Yes | Not at first |
| Buses, walking | Yes | Yes | No |

[Mapway's Tokyo app](https://apps.apple.com/us/app/id470842144) plans offline, but its listing only names Tokyo Metro. Common mistake of visitors: [local and rapid trains use the same platform](https://preparetravelplans.com/tokyo-train-mistakes).

## Checking a Keikyu trip

`https://norikae.keikyu.co.jp/hnd-tokyo/norikae/N1?SR=D&USR=PC&OUTPUT=1` works in Playwright: fill `SF` with the station, choose date and time, submit. It gave the direction to the airport for both direction buttons; the fare is the same. Its timetable may not be copied.
Travel times: https://www.haneda-tokyo-access.com/en/ride/fares.html

## Tools and access

The cloud environment "China travels" has full network access. Wikipedia and Wikidata work. Overpass and Geofabrik reset the connection on 26 December.

## Plan online, save the guide offline (the owner's idea, 26 December 2026)

- **Google can't be the source:** its Routes API supports transit partners "except ... those in Japan" ([FAQ](https://developers.google.com/maps/faq)), and its terms forbid storing results.
- **[Transitous](https://transitous.org/api/)** (volunteers, free, no key, answers web pages from any site): `https://api.transitous.org/api/v1/plan?fromPlace=LAT,LON&toPlace=LAT,LON&time=2027-01-13T01:00:00Z`.
  Tried once each: Haneda T3 to Kuramae, Shibuya to Asakusa, Umeda to Namba, Kyoto station to Shiyakusho-mae, Tokyo to Kyoto (Nozomi), Kansai Airport to Namba. All gave usable trips with times, platforms not looked at,
  12 to 152 KB, under 1 s. The two direct Keikyu trains (10:09 and 10:33) match Keikyu's timetable. It also found a faster way than our sample: monorail to Hamamatsucho, walk to Daimon, Asakusa Line, 36 min.
- Weak spots seen: outside Tokyo the line name is often a number and names are only in Japanese; no live delays in the Haneda answers.
- Conditions: open source, not commercial, link to its sources page, contact details on the site, under 720 requests a day without asking. They can stop it at any time.
- **Not checked:** where its Japanese rail times come from and whether an app may keep them on a phone; fares. Check before building.
- It covers many countries, so one "plan and save" app need not be about Japan only.
