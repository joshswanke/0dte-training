# 0DTE Trainer

Practice same-day options reads on 5-minute morning charts. Each chart opens between 9:45 and 10:40 with the rest of the day hidden. Step forward candle by candle until you see your setup (last entry 11:30), then take a call, a put or sit out. You get scored on read, plan, size and result, with a lesson and a breakdown of how the money came out.

The charts are made up: sessions modeled on a large index ETF's 5-minute days, not real prices. Option prices are Black-Scholes estimates. You can load your own 5-minute CSV under Settings. Shipping real market data in a public app needs a data license, so the made-up charts are the default.

Education only, not financial advice. The app shows this every time it opens (and again after 30 minutes away), with a short how-to after the first one (replayable from Settings).

Plain static files, no build step. Installable on a phone (Add to Home Screen) and works offline. Scores and history stay on the device. See `privacy.html`.

## Web (Cloudflare)

Workers & Pages → Create → Import a repository → pick this repo → Deploy. No build command. The privacy policy is then at `/privacy.html` on your site; use that address as the Privacy Policy URL in App Store Connect.

Updates: every push to `main` should start a new build. Check the Worker's Deployments tab, and if no build shows up, open Settings → Build and make sure this repo is connected with `main` as the production branch. The app's Settings shows the build time it's running ("Version: …").

Local: `python3 -m http.server` in this folder, open http://localhost:8000.

## iPhone app (App Store)

`ios-app/` wraps the same files in a native iPhone app with Capacitor. The files are bundled inside the app, so it runs offline, and taps give haptic feedback. This has to be built on a Mac; it can't be built or submitted from Claude.

You need: a Mac with Xcode (from the Mac App Store), Node.js 22 or newer, and an Apple Developer Program membership ($99 a year, developer.apple.com/programs).

1. In Terminal: `cd ios-app`, then `npm install`.
2. `npx cap add ios` (first time only). This creates the Xcode project in `ios-app/ios`.
3. `npm run sync` copies the web app in and updates the project. Run it again after any change to `index.html`.
4. `npm run open` opens Xcode. Under Signing & Capabilities, pick your team. Change the bundle ID (`com.joshswanke.trainer0dte`) here and in `capacitor.config.json` if you want another.
5. In Assets → AppIcon, drop in `ios-app/resources/icon-1024.png`.
6. Run it on your iPhone from Xcode to test. Then Product → Archive → Distribute App → App Store Connect.
7. In App Store Connect: create the app, add screenshots, the description, the Privacy Policy URL (your site's `/privacy.html`), the age rating, and answer App Privacy with "Data Not Collected". Submit for review.

Things App Review looks at for an app like this: it must say it's education only and uses simulated money (it does, every time it opens), it must work without a network (it does), and it must feel like an app, not a website in a frame.

## Updating

`tools/build.py <page.html>` turns the single-file page into this folder's `index.html` and refreshes `sw.js`.

Fonts: Red Hat Display and Red Hat Text, bundled in `fonts/` under the SIL Open Font License (`fonts/OFL.txt`).
