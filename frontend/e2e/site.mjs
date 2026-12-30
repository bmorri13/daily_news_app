// Opens the running site in Chrome and checks that it shows what the backend holds.
// The pages fetch their data in the browser, so a 200 alone does not show that they work.
//   node e2e/site.mjs http://localhost:3000
import { chromium } from 'playwright-core';

const site = process.argv[2] ?? 'http://localhost:3000';
const browser = await chromium.launch({ channel: 'chrome' });
const page = await browser.newPage();
const errors = [];
page.on('pageerror', (error) => errors.push(error.message));

const get = async (path) => {
  const response = await fetch(site + path);
  if (!response.ok) throw new Error(`${path} answered ${response.status}`);
  return response.json();
};

try {
  const digest = await get('/api/digest');
  const story = Object.values(digest.categories).flat()[0];
  const issue = await get('/api/newsletter/latest');

  await page.goto(site);
  await page.getByRole('button', { name: story.title }).first().click();
  await page.getByText(story.key_points[0]).waitFor();
  console.log(`digest: opened "${story.title}"`);

  await page.goto(site);
  await page.getByRole('tab', { name: 'tl;dr sec' }).first().click();
  await page.getByText(issue.title).first().waitFor();
  await page.getByRole('button', { name: 'Read the full issue here' }).click();
  await page.locator('#newsletter-full').getByRole('link').first().waitFor();
  console.log(`newsletter: opened "${issue.title}"`);

  // The stylesheet: without it the page is readable and wrong.
  const styled = await page.evaluate(
    () => getComputedStyle(document.documentElement).getPropertyValue('--fg').trim() !== ''
      && getComputedStyle(document.querySelector('.newsletter-content')).overflowX === 'auto'
  );
  if (!styled) throw new Error('the stylesheet is missing');

  // The public side is read-only: see middleware.ts.
  const post = await fetch(`${site}/api/fetch/trigger`, { method: 'POST' });
  if (post.status !== 405) throw new Error(`a POST from outside answered ${post.status}, not 405`);

  if (errors.length) throw new Error(`errors in the page: ${errors.join('; ')}`);
} finally {
  await browser.close();
}
