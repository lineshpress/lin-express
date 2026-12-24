# Languages: Simplified Chinese now, Khmer prepared

**Why.** The app is for friends and family. Some read only a few English words. Someone who reads only Chinese (and later
only Khmer) should be able to plan a trip and follow it alone.

**Decided by the owner**
- Every screen is translated: trip steps, guide, warnings, payment help, set-up, downloads.
- Station and place names keep **both English and Chinese** in every language, as today.
- The language is the first question in set-up and is also behind the gear. Everything works offline.
- **Simplified Chinese ships now. Khmer stays off** until a relative has checked it; the draft is kept as it is
  (`source/lang/km-draft.json`, sample artifact "Lin Express language sample").

**Non-goals:** changing station data, translating official maps or the start-up animation, Traditional Chinese, themes.

## Approaches
1. **English text as the key (picked).** Phrases stay readable in the code: T`Ride ${n} stops`. A dictionary per language
   (`source/lang/zh.json`) maps the English to the translation; anything missing falls back to English. Whole sentences are
   translated, so word order can differ.
2. Code names for every phrase (`t('ride.stops')`): the usual way, but the code becomes unreadable and all 400 phrases move.
3. Swap the text on the finished page, as the sample did: quick, but breaks silently when a sentence changes.

## How it behaves
- `lin-lang` = `en` | `zh`. Not chosen yet: a new phone set to any Chinese starts in Chinese, everything else in English;
  people who already use the app stay in English until they change it. Changing it reloads the page on the same tab.
- `<html lang>` is `zh-Hans` in Chinese. Read aloud speaks Chinese.
- Where English shows a name in both languages, so does Chinese. Where English has room for only one (line diagram,
  recent trips, tabs in the guide, alternatives), Chinese shows the Chinese name.
- Lines are called what the signs call them (7号线, 屯馬綫). Hong Kong and Macau names stay in Traditional, as on the signs.
- Things written for people who can't read Chinese go or change: the staff card drops its English lines, "Signs and words" shows what
  each sign means for the trip, sentences don't explain Chinese words in Chinese.
- Notices show their Chinese text. Share text, the AI question and copied text are in the chosen language.
- City payment notes, line notes, tips and map credits are translated too, by phrase or by pattern
  (`source/tools/lang.py`), so a new city using the usual wording needs no new translation.

## Checks
`source/tools/lang.py --check`: every phrase in the code, the page and the data has a Chinese translation, the same
placeholders and tags, and nothing is left over. `source/tools/lang.js`: the real app in Chinese, every screen, no English left except names.
