// Optional end-to-end test with Node.js, Playwright and Chromium.
const assert = require("node:assert/strict")
const { spawn } = require("node:child_process")
const { once } = require("node:events")
const { createInterface } = require("node:readline")
const { chromium } = require("playwright")

async function test(url) {
  const browser = await chromium.launch()
  try {
    const page = await browser.newPage({ viewport: { width: 390, height: 850 } })
    const errors = []
    page.on("pageerror", error => errors.push(error.message))
    page.on("request", request => assert.equal(new URL(request.url()).origin, url))
    page.setDefaultTimeout(10000)
    await page.goto(url)
    await page.waitForFunction(() => customElements.get("turbo-frame") !== undefined)
    await page.evaluate(() => {
      window.originalHeader = document.querySelector("header")
      window.frameLoads = 0
      document.addEventListener("turbo:frame-load", () => window.frameLoads++)
    })
    await page.getByRole("link", { name: "浅煎り", exact: true }).click()
    await page.waitForFunction(() => window.frameLoads === 1)
    assert.equal(await page.locator(".card").count(), 1)
    await page.getByRole("searchbox").fill("グアテマラ")
    await page.getByRole("button", { name: "検索" }).click()
    await page.getByText("絞り込みを解除").waitFor()
    assert.equal(await page.evaluate(() => window.originalHeader === document.querySelector("header")), true)
    await page.getByText("絞り込みを解除").click()
    await page.waitForFunction(() => window.frameLoads === 3)
    await page.getByText("＋ 豆を登録").click()
    await page.getByLabel("残量（g）").fill("60")
    await page.getByRole("button", { name: "15グラム減らす" }).click()
    await page.getByText("約3杯分", { exact: false }).waitFor()
    assert.equal(await page.getByLabel("残量（g）").inputValue(), "45")
    await page.getByRole("button", { name: "15グラム増やす" }).click()
    await page.getByLabel("テイスティングメモ").fill("甘い")
    await page.getByText("2 / 500", { exact: true }).waitFor()
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390)
    await page.getByLabel("豆の名前").fill("   ")
    await page.getByRole("button", { name: "登録する" }).click()
    await page.getByRole("alert").waitFor()
    await page.getByRole("button", { name: "15グラム減らす" }).click()
    await page.getByLabel("豆の名前").fill("ケニア")
    await page.getByRole("button", { name: "登録する" }).click()
    await page.locator(".weight b").getByText("45").waitFor()
    await page.getByText("編集する").click()
    await page.getByRole("button", { name: "15グラム減らす" }).click()
    await page.getByRole("button", { name: "変更を保存" }).click()
    await page.locator(".weight b").getByText("30").waitFor()
    await page.locator("summary").click()
    await page.getByRole("button", { name: "削除する" }).click()
    await page.getByText("豆を削除しました。").waitFor()
    assert.equal(await page.evaluate(() => window.frameLoads), 3)
    assert.deepEqual(errors, [])
    console.log("Turbo Frame, Drive and Stimulus OK")
  } finally {
    await browser.close()
  }
}

async function main() {
  const server = spawn("./server", ["-addr", "127.0.0.1:0"], {
    stdio: ["ignore", "pipe", "inherit"], env: {}
  })
  try {
    const lines = createInterface({ input: server.stdout })
    const { value: addr } = await lines[Symbol.asyncIterator]().next()
    assert.ok(addr, "server did not start")
    await test("http://" + addr)
  } finally {
    if (server.kill()) await once(server, "exit")
  }
}
main().catch(error => { console.error(error); process.exitCode = 1 })
