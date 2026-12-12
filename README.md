# SPY Chart Drill

Practice 0DTE SPY reads on 5-minute morning charts. Step forward candle by candle, then take a call, a put or sit out, and get scored on read, plan, size and result.

The charts are synthetic sessions built to trade like SPY days, not real prices. You can load your own SPY 5-minute CSV under Settings to drill on real days.

Plain static files, no build step. Installable on a phone (Add to Home Screen) and works offline. Scores and history are kept on the device.

- **Deploy (Cloudflare):** Workers & Pages → Create → Import a repository → pick this repo → Deploy. No build command.
- **Local:** `python3 -m http.server` in this folder, open http://localhost:8000.
- **Update from the Claude page:** `python3 tools/build.py <path to the page's index.html>` rewrites `index.html` and `sw.js` here.
