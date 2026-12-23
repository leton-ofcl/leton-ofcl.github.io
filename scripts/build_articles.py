#!/usr/bin/env python3
from pathlib import Path
from html import escape
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "article-md"
OUTPUT = ROOT / "article"
LANGS = ("en", "ja")

TEXT = {
    "en": {
        "site": "Letonism",
        "back": "All articles",
        "other": "日本語",
        "footer": "Official website of Letonism"
    },
    "ja": {
        "site": "レトン教",
        "back": "記事一覧へ戻る",
        "other": "English",
        "footer": "レトン教公式ウェブサイト"
    }
}

def inline(text):
    text = escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2">\1</a>',
        text
    )
    return text

def markdown_to_html(source):
    out = []
    paragraph = []
    in_list = False
    in_quote = False

    def flush():
        if paragraph:
            out.append("<p>" + inline(" ".join(paragraph)) + "</p>")
            paragraph.clear()

    def close_list():
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    def close_quote():
        nonlocal in_quote
        if in_quote:
            out.append("</blockquote>")
            in_quote = False

    for line in source.splitlines():
        s = line.strip()

        if not s:
            flush()
            close_list()
            close_quote()

        elif s.startswith("# "):
            flush()
            close_list()
            close_quote()
            out.append("<h1>" + inline(s[2:]) + "</h1>")

        elif s.startswith("## "):
            flush()
            close_list()
            close_quote()
            out.append("<h2>" + inline(s[3:]) + "</h2>")

        elif s.startswith("### "):
            flush()
            close_list()
            close_quote()
            out.append("<h3>" + inline(s[4:]) + "</h3>")

        elif s.startswith(">"):
            flush()
            close_list()
            if not in_quote:
                out.append("<blockquote>")
                in_quote = True
            out.append("<p>" + inline(s[1:].strip()) + "</p>")

        elif re.match(r"[-*] ", s):
            flush()
            close_quote()
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append("<li>" + inline(s[2:]) + "</li>")

        else:
            close_list()
            close_quote()
            paragraph.append(s)

    flush()
    close_list()
    close_quote()

    return "\n".join(out)

def article_page(lang, article_id, title, body, has_translation):
    t = TEXT[lang]
    other = "ja" if lang == "en" else "en"

    switch = (
        f'<a href="../{other}/{article_id}.html">{t["other"]}</a>'
        if has_translation else ""
    )

    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | {t["site"]}</title>
<link rel="icon" href="https://taichi1129.github.io/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Libre+Baskerville:wght@400;700&family=Source+Sans+3:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root {{
  --navy:#10243b;
  --gold:#b69a61;
  --paper:#f7f6f1;
  --ink:#202a34;
  --muted:#687481;
}}
* {{ box-sizing:border-box; }}
body {{
  margin:0;
  background:var(--paper);
  color:var(--ink);
  font:17px/1.8 "Source Sans 3",sans-serif;
}}
header,footer {{ background:var(--navy); color:#fff; }}
header {{ border-bottom:4px solid var(--gold); }}
.wrap {{
  width:min(850px,calc(100% - 40px));
  margin:auto;
}}
.top {{
  padding:20px 0;
  display:flex;
  justify-content:space-between;
  gap:16px;
  align-items:center;
}}
a {{ color:#8a6d35; }}
.brand {{
  font:700 1.1rem "Libre Baskerville",serif;
  color:#fff;
  text-decoration:none;
}}
.top a:not(.brand) {{ color:#f2ead8; }}
main {{ padding:58px 0 76px; }}
.meta {{ color:var(--muted); font-size:.9rem; }}
h1,h2,h3 {{
  font-family:"Libre Baskerville",serif;
  line-height:1.45;
  color:var(--navy);
}}
h1 {{
  font-size:clamp(2rem,5vw,3rem);
  margin:.4em 0 1em;
}}
h2 {{ margin-top:2em; font-size:1.55rem; }}
article {{
  background:#fff;
  padding:clamp(24px,5vw,54px);
  border-top:3px solid var(--gold);
  box-shadow:0 8px 26px #10243b0d;
}}
blockquote {{
  border-left:3px solid var(--gold);
  margin:1.5em 0;
  padding:.2em 1.2em;
  color:var(--muted);
}}
footer {{ padding:24px 0; font-size:.9rem; }}
footer a {{ color:#f2ead8; }}
@media(max-width:600px) {{
  .top {{
    align-items:flex-start;
    flex-direction:column;
  }}
}}
</style>
</head>
<body>
<header>
<div class="wrap top">
<a class="brand" href="../../index.html">{t["site"].upper()}</a>
<div>
<a href="../index.html?lang={lang}">{t["back"]}</a>
{(" · " + switch) if switch else ""}
</div>
</div>
</header>
<main class="wrap">
<div class="meta">#{article_id}</div>
<article>{body}</article>
</main>
<footer>
<div class="wrap">
{t["footer"]} · <a href="../../index.html">{t["site"]}</a>
</div>
</footer>
</body>
</html>'''

def main():
    records = {lang: [] for lang in LANGS}

    for lang in LANGS:
        folder = SOURCE / lang

        if not folder.exists():
            continue

        for md in sorted(folder.glob("*.md")):
            article_id = md.stem

            if not re.fullmatch(r"\d{3}", article_id):
                raise ValueError(
                    f"Article filename must be a three-digit ID: {md}"
                )

            raw = md.read_text(encoding="utf-8")

            match = re.search(r"(?m)^#\s+(.+?)\s*$", raw)

            if not match:
                raise ValueError(f"Missing first-level title in {md}")

            title = match.group(1).strip()

            records[lang].append({
                "id": article_id,
                "title": title
            })

            (OUTPUT / lang).mkdir(
                parents=True,
                exist_ok=True
            )

            counterpart = (
                SOURCE
                / ("ja" if lang == "en" else "en")
                / f"{article_id}.md"
            )

            body = markdown_to_html(raw)

            (OUTPUT / lang / f"{article_id}.html").write_text(
                article_page(
                    lang,
                    article_id,
                    title,
                    body,
                    counterpart.exists()
                ),
                encoding="utf-8"
            )

    cards = []

    for lang in LANGS:
        for item in sorted(
            records[lang],
            key=lambda x: x["id"]
        ):
            cards.append(
                f'<li data-lang="{lang}">'
                f'<a href="{lang}/{item["id"]}.html">'
                f'<span class="number">#{item["id"]}</span> '
                f'{escape(item["title"])}</a></li>'
            )

    card_html = "\n".join(cards)

    index = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Article Archive | Letonism</title>
<link rel="icon" href="https://taichi1129.github.io/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Libre+Baskerville:wght@400;700&family=Source+Sans+3:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root {{
  --navy:#10243b;
  --gold:#b69a61;
  --paper:#f7f6f1;
  --ink:#202a34;
}}
* {{ box-sizing:border-box; }}
body {{
  margin:0;
  background:var(--paper);
  color:var(--ink);
  font:17px/1.7 "Source Sans 3",sans-serif;
}}
header,footer {{ background:var(--navy); color:white; }}
header {{ border-bottom:4px solid var(--gold); }}
.wrap {{
  width:min(850px,calc(100% - 40px));
  margin:auto;
}}
.top {{
  padding:20px 0;
  display:flex;
  justify-content:space-between;
  gap:16px;
  align-items:center;
}}
.brand {{
  font:700 1.1rem "Libre Baskerville",serif;
  color:white;
  text-decoration:none;
}}
a {{ color:#8a6d35; }}
.top a:not(.brand),.lang a {{ color:#f2ead8; }}
main {{ padding:60px 0 80px; }}
h1 {{
  font:700 clamp(2rem,5vw,3rem)/1.4 "Libre Baskerville",serif;
  color:var(--navy);
}}
ul {{ list-style:none; padding:0; }}
li {{
  background:white;
  border-top:2px solid var(--gold);
  margin:14px 0;
  padding:18px 22px;
}}
li a {{
  text-decoration:none;
  font-weight:600;
}}
li a:hover {{ text-decoration:underline; }}
.number {{
  color:#7b8490;
  font-size:.88rem;
  margin-right:10px;
}}
footer {{ padding:24px 0; font-size:.9rem; }}
@media(max-width:600px) {{
  .top {{
    align-items:flex-start;
    flex-direction:column;
  }}
}}
</style>
</head>
<body>
<header>
<div class="wrap top">
<a class="brand" href="../index.html">LETONISM</a>
<div>
<a href="../index.html" id="home">Home</a> ·
<span class="lang">
<a href="?lang=en">EN</a> /
<a href="?lang=ja">日本語</a>
</span>
</div>
</div>
</header>
<main class="wrap">
<h1 id="heading">Article Archive</h1>
<p id="intro">Articles published by the Letonist community.</p>
<ul id="articles">{card_html}</ul>
<p id="empty" hidden></p>
</main>
<footer>
<div class="wrap" id="foot">Official website of Letonism</div>
</footer>
<script>
const lang = new URLSearchParams(location.search).get("lang") === "ja" ? "ja" : "en";
document.documentElement.lang = lang;
const ja = lang === "ja";

document.getElementById("heading").textContent =
  ja ? "記事一覧" : "Article Archive";

document.getElementById("intro").textContent =
  ja ? "レトン教に関する記事。" :
  "Articles published by the Letonist community.";

document.getElementById("home").textContent =
  ja ? "トップページ" : "Home";

document.getElementById("foot").textContent =
  ja ? "レトン教公式ウェブサイト" :
  "Official website of Letonism";

document.querySelectorAll("#articles li").forEach(el => {
  el.hidden = el.dataset.lang !== lang;
});

if (![...document.querySelectorAll("#articles li")].some(el => !el.hidden)) {
  const e = document.getElementById("empty");
  e.hidden = false;
  e.textContent = ja
    ? "この言語の記事はまだ公開されていません。"
    : "No articles have been published in this language yet.";
}
</script>
</body>
</html>'''

    (OUTPUT / "index.html").write_text(
        index,
        encoding="utf-8"
    )

if __name__ == "__main__":
    main()
