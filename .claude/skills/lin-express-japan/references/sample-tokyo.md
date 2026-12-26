# The Tokyo sample

One self-contained page for a phone (412 px), private artifact, to put beside Google Maps. Title such as "Lin Express Japan sample". Facts checked on 26 December 2026.

## The trip: Haneda Airport Terminal 3 (KK16) to Kuramae 蔵前 (A17)

| Fact | Value | From |
|---|---|---|
| Changes | none: the Keikyu train becomes the Toei Asakusa Line at Sengakuji 泉岳寺 (A07) | Keikyu search |
| Time | 38 to 43 min | Keikyu search (10:00 and 09:20, 14 January 2027, other direction); Google 43 min |
| Fare | ¥547 by IC card, ¥550 by ticket (Keikyu 327/330 + Toei 220) | Keikyu search |
| **Goes past Kuramae** | **Airport Limited Express エアポート快特**: 14 of 14, every day | Toei timetable |
| Where it stops on the Asakusa Line | Sengakuji, Mita, Daimon, Shimbashi, Nihombashi, Higashi-nihombashi, Asakusa, Oshiage | Toei timetable |
| Every other through train | stops at Kuramae; Sengakuji to Kuramae is 10 stops, 18 to 21 min | Toei timetable |
| How often | direct trains from Haneda that stop at Kuramae: 4 to 7 an hour from 07:00 to 21:00 (87 on a weekday, 84 at the weekend) | Toei timetable |
| Signs on the front | many: Narita Airport 成田空港, Imba-Nihon-Idai 印旛日本医大, Keisei-Takasago 京成高砂, Inzai-Makinohara 印西牧の原, Aoto 青砥, Oshiage 押上 | Toei timetable |
| English train names | Express, Limited Express, Airport Limited Express | Keikyu search |

So a card can't say "train toward X" as in China. It says which **type** to take and which not: "Any train for the Asakusa Line, **not** the Airport Limited Express エアポート快特: it goes past Kuramae."
**That card alone is not enough** (checked the same day: Keikyu's timetable for Terminal 3, matched by train number with Toei's timetable):

- **Yokohama side.** Trains to Zushi-Hayama 逗子・葉山, Kanazawa-bunko 金沢文庫 and a few others leave Terminal 3 in the same direction: 77 of 190 on a weekday, 58 of 170 at the weekend. After Keikyu Kamata they go to Keikyu Kawasaki.
- **The type changes on the way.** On weekdays only 7 of the 14 trains that go past Kuramae are called Airport Limited Express at Haneda. The other 7 leave as Express or Limited Express (such as 9:41, 10:23, 20:18)
  and are Airport Limited Express in Toei's timetable. So the name must be looked at again at Sengakuji. At the weekend all 14 have the name from the start. What the screen on board shows at that moment is not checked.
- **First stop after Terminal 3:** Tenkubashi 天空橋 (Express, Limited Express 特急), Keikyu Kamata (Limited Express 快特), Shinagawa (Airport Limited Express). It doesn't show the Yokohama side.
- **Some end at Shinagawa or Sengakuji**, mostly early and late: change there to the next Asakusa Line train.
- **Time by the two timetables**, 07:00 to 21:00: 35 to 69 min to Kuramae, middle 42 to 43; to Daimon middle 27 to 28.

Station codes: KK16 Terminal 3, KK11 Keikyu Kamata, KK01 Shinagawa, A07 Sengakuji, A09 Daimon, A16 Asakusabashi, A17 Kuramae, E20 Daimon, E11 Kuramae. Colours: Asakusa `#FF535F`, Oedo `#CF3366`
(Toei data), Keikyu blue (Wikipedia; look it up). All Asakusa and Oedo stations: `python3 .claude/skills/lin-express-japan/scripts/toei.py stations Asakusa`.

## The alert: a real one that hits this trip

26 December 2026, 13:18 Japan time, Toei: 浅草線は、京成線内にて発生した脱線事故のため、浅草橋駅～押上駅間で運転を見合わせています。浅草橋～西馬込駅間１０分間隔で運転となります。
In English: because of a derailment on the Keisei line, the Asakusa Line is stopped between Asakusabashi and Oshiage; between Asakusabashi and Nishi-magome trains run every 10 minutes. Kuramae is in the stopped part.
The other five Toei lines ran normally. Keikyu said the same day that far fewer trains ran through to the Toei line.

**The way round, worked out offline:** Asakusa Line to Daimon 大門 (A09), change to the Oedo Line 大江戸線 (E20), toward Ryogoku and Ueno-okachimachi, to Kuramae (E11): 9 stops, 19 to 23 min, about 10 trains an hour. A few Oedo trains end
early at Kiyosumi-shirakawa (28 on a weekday, from 8 to 11 in the morning and after 19:00): wait for the next. If the airport train ends at Shinagawa or Sengakuji, take the next Asakusa Line train there (Keikyu's notice of that day says so: trains end at Shinagawa or Sengakuji and connect there).

The page can't fetch from other sites, so the alert is a **stored copy**; say so in one small line, with the credit: Toei data, CC BY 4.0.

Later that day (16:56) the whole Asakusa Line ran again, every 10 minutes. The fare by the way round is the same (Toei: 220).

## What the page shows

1. **Trip screen**: station boards joined by the line, big station codes, "Works offline".
2. **"Take this train, not that one"** on the card itself, not behind a tap.
3. **"Stay on this train"** at Sengakuji: new line name, new code letters, same seat.
4. **Guide**: one card per step, with "Right train?" visible on the card (an earlier ruling of the owner).
5. **"Check for alerts"** with its size, about 1.5 KB. Tapping shows the message, then the way round.
6. **"Check live times"**: opens Google Maps with start and end filled in, about 2 MB:
   `https://www.google.com/maps/dir/?api=1&origin=Haneda+Airport+Terminal+3+Station&destination=Kuramae+Station&travelmode=transit`
7. Perhaps one more screen: the data setting, and the switch between China and Japan (see `ideas.md`).

Look: run `node .claude/skills/lin-express-japan/scripts/look.js <folder>` from the root of the repository; borrow the HTML and the finished stylesheet of `index.html`. Keep: separate boards with the line outside them, black
header with four coloured bars, floating bar at the bottom, light and dark, targets of 44 px, no text below 13 px, no sideways scrolling at 360 px.

## With the page, answer

The owner asked "How can we go about that?" (the data saver) and mentioned the ecosystem. Neither has been answered. Use `ideas.md`, keep it short, and end with one question: what they had in mind for the ecosystem.
