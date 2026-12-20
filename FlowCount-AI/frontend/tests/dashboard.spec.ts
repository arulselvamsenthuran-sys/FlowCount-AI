import { test, expect } from "@playwright/test";
import { move } from "../src/components/video/Preview";
import { initial } from "../src/types";
import path from "node:path";
test.use({ channel: "msedge" });
test("geometry", () => {
  expect(move(initial, "start", 0.76, 0)).toEqual(initial);
  expect(move(initial, "line", 1, -1).end).toEqual({ x: 1, y: 0 });
  expect(move(initial, "end", -0.76, 0.25).end).toEqual({ x: 0.12, y: 0.75 });
});
test("local preview", async ({ page }) => {
  test.setTimeout(75000);
  const issues: string[] = [];
  page.on("pageerror", (e) => issues.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") issues.push(m.text());
  });
  page.on("request", (r) => {
    if (r.method() === "POST") issues.push(r.url());
  });
  const fixture = (name: string) =>
    path.resolve(process.env.FIXTURES || "../../.tools", name + ".mp4");
  await page.goto(process.env.TEST_URL || "http://127.0.0.1:3000");
  await expect(page.getByText("Backend connected")).toBeVisible({
    timeout: 12000,
  });
  await page.screenshot({ path: "test-results/desktop.png", fullPage: true });
  const input = page.locator("input[type=file]");
  for (const [name, size] of [
    ["bad.txt", 10],
    ["broken.mp4", 20],
    ["large.mp4", 25000001],
  ] as const) {
    await input.setInputFiles({
      name,
      mimeType: "video/mp4",
      buffer: Buffer.alloc(size),
    });
    await expect(page.locator("main").getByRole("alert")).toBeVisible();
  }
  await input.setInputFiles(fixture("320x240"));
  await expect(page.getByText(/15 seconds or less/)).toBeVisible();
  await input.setInputFiles(fixture("1280x720"));
  await expect(page.getByText("1280 × 720")).toBeVisible();
  await page.getByLabel("Play", { exact: true }).click();
  await page.getByLabel("Pause", { exact: true }).click();
  const start = page.getByLabel("Move start");
  const before = (await start.boundingBox())!;
  await page.mouse.move(before.x + 18, before.y + 18);
  await page.mouse.down();
  await page.mouse.move(before.x + 70, before.y + 68);
  await page.mouse.up();
  expect((await start.boundingBox())!.y - before.y).toBeCloseTo(50, 0);
  await page.getByLabel("Reverse entry direction").click();
  await expect(page.getByText(/Right of line/)).toBeVisible();
  await page.getByText("Reset", { exact: true }).click();
  await expect(page.getByText(/Left of line/)).toBeVisible();
  await input.setInputFiles(fixture("360x640"));
  await expect(page.getByText("360 × 640")).toBeVisible();
  for (const width of [768, 375, 320]) {
    await page.setViewportSize({ width, height: 812 });
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBe(width);
    const v = (await page.locator("video").boundingBox())!;
    expect(((await start.boundingBox())!.x + 18 - v.x) / v.width).toBeCloseTo(
      0.12,
      2,
    );
  }
  await page.screenshot({ path: "test-results/mobile.png", fullPage: true });
  await page.getByLabel("Clear video").click();
  await expect(page.locator("video")).toHaveCount(0);
  await expect(page.getByText("Browse files")).toBeVisible();
  expect(issues).toEqual([]);
});
