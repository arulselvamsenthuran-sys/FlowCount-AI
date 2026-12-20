import { test, expect } from "@playwright/test";
import path from "node:path";
test.use({ channel: "msedge" });
const site = process.env.TEST_URL || "http://127.0.0.1:3000";
test("offline", async ({ page }) => {
  await page.route("**/api/v1/health", (r) => r.abort());
  await page.goto(site);
  await expect(page.getByText("Backend offline")).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Start analysis" }),
  ).toBeDisabled();
});
test("real annotated playback", async ({ page }) => {
  test.setTimeout(120000);
  const issues: string[] = [];
  page.on("pageerror", (e) => issues.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") issues.push(m.text());
  });
  await page.goto(site);
  await page
    .locator("input[type=file]")
    .setInputFiles(
      path.resolve(process.env.FIXTURES || "../../.tools", "people.mp4"),
    );
  await page.getByLabel("Reverse entry direction").click();
  await page.getByRole("button", { name: "Start analysis" }).click();
  await page.getByText("Cancel analysis").click();
  await page.getByRole("button", { name: "Start analysis" }).click();
  await expect(page.getByRole("button", { name: "Processed" })).toHaveAttribute(
    "aria-pressed",
    "true",
    { timeout: 90000 },
  );
  await expect(page.getByLabel("Move start")).toHaveCount(0);
  await page.getByLabel("Play", { exact: true }).click();
  await page.waitForFunction(
    () => document.querySelector("video")!.currentTime > 0.2,
  );
  await page.getByLabel("Pause", { exact: true }).click();
  await page.screenshot({ path: "test-results/analysis.png", fullPage: true });
  await page.getByText("Original", { exact: true }).click();
  await expect(page.getByText(/Right of line/)).toBeVisible();
  await page.getByLabel("Move start").press("ArrowRight");
  await expect(
    page.getByRole("button", { name: "Start analysis" }),
  ).toBeEnabled();
  expect(issues).toEqual([]);
});

import { atTime } from "../src/services/analysis";
test("seek, simultaneous events and replay", () => {
  const rows = [1, 1, 2].map((timestamp_seconds, i) => ({
    timestamp_seconds,
    event_id: i + 1,
    track_id: i + 1,
    direction: "IN" as const,
    in_total: i + 1,
    out_total: 0,
  }));
  expect(
    [0, 1, 2, 1.4, 1.4, 0, 2].map((t) => atTime(rows, t)?.in_total ?? 0),
  ).toEqual([0, 2, 3, 2, 2, 0, 3]);
});

test("reference playback and event navigation", async ({ page }) => {
  const synthetic = process.env.SYNTHETIC_GATE === "1";
  test.skip(
    !synthetic && !process.env.REVIEW_CLIP,
    "Local authorised clip required",
  );
  test.setTimeout(120000);
  await page.goto(site);
  await page
    .locator("input[type=file]")
    .setInputFiles(
      synthetic
        ? path.resolve(process.env.FIXTURES || "../../.tools", "people.mp4")
        : process.env.REVIEW_CLIP!,
    );
  if (synthetic) {
    const start = page.getByLabel("Move start");
    const finish = page.getByLabel("Move end");
    for (let i = 0; i < 40; i++) await start.press("ArrowUp");
    for (let i = 0; i < 12; i++) await start.press("ArrowRight");
    for (let i = 0; i < 49; i++) await finish.press("ArrowDown");
    for (let i = 0; i < 64; i++) await finish.press("ArrowLeft");
  } else {
    const line = page.getByLabel("Move line");
    for (let i = 0; i < 22; i++) await line.press("ArrowDown");
  }
  await page.getByRole("button", { name: "Start analysis" }).click();
  const summary = page.locator("summary");
  await expect(summary).toContainText("Playback 0", { timeout: 90000 });
  await summary.click();
  const rows = page.locator("details button");
  expect(await rows.count()).toBeGreaterThan(0);
  await rows.first().click();
  const video = page.locator("video");
  await expect
    .poll(() => video.evaluate((v) => (v as HTMLVideoElement).currentTime))
    .toBeGreaterThan(0);
  const end = await video.evaluate((v) => (v as HTMLVideoElement).duration);
  for (const t of [end, 0, end]) {
    await video.evaluate((v, t) => {
      (v as HTMLVideoElement).currentTime = t;
    }, t);
    await expect(summary).toContainText(
      "Playback " + (t ? await rows.count() : 0),
    );
  }
  await page.getByLabel("Clear video").click();
  await expect(summary).toHaveCount(0);
});

test("queue busy allows retry", async ({ page }) => {
  await page.route("**/api/v1/analysis", (r) =>
    r.fulfill({
      status: 429,
      headers: { "Retry-After": "5", "Access-Control-Allow-Origin": site },
    }),
  );
  await page.goto(site);
  await page
    .locator("input[type=file]")
    .setInputFiles(
      path.resolve(process.env.FIXTURES || "../../.tools", "people.mp4"),
    );
  await page.getByRole("button", { name: "Start analysis" }).click();
  await expect(page.locator("main").getByRole("alert")).toContainText(
    "Analysis busy",
  );
  await expect(
    page.getByRole("button", { name: "Retry analysis" }),
  ).toBeEnabled();
});
