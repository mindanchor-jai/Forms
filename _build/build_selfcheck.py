"""Builds one Self-check page from its content file (DL-02's approved output).

  python3 _build/build_selfcheck.py T07/E01/selfcheck.json            -> T07/E01/self-check/index.html
  python3 _build/build_selfcheck.py T07/E01/selfcheck.json --preview DIR

The design lives here and in assets/selfcheck.css and assets/selfcheck.js (cover styles shared with the Workbook)."""
import json, sys, os, html
E = lambda s: html.escape(str(s), quote=True)

def build(c, ps="/", pf="/Forms/"):
    sid = f'{c["topic_code"]}-E{int(c["episode"]):02d}'
    data = {"id": sid, "statements": c["statements"], "scale": c["scale"], "bands": c["bands"], "submit_url": c.get("submit_url", "")}
    assert len(c["statements"]) == 5 and len(c["bands"]) == 3 and len(c["scale"]) == 4
    mark = (f'<div class="mark"><img src="{E(c["topic_mark"])}" alt="{E(c["topic_name"])} mark"></div>' if c.get("topic_mark")
            else f'<div class="mark"><img src="{ps}assets/emblem.svg" alt=""></div>')
    sample = ('<p class="wb-note" style="margin-bottom:24px"><b>Sample content.</b> This page shows the Self-check template with sample text; '
              'the real Self-check for this Episode is written when T07 restarts.</p>') if c.get("sample") else ""
    scale = "".join(f'<button type="button">{E(s)}</button>' for s in c["scale"])
    names = "".join(f"<span>{E(b['name'])}</span>" for b in c["bands"])
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Self-check · {E(c["title"])} · Mind Anchor</title>
<meta name="description" content="Two minutes, five statements: how strongly does this week's pattern run in your own decisions? Free and anonymous. A reflection aid, not a test.">
<meta property="og:title" content="Self-check · {E(c["title"])}">
<meta property="og:image" content="https://mindanchors.com/assets/home/share.jpg">
<script>document.documentElement.classList.add('js')</script>
<link rel="stylesheet" href="{ps}assets/ma.css">
<link rel="stylesheet" href="{pf}assets/workbook.css">
<link rel="stylesheet" href="{pf}assets/selfcheck.css">
<link rel="icon" href="{ps}assets/emblem.svg">
</head>
<body>
<div id="ma-header"></div>
<header class="wb-cover"><div class="in"><div>
  <span class="eyebrow">Self-check · {E(c["topic_code"])} · Episode {int(c["episode"])}</span>
  <h1>{E(c.get("question","How strongly does this pattern run in your decisions?"))}</h1>
  <p>{E(c["topic_name"])}: {E(c["title"])}.</p>
  <div class="wb-facts"><span>Five statements</span><span>About two minutes</span><span>No name needed</span><span>Free</span></div>
</div>{mark}</div></header>

<main class="sc-wrap">
{sample}
<div class="sc-card">
  <div id="sc-q">
    <div class="sc-top"><span>Think of the last few weeks</span><span id="sc-count">1 of 5</span></div>
    <div class="sc-bar"><i id="sc-bar"></i></div>
    <p class="sc-stmt" id="sc-stmt" tabindex="-1" aria-live="polite">{E(c["statements"][0]["text"])}</p>
    <div class="sc-scale" role="group" aria-label="How often">{scale}</div>
    <button class="sc-back" id="sc-back" type="button">← Previous statement</button>
    <noscript><p style="margin-top:16px">The Self-check needs JavaScript switched on in your browser.</p></noscript>
  </div>
  <div class="sc-res" id="sc-r" aria-live="polite">
    <div class="sc-top"><span>Your reading</span></div>
    <p class="band" tabindex="-1"></p>
    <div class="sc-gauge"><span></span><span></span><span></span></div>
    <div class="sc-gauge-l">{names}</div>
    <p class="reading"></p>
    <div class="sc-obs"><small>One thing to observe this week</small><p></p></div>
    <div class="sc-acts"><a class="btn gold next" href="#"></a><button class="btn" id="sc-print" type="button">Save as PDF</button><button class="btn" id="sc-again" type="button">Start again</button></div>
    <p class="sc-disc">This is a reflection aid, not a test or a diagnosis, and it is not scientifically validated. It describes where to look, not who you are.</p>
  </div>
</div>

<div class="sc-mine" id="sc-wrapmine" hidden>
  <h3>Your answers</h3>
  <ol id="sc-mine"></ol>
  <div class="sc-totals"><p>Mind Anchor keeps anonymous totals to learn how common a pattern is. If you are willing, add your five answers to them: numbers only, with no name, email or device details. This is optional.</p>
  <button class="btn" id="sc-tbtn" type="button">Add my answers anonymously</button> <span id="sc-tstatus" aria-live="polite"></span></div>
</div>

<div class="sc-about">
  <h3>About this Self-check</h3>
  <p>Mind Anchor works with patterns of thinking, behaviour, relationships, judgment and systems. Nothing on this page is stored unless you choose to add your answers to the anonymous totals. <a href="/privacy/">Privacy notice</a>.</p>
  <p>If you are in crisis or thinking of harming yourself, please contact local emergency services now (112 in India) or a crisis line such as Tele-MANAS, 14416.</p>
</div>
</main>
<div id="ma-footer"></div>
<script type="application/json" id="sc-data">{blob}</script>
<script src="{ps}assets/ma.js"></script>
<script src="{pf}assets/selfcheck.js"></script>
</body>
</html>
"""

if __name__ == "__main__":
    src = sys.argv[1]; c = json.load(open(src, encoding="utf-8"))
    if "--preview" in sys.argv:
        out = sys.argv[sys.argv.index("--preview") + 1]; os.makedirs(out, exist_ok=True)
        open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(build(c, "", "")); print("preview ->", out)
    else:
        d = os.path.join(os.path.dirname(src), "self-check"); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(build(c)); print("built ->", d + "/index.html")
