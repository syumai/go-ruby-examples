// Run against the isolated process started by test.py.
const assert = require('node:assert/strict')
const { chromium } = require('playwright')

async function test() {
  const browser = await chromium.launch()
  try {
    const page = await browser.newPage({ locale: 'en-US' })
    const errors = []
    const origin = 'http://localhost:9292'
    page.on('pageerror', error => errors.push(error.message))
    page.on('response', response => {
      if (response.status() >= 500) errors.push(response.url())
    })
    // Preserve the configured public origin and keep the test offline.
    await page.route('**/*', route => {
      const url = new URL(route.request().url())
      if (url.origin !== origin) return route.abort()
      return route.continue()
    })
    page.setDefaultTimeout(90000)
    await page.goto(origin + '/', { waitUntil: 'domcontentloaded' })
    await page.getByText('Hello from Mastodon running on gruby!', { exact: true }).first().waitFor()
    console.log(await page.title())
    await page.goto(origin + '/@gruby/1', { waitUntil: 'domcontentloaded' })
    await page.getByText('This reply is served by the same executable.', { exact: true }).first().waitFor()
    assert.deepEqual(errors, [])
    console.log('Rendered the post and reply in Chromium')
  } finally {
    await browser.close()
  }
}
test().catch(error => { console.error(error); process.exitCode = 1 })
