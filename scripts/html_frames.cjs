#!/usr/bin/env node
// Capture a frame sequence from a trusted local HTML scene.
// Usage: node html_frames.cjs INPUT.html OUTPUT_DIR WIDTH HEIGHT FPS COUNT [START]
// PLAYWRIGHT_CORE and CHROMIUM_PATH may point to local installations.

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { pathToFileURL } = require('node:url');

const engine = path.resolve(__dirname, '../engines/html-explainer');
const timeout = 30_000;

function playwright() {
  if (process.env.PLAYWRIGHT_CORE) {
    return require(path.resolve(process.env.PLAYWRIGHT_CORE));
  }

  const candidates = [
    path.join(engine, 'node/node_modules/playwright-core'),
    path.join(os.homedir(), '.config/opencode/skills/html-explainer/node/node_modules/playwright-core'),
  ];
  for (const candidate of candidates) {
    if (fs.existsSync(candidate)) return require(candidate);
  }
  throw new Error('playwright-core was not found. Set PLAYWRIGHT_CORE to its installation directory.');
}

function chromiumPath() {
  if (process.env.CHROMIUM_PATH) return path.resolve(process.env.CHROMIUM_PATH);

  const cache = path.join(os.homedir(), '.cache/ms-playwright');
  if (!fs.existsSync(cache)) return undefined;

  const revisions = fs.readdirSync(cache).filter(name => /^chromium_headless_shell-\d+$/.test(name));
  revisions.sort((a, b) => Number(b.split('-').at(-1)) - Number(a.split('-').at(-1)));
  for (const revision of revisions) {
    const directory = path.join(cache, revision);
    for (const platform of fs.readdirSync(directory)) {
      if (!platform.startsWith('chrome-headless-shell-')) continue;
      const binary = path.join(directory, platform, 'chrome-headless-shell');
      if (fs.existsSync(binary)) return binary;
    }
  }
  // Let Playwright resolve its normal browser installation on other platforms.
  return undefined;
}

async function withinDeadline(operation, label) {
  let timer;
  try {
    return await Promise.race([
      operation,
      new Promise((_, reject) => {
        timer = setTimeout(() => reject(new Error(`${label} timed out`)), timeout);
      }),
    ]);
  } finally {
    clearTimeout(timer);
  }
}

async function main(args) {
  const [source, output, ...sizes] = args;
  const [width, height, fps, count, start = 0] = sizes.map(Number);
  if (![6, 7].includes(args.length) || !Number.isSafeInteger(start) || start < 0 || !source || !output ||
      ![width, height, count].every(value => Number.isSafeInteger(value) && value > 0) ||
      !Number.isFinite(fps) || fps <= 0) {
    throw new Error('Usage: node html_frames.cjs INPUT.html OUTPUT_DIR WIDTH HEIGHT FPS COUNT [START]');
  }

  const scene = pathToFileURL(path.resolve(source));
  if (!fs.existsSync(path.resolve(source)) || !fs.statSync(path.resolve(source)).isFile()) {
    throw new Error(`Cannot read the local HTML scene at ${source}`);
  }
  scene.searchParams.set('capture', '1');

  const assets = ['gsap.min.js', 'motion.js'].map(file =>
    fs.readFileSync(path.join(engine, 'assets', file), 'utf8')
  );

  const { chromium } = playwright();
  const browser = await chromium.launch({
    executablePath: chromiumPath(),
    headless: true,
    args: ['--disable-gpu', '--disable-background-networking', '--force-color-profile=srgb'],
    timeout,
  });
  try {
    const context = await browser.newContext({
      viewport: { width, height },
      deviceScaleFactor: 1,
      serviceWorkers: 'block',
      acceptDownloads: false,
    });
    await context.route('**/*', route => {
      const { protocol } = new URL(route.request().url());
      return ['file:', 'data:', 'blob:', 'about:'].includes(protocol)
        ? route.continue()
        : route.abort('blockedbyclient');
    });
    await context.routeWebSocket('**/*', socket => socket.close());

    const page = await context.newPage();
    let pageError;
    page.on('pageerror', error => { pageError ??= error; });
    await page.addInitScript({ content: ['window.__MG_RENDER__ = true;', ...assets].join('\n') });
    await page.goto(scene.href, { waitUntil: 'load', timeout });
    const seek = await withinDeadline(page.evaluate(async () => {
      await Promise.all([
        document.fonts?.ready,
        typeof window.__ready === 'function' ? window.__ready() : window.__ready,
      ]);
      await document.fonts?.ready;

      return ['__seek', 'renderFrame', 'seekToFrame', 'seekTo'].find(name =>
        typeof window[name] === 'function'
      ) || (window.__tl || Object.values(window.__timelines || {}).some(Boolean) ? 'gsap' : '');
    }), 'HTML scene initialization');
    if (pageError) throw pageError;
    if (!seek) throw new Error('The HTML scene has no frame-seek function or GSAP timeline.');

    fs.mkdirSync(output, { recursive: true });
    for (let frame = start; frame < start + count; frame++) {
      const seconds = frame / fps;
      await withinDeadline(page.evaluate(async ({ seek, seconds, frame }) => {
        if (seek === 'gsap') {
          const timeline = window.__tl || Object.values(window.__timelines).find(Boolean);
          timeline.pause(seconds, false);
          for (const animation of document.getAnimations()) {
            animation.pause();
            animation.currentTime = seconds * 1000;
          }
        } else {
          await window[seek](seek === 'seekToFrame' ? frame : seconds);
        }
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      }, { seek, seconds, frame }), `Seeking frame ${frame}`);
      if (pageError) throw pageError;

      await page.screenshot({
        path: path.join(output, `${String(frame).padStart(6, '0')}.png`),
        type: 'png',
        omitBackground: true,
        timeout,
      });
      if (pageError) throw pageError;
    }
  } finally {
    await browser.close();
  }
}

main(process.argv.slice(2)).catch(error => {
  console.error(`HTML frame capture failed: ${error.message}`);
  process.exitCode = 1;
});
