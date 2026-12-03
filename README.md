# Testing new AI models on the Spacewalk-18 benchmark

A write-up: rerunning Brown University's Spacewalk-18 video benchmark on six newer models from
Anthropic, OpenAI and Google. Live at https://nabramoff.github.io/spacewalk-18/ and listed on
https://www.nathanabramoff.dev/projects/.

It is one static page: `index.html` (the write-up), `style.css` (the look, the same as the main
site's project pages), `images/` (the figure), `favicon.svg`. No scripts on the page.
`.nojekyll` tells GitHub Pages to serve the files as they are.

The text lives in `writeup.md`; `build.py` wraps it in the page and writes `index.html`
(`python3 build.py`, needs the Python `markdown` package). Edit the markdown, run the script,
commit both files, push to `main`; GitHub Pages republishes within a minute or two. A small fix
can also go straight into `index.html`, but then make the same change in `writeup.md` or the
next build will undo it.

The benchmark is from Zitian Tang, Rohan Myer Krishnan, Zhiqiu Yu and Chen Sun, "Spacewalk-18: A
Benchmark for Multimodal and Long-form Procedural Video Understanding in Novel Domains," WACV
2026 (https://arxiv.org/abs/2311.18773; code and questions at
https://github.com/brown-palm/Spacewalk-18-benchmark, MIT). This is an independent rerun, not
affiliated with or reviewed by the authors.

The write-up is published under CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/).
