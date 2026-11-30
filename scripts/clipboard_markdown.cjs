// Read inert clipboard HTML from stdin. Reuse OpenCLI's installed DOM and Markdown libraries.
const fs = require('node:fs');
const { createRequire } = require('node:module');
const opencli = createRequire(fs.realpathSync(process.argv[2]));
const Turndown = opencli('turndown');
const domino = createRequire(opencli.resolve('turndown'))('@mixmark-io/domino');
const doc = domino.createDocument(fs.readFileSync(0, 'utf8'));
const labels = new Set(JSON.parse(process.argv[4] || '[]'));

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
for (const el of Array.from(doc.body.querySelectorAll('script,style,noscript,template,[hidden],[aria-hidden="true"]'))) {
  el.remove();
}
for (const el of Array.from(doc.body.querySelectorAll('[style]'))) {
  if (/\bdisplay\s*:\s*none\b|\bvisibility\s*:\s*hidden\b/i.test(el.getAttribute('style') || '')) {
    el.remove();
  }
}
const article = doc.querySelector('#js_content');
const root = article || doc.body;
const text = selector => doc.querySelector(selector)?.textContent.trim() || '';
const metadata = {
  title: text('#activity-name, #js_text_title, .rich_media_title'),
  account: text('#js_name, .wx_follow_nickname'),
  author: text('#js_author_name'),
  date: text('#publish_time'),
};
// Notices can be plain text beside #js_content. Return only recognized labels from the article area.
const notices = new Set();
const page = doc.querySelector('#js_article') || article?.parentElement || doc.body;
const controls = 'button,[role="button"],[role="alert"]';
const gate = '#js_verify,.weui-msg,[role="alert"]';
const unrelated = 'blockquote,pre,code,aside,footer,nav,[role="navigation"],#js_cmt_area';
for (const el of doc.body.querySelectorAll(`p,div,span,a,${controls},.weui-msg__title,.weui-msg__desc`)) {
  if (!page.contains(el) && !el.closest(gate)) continue;
  if (article && (el.contains(article) || (article.contains(el) && !el.matches(controls)))) continue;
  if (el.closest(unrelated) || el.querySelector(unrelated)) continue;
  const label = el.textContent.trim();
  if (labels.has(label)) notices.add(label);
}
for (const el of Array.from(root.querySelectorAll('link,base,iframe,object,embed,svg,form,button'))) {
  el.remove();
}
for (const el of Array.from(root.querySelectorAll('*'))) {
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
  notices: Array.from(notices),
}));
