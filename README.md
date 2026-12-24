# Training log

A workout tracker for a golf and tennis strength program, built as an installable
web app (PWA). Open it in Safari on iPhone and use **Share → Add to Home Screen**;
it then runs full screen with its own icon and works offline.

**Live app:** https://llcmultum-del.github.io/training-app/

## What's in it
- **Today**: the day's ~38-minute session, sets prefilled with suggested weight and reps,
  check-off and partial sets, total / each-side / plates-per-side weights, change any
  exercise (weights carry over), start/end workout timer and a completion summary.
- **Plan**: 4-week blocks (Base → Build → Strength → Deload), rotation and weight rules,
  this week's weight for every exercise, backup and restore.
- **Reports**: lift charts by body part, body weight, workout time and history.

## Files
| File | Purpose |
| --- | --- |
| `index.html` | The whole app (HTML, CSS, JS) |
| `sw.js` | Service worker: offline support, newest version on every launch |
| `manifest.webmanifest`, `*.png` | App name and icons for the Home Screen |
| `version.json` | Current version; installed apps compare it to refresh themselves |
| `scripts/release.sh` | Stamps a new version; run it before committing an update |

## Updates
GitHub Pages serves the `main` branch, so every push goes live in about a minute.
Run `scripts/release.sh` before committing a change: it stamps a new version into
`index.html`, `sw.js` and `version.json`. Installed copies check `version.json` when opened or brought back
to the foreground and reload automatically — unless a workout is running, in which case
they show an "Update ready" button instead.

## Data
Data is stored on the device (`localStorage`, keys starting `tlog:`). All reads and
writes go through the `store` object in `index.html`, so adding sign-in later means
swapping that object for a cloud-backed one with the same methods
(`list`, `put`, `del`, `getS`, `putS`).

## Third-party

`vendor/zxing-wasm-reader.js` and `vendor/zxing_reader.wasm` are zxing-wasm (ZXing C++ compiled to WebAssembly, MIT), used for barcode scanning. Food data comes from Open Food Facts (open database, ODbL).

## Accounts (optional)

With `SUPA.url` and `SUPA.key` empty in `index.html`, the app keeps everything on the phone and has no sign-in.
To turn on accounts:

1. Create a free project at supabase.com.
2. SQL Editor → run `supabase/setup.sql`.
3. Authentication → URL Configuration → Site URL: the app's address.
4. Put the project URL and the anon public key into `SUPA` in `index.html`, then release.

The anon key is meant to be public; row-level security keeps each person's data private.

Competitions use two more tables: run `supabase/competitions.sql` in the same project. Members can read a competition's leaderboard only after joining, and each person can only write their own score.


## Friends

Run `supabase/friends.sql` once in the SQL editor. It adds `profiles` (name + friend code) and `friends`, plus functions to add or remove a friend and to add a friend to a competition you are in. Friend links look like `?friend=CODE`.

## Home Screen widget (Scriptable)

`widgets/training-log.js` is a widget for the free Scriptable app. It signs in with your account and shows calories left, macros and your week streak. Small, medium and Lock Screen sizes work. Set the widget's Parameter to `protein` to show protein left in the ring instead.


## Restaurant nutrition

Food search has a **Restaurants** section with each chain's own published nutrition facts, so a menu item logs as one real serving (for example "8 ct Chick-fil-A Nuggets, 113 g, 250 cal"):

| Chain | Source | Items |
|---|---|---|
| Starbucks | starbucks.com menu data (Tall / Grande / Venti, default milk) | 638 |
| Taco Bell | Taco Bell's official nutrition calculator (Nutritionix) | 407 |
| Chick-fil-A | chick-fil-a.com Nutrition & Allergens | 233 |
| Subway | Subway U.S. Nutrition Information PDF, October 2026 | 166 |
| Chipotle | Chipotle U.S. nutrition chart (ingredients, build your own bowl) | 29 |

The data lives in `restaurants.json` and loads the first time someone searches. `scripts/build-restaurants.py` rebuilds it from fresh downloads. Menus change, so refresh it every few months.
