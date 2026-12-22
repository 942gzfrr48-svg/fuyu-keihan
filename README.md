# 冬日京阪 · Kyoto & Osaka trip app

Our 9-day winter trip plan (25 Dec 2026 – 2 Jan 2027) as a phone app that installs to the home screen and works offline.

## Install on your phone

- **iPhone:** open the site in Safari → tap Share → **Add to Home Screen** → Add.
- **Android:** open the site in Chrome → tap ⋮ → **Install app** (or tap Install on the banner).

Open it once while online so it saves itself for offline use. After an update, close the app and open it again.

## What's in this copy

Everything in the plan except hotel booking numbers, the guest name, payment amounts and the voucher images. Those stay in the private Claude version.

## Files

- `index.html`: the whole app (plan, food, shopping, weather)
- `manifest.webmanifest`, `icon-*.png`, `favicon.png`: app name and icons
- `sw.js`: offline cache (the plan is fetched fresh when online)
- `.nojekyll`: tells GitHub Pages to serve the files as they are
