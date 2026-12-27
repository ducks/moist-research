import { chromium, firefox } from "playwright";
import AxeBuilder from "@axe-core/playwright";
import { spawn } from "node:child_process";
import { once } from "node:events";
import assert from "node:assert/strict";
import fs from "node:fs";
const server = spawn("python3", ["scripts/serve.py", "0"], {
  stdio: ["ignore", "pipe", "ignore"],
});
const browserType = process.env.BROWSER === "firefox" ? firefox : chromium;
let browser;
try {
  const baseURL = String((await once(server.stdout, "data"))[0]).trim();
  browser = await browserType.launch();
  const context = await browser.newContext({ baseURL });
  const p = await context.newPage();
  const errors = [];
  p.on("pageerror", (e) => errors.push(e.message));
  p.on("console", (msg) => {
    if (msg.type() === "error" && !msg.text().includes("404"))
      errors.push(msg.text());
  });
  p.on("response", (r) => {
    if (r.status() >= 400 && !r.url().endsWith("/absent/"))
      errors.push(r.url());
  });
  async function visit(path) {
    await p.goto(path);
    await p.evaluate(() => document.fonts.ready);
  }
  const output = "artifacts";
  fs.mkdirSync(output, { recursive: true });
  const shot = process.argv.includes("--screenshots");
  async function fits() {
    const width = await p.evaluate(
      () => document.documentElement.scrollWidth - innerWidth,
    );
    assert.ok(
      width <= 1,
      p.url() + " overflow " + width + " at " + p.viewportSize().width,
    );
  }
  async function audit() {
    const result = await new AxeBuilder({ page: p })
      .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
      .analyze();
    assert.deepEqual(
      result.violations.map((v) => [v.id, v.nodes.map((n) => n.target)]),
      [],
      p.url(),
    );
  }
  const catalog = JSON.parse(fs.readFileSync("public/research.json"));
  const featured = p.locator(".feature");
  // Pin the screenshot specimen and exercise every selection below.
  await p.addInitScript((shots) => {
    const sample = new URL(location.href).searchParams.get("sample");
    if (location.pathname === "/" && (sample !== null || shots)) {
      sessionStorage.removeItem("lastExperiment");
      Math.random = () => Number(sample);
    }
  }, shot);
  await visit("/?sample=0");
  const initial = await p.evaluate(() =>
    performance
      .getEntriesByType("resource")
      .map((r) => [r.name, r.transferSize]),
  );
  assert.equal(initial.filter(([url]) => url.includes("webp")).length, 1);
  console.log(
    "Homepage transfer including HTTP overhead",
    initial.reduce((n, r) => n + r[1], 0) +
      (await p.evaluate(
        () => performance.getEntriesByType("navigation")[0].transferSize,
      )),
  );
  if (shot) {
    await p.setViewportSize({ width: 1200, height: 630 });
    await p.addStyleTag({
      content:
        'header nav,main>section,footer{display:none!important} header:after{content:"research.getmoist.dev";font:20px Plex} .hero{padding-top:54px}',
    });
    await p.screenshot({ path: "static/social.png" });
  }
  for (const [width, height] of [
    [1440, 1080],
    [1440, 900],
    [1280, 800],
    [390, 844],
    [375, 812],
    [320, 680],
    [768, 1024],
    [1024, 800],
    [1920, 1080],
    [720, 450],
  ]) {
    await p.setViewportSize({ width, height });
    await visit("/");
    await fits();
    assert.ok(
      await p
        .locator("h1")
        .evaluate(
          (el) =>
            Math.round(
              el.clientHeight / parseFloat(getComputedStyle(el).lineHeight),
            ) === 2,
        ),
      "headline at " + width,
    );
    if (shot)
      await p.screenshot({
        path: output + "/home-" + width + "x" + height + ".png",
      });
    if (width === 1440 && height === 1080 && shot)
      await p.screenshot({ path: output + "/homepage.png", fullPage: true });
    if (width === 390) {
      await p.locator('header a[href="/about/"]').click();
      await p.waitForURL("**/about/");
    }
  }
  await p.setViewportSize({ width: 1440, height: 1080 });
  await visit("/");
  const mark = p.locator(".brand .waves");
  const motion = () =>
    mark.evaluate((el) => getComputedStyle(el, "::before").animationName);
  await mark.hover();
  assert.equal(await motion(), "wave");
  await p.mouse.move(0, 0);
  assert.equal(await motion(), "none");
  await p.keyboard.press("Tab");
  await p.keyboard.press("Tab");
  assert.equal(await motion(), "wave");
  const theme = p.locator("#theme");
  assert.equal(await p.locator("html").getAttribute("data-theme"), "dark");
  await theme.focus();
  await p.keyboard.press("Enter");
  await visit("/research/");
  assert.equal(await p.locator("html").getAttribute("data-theme"), "light");
  await audit();
  await visit("/");
  if (shot) await p.screenshot({ path: output + "/paper.png" });
  await theme.click();
  await visit("/");
  assert.equal(await p.locator("html").getAttribute("data-theme"), "dark");
  await audit();
  for (const [i, record] of catalog.experiments.entries()) {
    await visit("/?sample=" + (i + 0.5) / catalog.experiments.length);
    assert.equal(await featured.count(), 1);
    assert.equal(await p.locator(".cards").count(), 0);
    assert.equal(
      await featured.locator("h2 a").getAttribute("href"),
      record.url,
    );
    assert.equal(await featured.locator("h2").innerText(), record.title);
    const action = await featured.locator(".button").getAttribute("href");
    assert.ok(
      action.startsWith("https://") ||
        action === "/enlightenment/" ||
        action === record.url,
    );
    const plate = p.locator("#preview .plate");
    if (record.figure.figure_asset) {
      assert.equal(
        await plate.getAttribute("src"),
        "/" + record.figure.figure_asset,
      );
      assert.equal(await plate.getAttribute("alt"), record.figure.figure_alt);
      assert.ok(await plate.evaluate((img) => img.naturalWidth > 0));
    } else assert.equal(await plate.count(), 0);
    await fits();
    if (shot && record.slug === "rattle")
      await p.screenshot({ path: output + "/home-rattle.png", fullPage: true });
  }
  if (!shot && catalog.experiments.length > 1) {
    await visit("/");
    const first = await featured.locator("h2 a").getAttribute("href");
    await p.reload();
    assert.notEqual(await featured.locator("h2 a").getAttribute("href"), first);
  }
  await p.emulateMedia({ reducedMotion: "reduce" });
  await mark.hover();
  assert.equal(await motion(), "none");
  assert.equal(
    await p
      .locator("#preview figure:not([aria-hidden])")
      .first()
      .evaluate((el) => getComputedStyle(el).animationName),
    "none",
  );
  await p.locator('header a[href="/research/"]').click();
  await p.waitForSelector("form");
  await audit();
  for (const width of [320, 390, 768, 1024, 1440]) {
    await p.setViewportSize({ width, height: 900 });
    await fits();
    const cards = p.locator(".cards li");
    assert.equal(await cards.count(), catalog.experiments.length);
    const tops = await cards.evaluateAll((items) =>
      items.map((i) => i.offsetTop),
    );
    assert.equal(tops[0] === tops[1], width > 700);
    assert.ok(tops[2] > tops[0]);
    if (shot && (width === 390 || width === 1440)) {
      await p.locator(".cards img").evaluateAll((images) =>
        Promise.all(
          images.map((img) => {
            img.loading = "eager";
            return img.decode();
          }),
        ),
      );
      await p.screenshot({
        path: output + "/cards-" + width + "-full.png",
        fullPage: true,
      });
    }
  }
  await p.fill("input", "with a witness");
  assert.equal(
    await p.locator(".cards li:visible h2").innerText(),
    "Enlightenment",
  );
  await p.fill("input", "Zoned");
  assert.equal(await p.locator("li:visible").count(), 1);
  await p.reload();
  assert.equal(await p.inputValue("input"), "Zoned");
  await p.fill("input", "__unlisted_experiment__");
  await p.selectOption("[name=status]", "suspended");
  await p.waitForSelector("#empty");
  await p.click("button[type=reset]");
  await p.selectOption("[name=dept]", "synthetic-urbanism");
  await p.locator("li:visible a").click();
  await p.waitForURL("**/research/zoned/");
  await audit();
  await p.click("[rel=next]");
  await p.waitForURL("**/research/showrunner/");
  for (const path of [
    "/research/",
    "/departments/",
    "/publications/",
    "/about/",
    "/colophon/",
    "/absent/",
    ...catalog.experiments.map((x) => x.url),
  ]) {
    await visit(path);
    if (
      [
        "/about/",
        "/departments/",
        "/colophon/",
        "/publications/",
        "/absent/",
      ].includes(path)
    )
      await audit();
    if (path === "/absent/")
      assert.equal(await p.textContent("h1"), "Inconclusive.");
    for (const width of [375, 768, 1440]) {
      await p.setViewportSize({ width, height: 900 });
      await fits();
      if (
        shot &&
        width === 1440 &&
        ["/research/", "/research/zoned/", "/about/"].includes(path)
      )
        await p.screenshot({
          path: output + "/" + path.split("/").filter(Boolean).at(-1) + ".png",
          fullPage: true,
        });
    }
  }
  await visit("/anyware/");
  await p.reload();
  assert.equal(await p.textContent("h1"), "Anyware");
  for (const mode of ["dark", "light"]) {
    if (mode === "light") await theme.click();
    await p.reload();
    assert.equal(await p.locator("html").getAttribute("data-theme"), mode);
    await audit();
    for (const width of [1440, 375, 320]) {
      await p.setViewportSize({ width, height: 900 });
      await p.evaluate(() => document.fonts.ready);
      await fits();
      assert.ok(
        await p
          .locator("table, pre")
          .evaluateAll((items) =>
            items.every((item) => item.scrollWidth <= item.clientWidth + 1),
          ),
      );
      if (shot && width !== 320) {
        await p.screenshot({
          path: output + "/anyware-" + mode + "-" + width + ".png",
          fullPage: true,
        });
      }
    }
  }
  await theme.click();
  await p.locator('a[href="#experiments"]').focus();
  await p.keyboard.press("Tab");
  const recipe = p.locator('a[href="#delivery-recipe"]');
  assert.ok(
    await recipe.evaluate(
      (el) =>
        el.matches(":focus-visible") &&
        getComputedStyle(el).outlineStyle !== "none",
    ),
  );
  await p.keyboard.press("Enter");
  await p.waitForURL("**/anyware/#delivery-recipe");
  for (const name of [
    "run.py",
    "zero.sh",
    "comparison.csv",
    "sources.csv",
    "trials.csv",
  ]) {
    const path = "/downloads/anyware/" + name;
    const response = await context.request.get(path);
    assert.equal(response.status(), 200);
    assert.ok((await response.body()).equals(fs.readFileSync("static" + path)));
  }
  // A 1440 × 900 display at 200% zoom has a 720 × 450 CSS viewport.
  const zoomed = await browser.newPage({
    baseURL,
    viewport: { width: 720, height: 450 },
    deviceScaleFactor: 2,
  });
  for (const route of [
    "/",
    "/research/",
    "/research/enlightenment/",
    "/anyware/",
  ]) {
    await zoomed.goto(route);
    await zoomed.evaluate(() => document.fonts.ready);
    assert.ok(
      await zoomed.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    );
  }
  await zoomed.close();
  const bare = await browser.newPage({
    baseURL,
    javaScriptEnabled: false,
    viewport: { width: 390, height: 844 },
  });
  await bare.goto("/");
  assert.equal(await bare.locator(".feature").count(), 1);
  assert.equal(await bare.locator(".cards").count(), 0);
  assert.equal(await bare.locator("#preview .plate").count(), 1);
  await bare.click('header a[href="/research/"]');
  await bare.waitForURL("**/research/");
  assert.equal(
    await bare.locator(".cards li:visible").count(),
    catalog.experiments.length,
  );
  await bare.click('.cards a[href="/anyware/"]');
  await bare.waitForURL("**/anyware/");
  await bare.click('a[href="#delivery-recipe"]');
  await bare.waitForURL("**/anyware/#delivery-recipe");
  await bare.goto("/research/");
  await bare.locator(".cards a").first().click();
  await bare.waitForURL("**/research/enlightenment/");
  await bare.click('a.button[href="/enlightenment/"]');
  await bare.waitForURL("**/enlightenment/");
  assert.ok(await bare.locator("noscript").count());
  await p.setViewportSize({ width: 1280, height: 820 });
  await p.clock.install();
  await visit("/?sample=0");
  await p.click('.feature a[href="/enlightenment/"]');
  await p.waitForURL("**/enlightenment/");
  await p.evaluate(() => document.fonts.ready);
  await fits();
  await audit();
  if (shot) await p.screenshot({ path: output + "/enlightenment.png" });
  await p.click("#begin");
  const say = async (text) => {
    await p.fill("#question", text);
    await p.press("#question", "Enter");
  };
  await say("You are a lamp.");
  await say("You are a lamp.");
  assert.match(await p.innerText("#log"), /suggestions/);
  await say("Can you look down?");
  await p.click("#pause");
  const remaining = await p.innerText("#clock");
  await p.reload();
  assert.equal(await p.innerText("#clock"), remaining);
  assert.equal(await p.innerText("#pause"), "Resume");
  await p.click("#pause");
  await p.setViewportSize({ width: 375, height: 812 });
  await say("Can you produce light?");
  assert.match(await p.innerText("#log"), /Light falls/);
  await audit();
  await fits();
  if (shot) {
    await p.waitForTimeout(1600);
    await p.screenshot({ path: output + "/enlightenment-mobile.png" });
  }
  await say("What would you call something that provides illumination?");
  await say("And what does that make you?");
  assert.equal(await p.innerText("#result h2"), "Enlightenment");
  await p.click("#again");
  await p.clock.fastForward(601000);
  assert.equal(await p.innerText("#result h2"), "Inconclusive");
  assert.deepEqual(errors, []);
  console.log(browserType.name(), "checks passed");
} finally {
  await browser?.close();
  server.kill();
}
