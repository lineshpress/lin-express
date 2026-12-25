# "New here?": what the app can do, for people who are new to it (Beta 1.1.2)

**Why.** The first-time set-up covers the look and the downloads, nothing else, and What's new counts as read for new people. So a newcomer never heard of the guide, stops, trip links, the DiDi tip, the card for staff or the
emergency numbers. The app is no longer simple enough to do without.

**What the owner chose** (samples: "First look samples"): A, a small card after the set-up that opens a page with six picture cards, over B, four lines on the welcome screen. The welcome screen stays as short as it was.

**The card.** "New here? See what Lin Express can do", above the trip, in the place of the update card. Gone for good once opened or closed; ignored, it is there again next time. The hint to install the app waits for it.
The page stays in Help as the first tile.

**The first visit is a trip a friend sent.** Then the trip comes first and there is no set-up yet. "New here?" is inside the card "A friend shared this trip", next to "Set up the app": one card, no higher than before, so the
trip does not move down. On the page the last button says "Back to the trip", and "Open the guide" and "Show the card" use that trip. Not opened there: the normal card comes after the set-up, whenever that is. Opened: neither comes back.

**Not for people who already use the app:** they find the page in Help and read about it in the update note.

**Keeping it right.** The texts are in `source/first.json`, English and Chinese. `for` names the last big update they were looked at for; `news.py` (and so the build and every release) stops when a newer big update is on the list.
4 to 7 cards, so that people read them.

**What a phone keeps:** `lin-hi`: 1 = not looked at, 0 = opened or closed, nothing = used the app before there was one, or nothing can be kept.

**Tests:** `source/tools/news.js` (n6, sizes and Chinese in n5), `source/tools/test_news.py`.
