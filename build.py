#!/usr/bin/env python3
"""Turn writeup.md into index.html. Needs the Python "markdown" package (pip install markdown).

The write-up is the markdown file; this script wraps it in the page (the top bar back to the
site, the title block, the footer) and writes index.html next to it. Run it after editing
writeup.md, then commit both files.
"""
import datetime, html, pathlib, re
import markdown

HERE = pathlib.Path(__file__).parent
PAGE_URL = 'https://nabramoff.github.io/spacewalk-18/'
REPO_URL = 'https://github.com/nabramoff/spacewalk-18'

source = (HERE / 'writeup.md').read_text()
_, front, body = source.split('---\n', 2)
meta = dict(re.match(r'^(\w+):\s*(.*)$', line).groups() for line in front.strip().splitlines())
title, summary, status = meta['title'], meta['summary'], meta.get('status', '')
date = datetime.date.fromisoformat(meta['date'])
date_words = f"{date.day} {date.strftime('%b %Y')}"

md = markdown.Markdown(extensions=['tables', 'toc', 'smarty'], extension_configs={'toc': {'toc_depth': '2-3'}})
content = md.convert(body)
# wide tables scroll sideways on a phone instead of breaking the page
content = content.replace('<table>', '<div class="table-scroll"><table>').replace('</table>', '</table></div>')
# links to other sites open in a new tab, as on the main site
content = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', content)
for anchor in re.findall(r'href="#([^"]+)"', content):
    assert f'id="{anchor}"' in content, f'a link points at #{anchor} but no heading has that id'

status_markup = f'<span class="sep" aria-hidden="true">///</span><span class="building">{html.escape(status.title())}</span>' if status == 'building' else ''
page = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} · Nathan Abramoff</title>
  <meta name="description" content="{html.escape(summary)}">
  <meta name="color-scheme" content="light">
  <meta name="theme-color" content="#ffffff">
  <link rel="canonical" href="{PAGE_URL}">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="style.css">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Nathan Abramoff">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(summary)}">
  <meta property="og:url" content="{PAGE_URL}">
  <meta property="og:image" content="{PAGE_URL}images/frames-question-0.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:creator" content="@natabr75">
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <div class="frame">
    <nav class="topbar" aria-label="Back to the site">
      <a href="https://www.nathanabramoff.dev/">← Nathan Abramoff</a>
      <span class="sep" aria-hidden="true">///</span>
      <a href="https://www.nathanabramoff.dev/projects/">Projects</a>
    </nav>
    <main id="main" class="main">
      <article class="post">
        <header class="post-head">
          <p class="post-meta"><span>Project</span><span class="sep" aria-hidden="true">///</span><time datetime="{date.isoformat()}">{date_words}</time>{status_markup}</p>
          <h1 class="post-title">{html.escape(title)}</h1>
          <p class="post-summary">{html.escape(summary)}</p>
        </header>
        <div class="prose">
{content}
        </div>
        <footer class="post-foot">
          <a href="https://www.nathanabramoff.dev/projects/">← All projects</a>
        </footer>
      </article>
    </main>
    <footer class="footer">
      <p class="footer-links"><a href="https://www.nathanabramoff.dev/">nathanabramoff.dev</a><span class="sep" aria-hidden="true">///</span><a href="{REPO_URL}">GitHub</a></p>
      <p class="footer-license">This work is licensed under <a rel="license" href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0 <img src="https://mirrors.creativecommons.org/presskit/icons/cc.svg" alt=""><img src="https://mirrors.creativecommons.org/presskit/icons/by.svg" alt=""><img src="https://mirrors.creativecommons.org/presskit/icons/sa.svg" alt=""></a></p>
    </footer>
  </div>
</body>
</html>
'''
(HERE / 'index.html').write_text(page)
print(f'index.html written: {len(page):,} bytes, {content.count("<h2")} sections, {content.count("<table>")} tables')
