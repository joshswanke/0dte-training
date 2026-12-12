// Copies the app's web files from the repo root into www/, which Capacitor bundles into the iPhone app.
import { cpSync, mkdirSync, rmSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..', '..');
const www = join(here, '..', 'www');
rmSync(www, { recursive: true, force: true });
mkdirSync(www, { recursive: true });
for (const f of ['index.html', 'privacy.html', 'manifest.webmanifest', 'icons', 'fonts']) {
  cpSync(join(root, f), join(www, f), { recursive: true });
}
console.log('Copied the web app into', www);
