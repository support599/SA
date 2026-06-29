#!/usr/bin/env node
/**
 * Renders a composition HTML file to a frame-sequence, then muxes it to
 * video with ffmpeg. Frames are captured against a virtual clock advanced
 * inside the page (window.__studioSetTime), not wall-clock time, so renders
 * are deterministic and reproducible. See skills/motion-graphics/SKILL.md.
 *
 * Usage: node render.js <composition.html> <out.mov> [--fps 30] [--alpha]
 */

import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import puppeteer from "puppeteer-core";

const CHROMIUM_PATH = process.env.CHROMIUM_PATH || "/opt/pw-browsers/chromium";

function parseArgs(argv) {
  const [composition, out, ...rest] = argv;
  let fps = 30;
  let alpha = false;
  for (let i = 0; i < rest.length; i++) {
    if (rest[i] === "--fps") fps = Number(rest[++i]);
    if (rest[i] === "--alpha") alpha = true;
  }
  return { composition, out, fps, alpha };
}

async function render({ composition, out, fps, alpha }) {
  if (!composition || !out) {
    console.error("Usage: node render.js <composition.html> <out.mov> [--fps 30] [--alpha]");
    process.exit(1);
  }

  const browser = await puppeteer.launch({
    executablePath: existsSync(CHROMIUM_PATH) ? CHROMIUM_PATH : undefined,
    headless: true,
  });
  const page = await browser.newPage();
  await page.goto(`file://${path.resolve(composition)}`, { waitUntil: "load" });

  const durationSec = await page.evaluate(() => {
    const root = document.querySelector("[data-duration]");
    return root ? Number(root.dataset.duration) : 5;
  });

  const frameDir = mkdtempSync(path.join(tmpdir(), "motion-frames-"));
  const totalFrames = Math.round(durationSec * fps);

  for (let i = 0; i < totalFrames; i++) {
    const t = i / fps;
    await page.evaluate((time) => {
      if (typeof window.__studioSetTime === "function") {
        window.__studioSetTime(time);
      } else {
        document.documentElement.style.setProperty("--t", String(time));
      }
    }, t);
    const framePath = path.join(frameDir, `frame_${String(i).padStart(6, "0")}.png`);
    await page.screenshot({ path: framePath, omitBackground: alpha });
  }

  await browser.close();

  const codecArgs = alpha
    ? ["-c:v", "qtrle"]
    : ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18"];

  execFileSync("ffmpeg", [
    "-y",
    "-framerate", String(fps),
    "-i", path.join(frameDir, "frame_%06d.png"),
    ...codecArgs,
    path.resolve(out),
  ], { stdio: "inherit" });

  rmSync(frameDir, { recursive: true, force: true });
  console.log(`rendered -> ${out}`);
}

render(parseArgs(process.argv.slice(2)));
