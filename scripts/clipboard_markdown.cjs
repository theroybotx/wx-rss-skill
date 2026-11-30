// Read inert clipboard HTML from stdin. Reuse OpenCLI's installed DOM and Markdown libraries.
const fs = require('node:fs');
const { createRequire } = require('node:module');
const opencli = createRequire(fs.realpathSync(process.argv[2]));
const Turndown = opencli('turndown');
const domino = createRequire(opencli.resolve('turndown'))('@mixmark-io/domino');
const doc = domino.createDocument(fs.readFileSync(0, 'utf8'));
const article = doc.querySelector('#js_content');
const root = article || doc.body;
const text = selector => doc.querySelector(selector)?.textContent.trim() || '';

const metadata = {
  title: text('#activity-name, #js_text_title, .rich_media_title'),
  account: text('#js_name, .wx_follow_nickname'),
  author: text('#js_author_name'),
  date: text('#publish_time'),
};

function webUrl(raw, source) {
  if (!raw?.trim()) return '';
  try {
    const url = new URL(raw, source);
    return ['https:', 'http:'].includes(url.protocol) ? url.href : '';
  } catch {
    return '';
  }
}

const source = process.argv[3];
for (const el of Array.from(root.querySelectorAll('script,style,link,base,iframe,object,embed,svg,form,button,noscript,template,[hidden],[aria-hidden="true"]'))) {
  el.remove();
}
for (const el of Array.from(root.querySelectorAll('*'))) {
  if (/\bdisplay\s*:\s*none\b|\bvisibility\s*:\s*hidden\b/i.test(el.getAttribute('style') || '')) {
    el.remove();
    continue;
  }
  const href = webUrl(el.getAttribute('href'), source);
  const src = webUrl(el.getAttribute('data-src') || el.getAttribute('src'), source);
  // Some GFM tables serialize as HTML, so strip event handlers and other active attributes as well.
  for (const attr of Array.from(el.attributes)) {
    if (!['alt', 'colspan', 'rowspan', 'start'].includes(attr.name)) el.removeAttribute(attr.name);
  }
  if (el.tagName === 'A' && href) el.setAttribute('href', href);
  if (el.tagName === 'IMG' && src) el.setAttribute('src', src);
}

const td = new Turndown({ headingStyle: 'atx', codeBlockStyle: 'fenced', bulletListMarker: '-' });
td.use(opencli('turndown-plugin-gfm').gfm);
const escapeText = td.escape.bind(td);
td.escape = value => escapeText(value).replace(/</g, '&lt;');
const body = td.turndown(root.innerHTML).replace(/\u00a0/g, ' ');

process.stdout.write(JSON.stringify({
  ...metadata,
  body,
  scoped: Boolean(article),
}));
