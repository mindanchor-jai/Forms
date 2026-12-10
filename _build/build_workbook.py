"""Builds one Weekly Workbook page from its content file.

  python3 _build/build_workbook.py T07/E01/workbook.json        -> T07/E01/workbook/index.html
  python3 _build/build_workbook.py T07/E01/workbook.json --preview DIR   (self-contained copy for a preview)

The content file is DL-01's approved output (Prompt Library). The page design lives only here and in
assets/workbook.css and assets/workbook.js, so changing the template changes every Workbook.
Sections follow DL-01: Moment, pattern, Observe, Examine, one thing to watch for, Mirror question, reflection and optional submission."""
import json, sys, os, html, shutil

E = lambda s: html.escape(str(s), quote=True)
SITE = "/"          # shared shell lives at mindanchors.com/assets/
FORMS = "/Forms/"   # this repository is served at mindanchors.com/Forms/

def textarea(qid, label, help_="", ph="", rows=4):
    h = f'<span class="help">{E(help_)}</span>' if help_ else ""
    return (f'<div class="field"><label for="{qid}">{E(label)}</label>{h}'
            f'<textarea id="{qid}" data-q="{qid}" data-label="{E(label)}" rows="{rows}" placeholder="{E(ph)}"></textarea></div>')

def choice(qid, label, options, help_=""):
    h = f'<span class="help">{E(help_)}</span>' if help_ else ""
    opts = "".join(f'<label><input type="radio" name="{qid}" value="{E(o)}">{E(o)}</label>' for o in options)
    return (f'<div class="field"><span class="lab" id="{qid}-l">{E(label)}</span>{h}'
            f'<div class="choices" role="radiogroup" aria-labelledby="{qid}-l" data-q="{qid}" data-type="choice" data-label="{E(label)}">{opts}</div></div>')

def build(c, prefix_site=SITE, prefix_forms=FORMS):
    wid = f'{c["topic_code"]}-E{int(c["episode"]):02d}'
    steps = [("s-moment","The Moment"),("s-pattern","The pattern"),("s-observe","Observe"),("s-examine","Examine"),
             ("s-watch","Watch for"),("s-mirror","Mirror"),("s-reflect","Your reflection")]
    steps_html = "".join(f'<li><a href="#{a}"><i>{i+1}</i>{t}</a></li>' for i,(a,t) in enumerate(steps))
    m, p, ex, w = c["moment"], c["pattern"], c["examine"], c["watch"]
    observe = "".join(
        choice(f'o{i+1}', q["q"], q["options"], q.get("help","")) if q.get("type") == "choice"
        else textarea(f'o{i+1}', q["q"], q.get("help",""), q.get("placeholder",""))
        for i, q in enumerate(c["observe"]))
    rows = int(ex.get("rows", 2))
    col = lambda side, lab, desc: (f'<div class="col"><h3>{E(lab)}</h3><p>{E(desc)}</p>' +
        "".join(f'<textarea data-q="x{side}{r+1}" data-label="{E(lab)} ({r+1})" rows="2" aria-label="{E(lab)}, line {r+1}"></textarea>' for r in range(rows)) + '</div>')
    mark = (f'<div class="mark"><img src="{E(c["topic_mark"])}" alt="{E(c["topic_name"])} mark"></div>'
            if c.get("topic_mark") else f'<div class="mark"><img src="{prefix_site}assets/emblem.svg" alt=""></div>')
    sample = '<p class="wb-note"><b>Sample content.</b> This page shows the Workbook template with sample text; the real Workbook for this Episode is written when T07 restarts.</p>' if c.get("sample") else ""
    ep_link = f'<a href="{E(c["episode_url"])}">Read the Episode</a>' if c.get("episode_url") else "the Episode"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Workbook · {E(c["title"])} · Mind Anchor</title>
<meta name="description" content="Weekly Workbook for {E(c["topic_name"])}, Episode {int(c["episode"])}: work through the Episode in your own situation. Free; 15 to 25 minutes; nothing is sent unless you choose.">
<meta property="og:title" content="Workbook · {E(c["title"])}">
<meta property="og:image" content="https://mindanchors.com/assets/home/share.jpg">
<script>document.documentElement.classList.add('js')</script>
<link rel="stylesheet" href="{prefix_site}assets/ma.css">
<link rel="stylesheet" href="{prefix_forms}assets/workbook.css">
<link rel="icon" href="{prefix_site}assets/emblem.svg">
</head>
<body>
<div id="ma-header"></div>
<header class="wb-cover"><div class="in"><div>
  <span class="eyebrow">Weekly Workbook · {E(c["topic_code"])} · Episode {int(c["episode"])}</span>
  <h1>{E(c["title"])}</h1>
  <p>{E(c["topic_name"])}. Work through this week's Episode in your own situation.</p>
  <div class="wb-facts"><span>{E(c.get("minutes","15–25"))} minutes</span><span>Free</span><span>Saved on this device as you write</span><span>Nothing is sent unless you choose</span></div>
</div>{mark}</div></header>
<nav class="wb-steps" aria-label="Workbook sections"><ol>{steps_html}</ol></nav>

<main class="wb" data-workbook="{wid}" data-submit="{E(c.get("submit_url",""))}">
{sample}
<section class="wb-sec" id="s-moment">
  <span class="eyebrow">1 · The Moment</span>
  <h2>Start where it happens</h2>
  <p class="moment">“{E(m["text"])}”</p>
  {textarea("moment", m["prompt"], m.get("help",""), m.get("placeholder",""), 4)}
</section>

<section class="wb-sec" id="s-pattern">
  <span class="eyebrow">2 · The pattern</span>
  <div class="pattern"><div>
    <h2>{E(p["name"])}</h2>
    {f'<p class="known">Known in research as {E(p["known_as"])}.</p>' if p.get("known_as") else ""}
    <p class="lead">{E(p["body"])}</p>
    <p style="font-size:15px">{ep_link}</p>
  </div>
  <div class="dist"><div><b>{E(p["a"])}</b><span>{E(p["a_desc"])}</span></div><div class="vs">or</div><div><b>{E(p["b"])}</b><span>{E(p["b_desc"])}</span></div></div></div>
</section>

<section class="wb-sec" id="s-observe">
  <span class="eyebrow">3 · Observe</span>
  <h2>Find it in your own recent life</h2>
  <p class="lead">{E(c.get("observe_intro","Answer from what actually happened, not what should have. Any answer, including “I’m not sure”, is a valid observation."))}</p>
  {observe}
</section>

<section class="wb-sec" id="s-examine">
  <span class="eyebrow">4 · Examine</span>
  <h2>{E(ex["title"])}</h2>
  <p class="lead">{E(ex["instructions"])}</p>
  <div class="split">{col("a", ex["a_label"], ex["a_desc"])}{col("b", ex["b_label"], ex["b_desc"])}</div>
  {textarea("examine_after", ex["after_q"], ex.get("after_help",""), "", 3)}
</section>

<section class="wb-sec" id="s-watch">
  <span class="eyebrow">5 · One thing to watch for</span>
  <h2>This week, look for one thing</h2>
  <div class="watch"><p>{E(w["text"])}</p>{textarea("watch", w.get("prompt","Where and when will you look for it?"), "", "", 2)}</div>
</section>

<section class="wb-sec" id="s-mirror">
  <span class="eyebrow">6 · The Mirror question</span>
  <p class="mirror q">{E(c["mirror"])}</p>
  {textarea("mirror", "Your answer", "Write as much or as little as is true for you.", "", 4)}
</section>

<section class="wb-sec" id="s-reflect">
  <span class="eyebrow">7 · Your reflection</span>
  <h2>What you wrote, in one place</h2>
  <p class="lead">This is yours. Keep it if it helps you remember what you saw.</p>
  <div class="summary"><h3>{E(c["title"])}</h3><dl id="wb-summary"></dl></div>
  <div class="acts"><button class="btn solid" id="wb-pdf" type="button">Save as PDF</button><button class="btn" id="wb-copy" type="button">Copy my reflection</button><span class="saved" id="wb-saved" aria-live="polite"></span></div>

  <form class="sub" id="wb-submit" novalidate><div aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden"><label>Leave this empty<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
    <h3>Send it to Mind Anchor (optional)</h3>
    <p>You do not need to send anything. If you do, the founder reads it. It is never treated as a request for paid help.</p>
    <label class="consent"><input type="checkbox" name="reply"> <span>I would like a reply by email.</span></label>
    <div class="who grid" hidden>
      <div class="field"><label for="wb-name">Your name</label><input type="text" id="wb-name" name="name" autocomplete="name"></div>
      <div class="field"><label for="wb-email">Your email</label><input type="email" id="wb-email" name="email" autocomplete="email"></div>
    </div>
    <label class="consent"><input type="checkbox" name="consent_read"> <span><b>Mind Anchor may read what I send</b> and, if I asked, reply to me. (Needed to send.)</span></label>
    <label class="consent"><input type="checkbox" name="consent_anon"> <span><b>Mind Anchor may use it, anonymised, in its research or content.</b> Optional. Anything that could identify me or anyone I mention is removed first. Saying no changes nothing else.</span></label>
    <div class="acts"><button class="btn gold" type="submit">Send my reflection</button></div>
    <p class="status" aria-live="polite"></p>
    <p class="scope">Mind Anchor works with patterns of thinking, behaviour, relationships, judgment and systems. This Workbook is a tool for reflection, not a test, a diagnosis or therapy. How your answers are handled: <a href="/privacy/">Privacy notice</a>.</p>
    <p class="help-urgent">If you are in crisis or thinking of harming yourself, please contact local emergency services now (112 in India) or a crisis line such as Tele-MANAS, 14416.</p>
  </form>
  <button class="clear" id="wb-clear" type="button">Clear my answers from this device</button>
</section>
</main>
<div id="ma-footer"></div>
<script src="{prefix_site}assets/ma.js"></script>
<script src="{prefix_forms}assets/workbook.js"></script>
</body>
</html>
"""

if __name__ == "__main__":
    src = sys.argv[1]
    c = json.load(open(src, encoding="utf-8"))
    if "--preview" in sys.argv:
        out = sys.argv[sys.argv.index("--preview") + 1]
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(build(c, "", ""))
        print("preview ->", out)
    else:
        os.makedirs(os.path.join(os.path.dirname(src), "workbook"), exist_ok=True)
        dst = os.path.join(os.path.dirname(src), "workbook", "index.html")
        open(dst, "w", encoding="utf-8").write(build(c))
        print("built ->", dst)
