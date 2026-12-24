# Beta 1.0: names for updates, What's new, feedback

**Goal:** every release has a name people can read; after an update they can see what changed; friends can send feedback from the app.
Samples the owner approved: artifact "Update and feedback samples". Their choices: starts at Beta 1.0; after a big update the page opens by itself if
they tapped Update, else a card on Route; after a small update one line; feedback through the phone's share menu.

## Rules
- Names: `Beta 1.0`, next big one `1.1`, fixes `1.1.1`. `Version 1.0` when the owner says so. Every release that changes the app gets a new name: `ship.sh` refuses without.
- `source/news.json`, newest first, English and Chinese side by side; `news.py` checks it at build time. The site also gets `news.json`, so the "ready" bar
  of the version before can say the name and what is new.
- Nobody new to the app sees "you now have": the set-up marks the version as seen. Never a page over the app unless they tapped Update.
- `lin-news` = last version seen (`0` = used the app before names, `off` = tests). `lin-upgo` (session) = tapped Update.
- Feedback: nothing is sent by the app. It writes a message, shows all of it, opens the share menu (or copies). The draft is kept on the phone. Never the address they stay at.
- All of it works offline, in Easy view, at 320 px Large and in Chinese; Original otherwise unchanged.

## Review focus
1. Moving from the version live today (no `lin-news`, only `lin-nointro`) to this one: page after tapping Update, card otherwise, downloads and language change do not count.
2. Several versions skipped; a rollback; blocked storage; a reload in the middle; two windows.
3. Share menu cancelled, missing, copy blocked; the draft after the phone closes the app; a very long text.
4. Focus, Escape, Back through page → all updates → page; the page over Themes, settings, Easy view.
5. The bar of an old version showing the list of a newer one: no layout or script it does not have.

## Tasks
- [x] 1. Tests, failing. - [x] 2. Names, page, card, line, list, feedback, Chinese. - [x] 3. Ship check for the name, skills, screenshots. - [x] 4. Review, fixes, ship, artifact.
