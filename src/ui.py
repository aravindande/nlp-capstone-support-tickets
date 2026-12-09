"""Styling for the Streamlit app: CSS (with animations) and small HTML builders. No model logic here.

All animations are pure CSS, so they work inside Streamlit without JavaScript, and they are switched off
for users who ask their system for reduced motion.
"""

from __future__ import annotations

from html import escape

QUEUE_STYLE = {
    #           colour     icon  description
    "billing":  ("#6366F1", "💳", "Payments, checkout, subscriptions, promotions"),
    "delivery": ("#06B6D4", "🚚", "Shipping, order tracking, order issues"),
    "returns":  ("#10B981", "↩️", "Returns and refunds"),
    "product":  ("#F59E0B", "📦", "Product quality, product issues, stock"),
    "account":  ("#EC4899", "👤", "Login, account settings, technical issues"),
    "other":    ("#8B5CF6", "✨", "Gift messages, personalisation, delivery instructions"),
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --ink: #17142E; --muted: #6B6889; --line: rgba(99,102,241,.14);
  --brand: #6366F1; --brand2: #06B6D4; --brand3: #EC4899;
  --glass: rgba(255,255,255,.72);
  --ease: cubic-bezier(.22,1,.36,1);
}
html, body, [class*="css"], .stApp, .stMarkdown, button, textarea, input {
  font-family: 'Plus Jakarta Sans', system-ui, sans-serif !important;}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {visibility: hidden;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {padding-top: 1.4rem; max-width: 1180px;}

/* ---------- animated page background ---------- */
.stApp {background: #F6F6FC;}
.stApp:before, .stApp:after {content: ""; position: fixed; z-index: 0; border-radius: 50%; filter: blur(90px);
  opacity: .45; pointer-events: none; animation: drift 18s ease-in-out infinite alternate;}
.stApp:before {width: 520px; height: 520px; background: #C7D2FE; top: -160px; left: -140px;}
.stApp:after {width: 460px; height: 460px; background: #A5F3FC; bottom: -160px; right: -120px; animation-delay: -9s;}
[data-testid="stAppViewContainer"] > .main, .block-container {position: relative; z-index: 1;}
@keyframes drift {0% {transform: translate(0,0) scale(1);} 100% {transform: translate(80px,60px) scale(1.15);}}

/* ---------- keyframes ---------- */
@keyframes fadeUp {from {opacity: 0; transform: translateY(18px);} to {opacity: 1; transform: none;}}
@keyframes pop {0% {opacity: 0; transform: scale(.6);} 70% {transform: scale(1.08);} 100% {opacity: 1; transform: scale(1);}}
@keyframes grow {from {transform: scaleX(0);} to {transform: scaleX(1);}}
@keyframes gradientShift {0% {background-position: 0% 50%;} 50% {background-position: 100% 50%;} 100% {background-position: 0% 50%;}}
@keyframes float {0%,100% {transform: translateY(0) rotate(0);} 50% {transform: translateY(-14px) rotate(6deg);}}
@keyframes shine {from {transform: translateX(-120%) skewX(-20deg);} to {transform: translateX(220%) skewX(-20deg);}}
@keyframes pulseRing {0% {box-shadow: 0 0 0 0 rgba(239,68,68,.45);} 100% {box-shadow: 0 0 0 16px rgba(239,68,68,0);}}
@keyframes blink {0%,100% {opacity: 1;} 50% {opacity: .25;}}
@keyframes travel {from {left: 0%;} to {left: 100%;}}
@keyframes textShimmer {to {background-position: 200% center;}}
@keyframes wave {0%,100% {transform: rotate(0);} 20% {transform: rotate(14deg);} 40% {transform: rotate(-8deg);} 60% {transform: rotate(10deg);}}

.reveal {opacity: 0; animation: fadeUp .7s var(--ease) forwards;}

/* ---------- hero ---------- */
.hero {position: relative; overflow: hidden; border-radius: 26px; padding: 38px 40px 34px; color: #fff;
  background: linear-gradient(120deg, #1E1B4B, #4338CA, #6366F1, #0891B2, #4338CA);
  background-size: 300% 300%; animation: gradientShift 14s ease infinite, fadeUp .8s var(--ease);
  box-shadow: 0 24px 60px -24px rgba(67,56,202,.65); margin-bottom: 22px;}
.hero:before {content: ""; position: absolute; inset: 0; opacity: .18;
  background-image: linear-gradient(rgba(255,255,255,.35) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(255,255,255,.35) 1px, transparent 1px);
  background-size: 34px 34px; mask-image: radial-gradient(ellipse at 80% 20%, #000 10%, transparent 65%);
  -webkit-mask-image: radial-gradient(ellipse at 80% 20%, #000 10%, transparent 65%);}
.orb {position: absolute; border-radius: 50%; filter: blur(2px); animation: float 7s ease-in-out infinite;}
.orb.o1 {width: 160px; height: 160px; right: 6%; top: -40px; background: radial-gradient(circle at 30% 30%, rgba(255,255,255,.45), rgba(255,255,255,.04));}
.orb.o2 {width: 90px; height: 90px; right: 24%; bottom: -30px; animation-delay: -2s; background: radial-gradient(circle at 30% 30%, rgba(165,243,252,.6), rgba(165,243,252,.05));}
.orb.o3 {width: 46px; height: 46px; right: 15%; top: 45%; animation-delay: -4s; background: radial-gradient(circle at 30% 30%, rgba(244,114,182,.7), rgba(244,114,182,.05));}
.hero .badge {display: inline-flex; align-items: center; gap: 8px; font-size: .78rem; font-weight: 600;
  background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.28); padding: 5px 12px;
  border-radius: 999px; backdrop-filter: blur(6px); margin-bottom: 14px;}
.hero .dot {width: 8px; height: 8px; border-radius: 50%; background: #4ADE80; box-shadow: 0 0 10px #4ADE80; animation: blink 1.6s infinite;}
.hero h1 {color: #fff; font-size: 2.6rem; line-height: 1.1; margin: 0 0 10px; padding: 0; font-weight: 800; letter-spacing: -.03em; position: relative;}
.hero h1 .grad {background: linear-gradient(90deg, #fff, #A5F3FC, #F9A8D4, #fff); background-size: 200% auto;
  -webkit-background-clip: text; background-clip: text; color: transparent; animation: textShimmer 5s linear infinite;}
.hero h1 .wave {display: inline-block; animation: wave 2.4s ease-in-out infinite; transform-origin: 70% 70%;}
.hero .subtitle {position: relative; font-size: 1.3rem; font-weight: 700; color: #E0F2FE; margin: -4px 0 12px;
  letter-spacing: -.01em; opacity: 0; animation: fadeUp .8s var(--ease) .2s forwards;}
.hero p {margin: 0; opacity: .92; font-size: 1.05rem; max-width: 640px; position: relative; line-height: 1.55;}
.hero .tags {margin-top: 18px; display: flex; gap: 8px; flex-wrap: wrap; position: relative;}
.hero .tag {background: rgba(255,255,255,.12); border: 1px solid rgba(255,255,255,.24); padding: 6px 13px;
  border-radius: 999px; font-size: .8rem; font-weight: 500; backdrop-filter: blur(6px);
  opacity: 0; animation: pop .55s var(--ease) forwards; transition: background .25s, transform .25s;}
.hero .tag:hover {background: rgba(255,255,255,.25); transform: translateY(-2px);}

/* ---------- KPI cards ---------- */
.kpis {display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 4px 0 22px;}
.kpi {position: relative; background: var(--glass); backdrop-filter: blur(12px); border: 1px solid var(--line);
  border-radius: 20px; padding: 18px 20px; overflow: hidden; opacity: 0; animation: fadeUp .7s var(--ease) forwards;
  transition: transform .35s var(--ease), box-shadow .35s var(--ease);}
.kpi:before {content: ""; position: absolute; left: 0; top: 0; height: 3px; width: 100%;
  background: linear-gradient(90deg, var(--brand), var(--brand2), var(--brand3)); transform-origin: left;
  animation: grow 1.2s var(--ease) .3s both;}
.kpi:hover {transform: translateY(-6px); box-shadow: 0 20px 40px -22px rgba(67,56,202,.5);}
.kpi .v {font-size: 2rem; font-weight: 800; line-height: 1.1; letter-spacing: -.02em;
  background: linear-gradient(135deg, #312E81, #6366F1 60%, #0891B2); -webkit-background-clip: text;
  background-clip: text; color: transparent;}
.kpi .l {font-size: .82rem; color: var(--muted); margin-top: 4px; font-weight: 500;}
.kpi .s {font-size: .72rem; font-weight: 700; margin-top: 10px; display: inline-block; padding: 3px 9px; border-radius: 999px;}
.ok {background: #DCFCE7; color: #166534;} .no {background: #FEE2E2; color: #991B1B;}

/* ---------- generic card ---------- */
.card {position: relative; background: var(--glass); backdrop-filter: blur(14px); border: 1px solid var(--line);
  border-radius: 22px; padding: 22px 24px; height: 100%; overflow: hidden;
  box-shadow: 0 10px 30px -18px rgba(23,20,46,.25); opacity: 0; animation: fadeUp .7s var(--ease) forwards;
  transition: transform .35s var(--ease), box-shadow .35s var(--ease);}
.card:hover {transform: translateY(-4px); box-shadow: 0 24px 50px -26px rgba(67,56,202,.45);}
.card h4 {margin: 0 0 14px; padding: 0; font-size: .74rem; text-transform: uppercase; letter-spacing: .12em;
  color: var(--muted); font-weight: 700;}

/* ---------- result ---------- */
.result {background: linear-gradient(160deg, color-mix(in srgb, var(--qc) 10%, white), rgba(255,255,255,.8) 55%);}
.result:after {content: ""; position: absolute; width: 220px; height: 220px; right: -70px; top: -70px; border-radius: 50%;
  background: radial-gradient(circle, color-mix(in srgb, var(--qc) 30%, transparent), transparent 70%);}
.qname {display: flex; align-items: center; gap: 16px; position: relative; z-index: 1;}
.qicon {width: 64px; height: 64px; border-radius: 18px; display: grid; place-items: center; font-size: 2rem;
  background: #fff; box-shadow: 0 10px 24px -10px var(--qc), inset 0 0 0 2px color-mix(in srgb, var(--qc) 25%, white);
  opacity: 0; animation: pop .7s var(--ease) .25s forwards;}
.qtitle {font-size: 2.3rem; font-weight: 800; color: var(--qc); text-transform: capitalize; line-height: 1; letter-spacing: -.03em;}
.qdesc {font-size: .88rem; color: var(--muted); margin-top: 6px;}
.conf {margin-top: 16px; font-size: .84rem; color: var(--muted); position: relative; z-index: 1;}
.conf b {color: var(--ink);}
.track {height: 10px; background: rgba(99,102,241,.1); border-radius: 999px; overflow: hidden; margin-top: 7px;}
.track i {display: block; height: 100%; border-radius: 999px; position: relative; overflow: hidden;
  background: linear-gradient(90deg, color-mix(in srgb, var(--qc) 70%, white), var(--qc));
  transform-origin: left; animation: grow 1.1s var(--ease) .35s both;}
.track i:after {content: ""; position: absolute; inset: 0; width: 40%;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,.6), transparent); animation: shine 2.4s ease-in-out 1.4s infinite;}

.lane {display: flex; align-items: center; gap: 14px; padding: 14px 16px; border-radius: 16px; font-weight: 700; font-size: 1.05rem;}
.lane .ic {width: 40px; height: 40px; border-radius: 50%; display: grid; place-items: center; font-size: 1.2rem; background: #fff;}
.lane.urgent {background: linear-gradient(135deg, #FEF2F2, #FFE4E6); color: #B91C1C; border: 1px solid #FECACA;}
.lane.urgent .ic {animation: pulseRing 1.6s ease-out infinite;}
.lane.std {background: linear-gradient(135deg, #F0FDF4, #DCFCE7); color: #166534; border: 1px solid #BBF7D0;}
.lane.std .ic {animation: pop .6s var(--ease) .3s both;}
.lane small {display: block; font-weight: 500; color: var(--muted); font-size: .78rem;}

.prow {display: grid; grid-template-columns: 104px 1fr 48px; gap: 12px; align-items: center; margin: 9px 0;
  font-size: .9rem; opacity: 0; animation: fadeUp .6s var(--ease) forwards;}
.prow .n {text-transform: capitalize; color: #3B3758; font-weight: 600;}
.prow .p {text-align: right; font-variant-numeric: tabular-nums; color: var(--ink); font-weight: 700;}
.prow .track {margin: 0;}

.chip {display: inline-flex; align-items: center; gap: 6px; background: #fff; color: #3730A3;
  border: 1px solid #E0E7FF; padding: 6px 12px; border-radius: 999px; margin: 4px 5px 4px 0; font-size: .86rem; font-weight: 700;
  box-shadow: 0 4px 12px -8px rgba(67,56,202,.6); opacity: 0; animation: pop .5s var(--ease) forwards;
  transition: transform .2s, background .2s;}
.chip:hover {transform: translateY(-2px) scale(1.04); background: #EEF2FF;}
.chip b {color: #10B981; font-weight: 700; font-size: .78rem;}
.seen {margin-top: 16px; background: #0F172A; color: #E2E8F0; border-radius: 14px; padding: 12px 14px;
  font-family: ui-monospace, 'JetBrains Mono', Consolas, monospace; font-size: .82rem; word-break: break-word; position: relative;}
.seen:before {content: "● ● ●"; display: block; color: #475569; font-size: .6rem; letter-spacing: 2px; margin-bottom: 6px;}
.seen .caret {display: inline-block; width: 7px; height: 1em; background: #A5F3FC; vertical-align: -2px; margin-left: 2px; animation: blink 1s steps(1) infinite;}

/* ---------- how it works ---------- */
.flow {display: grid; grid-template-columns: repeat(4, 1fr); gap: 0; position: relative; margin: 6px 0 26px;}
.flow .line {position: absolute; left: 12.5%; right: 12.5%; top: 31px; height: 3px; border-radius: 3px;
  background: linear-gradient(90deg, var(--brand), var(--brand2), var(--brand3)); opacity: .35;}
.flow .pkt {position: absolute; top: -5px; width: 13px; height: 13px; margin-left: -6px; border-radius: 50%;
  background: #fff; border: 3px solid var(--brand); box-shadow: 0 0 14px var(--brand); animation: travel 3.2s linear infinite;}
.flow .pkt.p2 {animation-delay: -1.07s; border-color: var(--brand2); box-shadow: 0 0 14px var(--brand2);}
.flow .pkt.p3 {animation-delay: -2.13s; border-color: var(--brand3); box-shadow: 0 0 14px var(--brand3);}
.step {text-align: center; position: relative; z-index: 1; opacity: 0; animation: fadeUp .7s var(--ease) forwards;}
.step .n {width: 64px; height: 64px; margin: 0 auto 10px; border-radius: 20px; display: grid; place-items: center;
  font-size: 1.6rem; background: #fff; border: 1px solid var(--line); box-shadow: 0 12px 26px -16px rgba(67,56,202,.7);
  transition: transform .35s var(--ease);}
.step:hover .n {transform: translateY(-6px) rotate(-6deg);}
.step b {display: block; color: var(--ink); font-size: .95rem;}
.step span {font-size: .8rem; color: var(--muted);}

/* ---------- queue grid ---------- */
.qgrid {display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px;}
.qcell {position: relative; background: var(--glass); backdrop-filter: blur(10px); border: 1px solid var(--line);
  border-radius: 18px; padding: 16px 18px; overflow: hidden; opacity: 0; animation: fadeUp .6s var(--ease) forwards;
  transition: transform .35s var(--ease), box-shadow .35s var(--ease), border-color .35s;}
.qcell:before {content: ""; position: absolute; inset: 0; background: linear-gradient(135deg, color-mix(in srgb, var(--qc) 16%, transparent), transparent 60%);
  opacity: 0; transition: opacity .35s;}
.qcell:hover {transform: translateY(-6px); border-color: var(--qc); box-shadow: 0 18px 36px -20px var(--qc);}
.qcell:hover:before {opacity: 1;}
.qcell .qi {font-size: 1.5rem; position: relative; display: inline-block; transition: transform .4s var(--ease);}
.qcell:hover .qi {transform: scale(1.25) rotate(-10deg);}
.qcell b {text-transform: capitalize; color: var(--qc); font-size: 1.05rem; position: relative; margin-left: 6px;}
.qcell div {font-size: .8rem; color: var(--muted); position: relative; margin-top: 4px;}

.section-title {font-size: 1.25rem; font-weight: 800; color: var(--ink); margin: 18px 0 12px; letter-spacing: -.02em;}
.section-title span {background: linear-gradient(90deg, var(--brand), var(--brand2)); -webkit-background-clip: text;
  background-clip: text; color: transparent;}

/* ---------- Streamlit widgets ---------- */
div[data-testid="stTabs"] [role="tablist"] {gap: 6px; background: var(--glass); backdrop-filter: blur(10px);
  padding: 6px; border-radius: 16px; border: 1px solid var(--line); width: fit-content;}
div[data-testid="stTabs"] [role="tab"] {border-radius: 12px; padding: 8px 16px; transition: background .25s; cursor: pointer;}
[role="tab"][aria-selected="true"] {box-shadow: 0 8px 20px -10px rgba(79,70,229,.8);}
div[data-testid="stTabs"] [role="tab"] p {font-size: .95rem; font-weight: 700;}
div[data-testid="stTabs"] [role="tab"][aria-selected="true"] {background: linear-gradient(135deg, #6366F1, #4F46E5);}
div[data-testid="stTabs"] [role="tab"][aria-selected="true"] p {color: #fff;}
div[data-testid="stTabs"] [data-baseweb="tab-highlight"], div[data-testid="stTabs"] [data-baseweb="tab-border"] {display: none;}
div[data-testid="stTabs"] [data-baseweb="tab-panel"] {animation: fadeUp .5s var(--ease);}

.stButton button, .stDownloadButton button {border-radius: 999px; font-weight: 700; border: 1px solid var(--line);
  background: var(--glass); transition: transform .25s var(--ease), box-shadow .25s, border-color .25s;}
.stButton button:hover, .stDownloadButton button:hover {transform: translateY(-3px); border-color: var(--brand);
  box-shadow: 0 12px 24px -14px rgba(67,56,202,.7); color: var(--brand);}
.stButton button[kind="primary"] {position: relative; overflow: hidden; color: #fff; border: 0; padding: 10px 28px;
  background: linear-gradient(135deg, #6366F1, #4F46E5 50%, #0891B2); background-size: 200% 200%;
  animation: gradientShift 6s ease infinite; box-shadow: 0 12px 28px -12px rgba(79,70,229,.8);}
.stButton button[kind="primary"]:hover {color: #fff; transform: translateY(-3px) scale(1.02);}
.stButton button[kind="primary"]:after {content: ""; position: absolute; top: 0; left: 0; width: 40%; height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,.45), transparent); animation: shine 2.8s ease-in-out infinite;}
.stTextArea textarea {border-radius: 18px !important; font-size: 1.05rem; padding: 14px 16px; background: #fff;
  transition: box-shadow .3s, border-color .3s;}
.stTextArea textarea:focus {box-shadow: 0 0 0 4px rgba(99,102,241,.18) !important;}
[data-testid="stFileUploaderDropzone"] {border-radius: 20px; border: 2px dashed rgba(99,102,241,.35); background: var(--glass);
  transition: border-color .3s, background .3s;}
[data-testid="stFileUploaderDropzone"]:hover {border-color: var(--brand); background: #EEF2FF;}
[data-testid="stAlert"] {border-radius: 16px; animation: fadeUp .5s var(--ease);}
[data-testid="stDataFrame"] {border-radius: 16px; overflow: hidden; animation: fadeUp .6s var(--ease);}
.ex-label {font-size: .74rem; letter-spacing: .12em; font-weight: 700; color: var(--muted); margin: 6px 0 6px;}

.footer {text-align: center; color: #8A87A6; font-size: .8rem; margin-top: 40px; padding: 18px 0; border-top: 1px solid var(--line);}
.footer b {background: linear-gradient(90deg, var(--brand), var(--brand3)); -webkit-background-clip: text; background-clip: text; color: transparent;}

@media (max-width: 860px) {.kpis {grid-template-columns: repeat(2, 1fr);} .qgrid {grid-template-columns: 1fr 1fr;}
  .hero h1 {font-size: 2rem;} .flow {grid-template-columns: repeat(2, 1fr); row-gap: 18px;} .flow .line {display: none;}}
@media (prefers-reduced-motion: reduce) {*, *:before, *:after {animation-duration: .01ms !important;
  animation-iteration-count: 1 !important; transition: none !important;}}
</style>
"""


def _delay(i: int, step: float = 0.08, start: float = 0.0) -> str:
    return f"animation-delay:{start + i * step:.2f}s"


def hero() -> str:
    tags = ["🧠 TF-IDF + logistic regression", "🗂️ 6 queues + urgent flag", "🔒 No external AI calls",
            "🕶️ Anonymises personal data", "📈 0.91 macro F1 (DistilBERT)"]
    tag_html = "".join(f"<span class='tag' style='{_delay(i, .08, .35)}'>{t}</span>" for i, t in enumerate(tags))
    return ("<div class='hero'><span class='orb o1'></span><span class='orb o2'></span><span class='orb o3'></span>"
            "<div class='badge'><span class='dot'></span>Model online · NLP capstone</div>"
            "<h1><span class='wave'>📨</span> <span class='grad'>TicketRouter</span></h1>"
            "<div class='subtitle'>Routing Customer Support Tickets with NLP</div>"
            "<p>Paste a customer message and send it to the right team in milliseconds, with the words that "
            "drove the decision and an honest warning when the model should not be trusted.</p>"
            f"<div class='tags'>{tag_html}</div></div>")


def kpis(items: list[tuple[str, str, str | None]]) -> str:
    """items: (value, label, status) with status 'ok', 'no' or None."""
    cells = []
    for i, (value, label, status) in enumerate(items):
        badge = {"ok": "<span class='s ok'>✓ target met</span>",
                 "no": "<span class='s no'>✗ target missed</span>"}.get(status or "", "")
        cells.append(f"<div class='kpi' style='{_delay(i, .1, .15)}'><div class='v'>{value}</div>"
                     f"<div class='l'>{label}</div>{badge}</div>")
    return "<div class='kpis'>" + "".join(cells) + "</div>"


def result_card(queue: str, confidence: float) -> str:
    color, icon, desc = QUEUE_STYLE.get(queue, ("#64748B", "•", ""))
    return (f"<div class='card result' style='--qc:{color}'><h4>Route to</h4>"
            f"<div class='qname'><div class='qicon'>{icon}</div><div><div class='qtitle'>{escape(queue)}</div>"
            f"<div class='qdesc'>{desc}</div></div></div>"
            f"<div class='conf'>Confidence <b>{confidence:.0%}</b>"
            f"<div class='track'><i style='width:{confidence * 100:.1f}%'></i></div></div></div>")


def lane_card(urgent: bool, p_urgent: float, threshold: float, known: int) -> str:
    lane = ("<div class='lane urgent'><span class='ic'>🚨</span><div>Priority lane<small>Flagged as urgent</small></div></div>"
            if urgent else
            "<div class='lane std'><span class='ic'>✅</span><div>Standard lane<small>Not flagged as urgent</small></div></div>")
    return (f"<div class='card' style='animation-delay:.1s'><h4>Urgency</h4>{lane}"
            f"<div class='conf'>P(urgent) <b>{p_urgent:.2f}</b> · threshold {threshold:.2f}"
            f"<div class='track' style='--qc:#EF4444'><i style='width:{p_urgent * 100:.1f}%'></i></div></div>"
            f"<div class='conf'>Known words and word pairs: <b>{known}</b></div></div>")


def prob_card(probs: dict[str, float], title: str = "Probability per queue") -> str:
    rows = "".join(
        f"<div class='prow' style='--qc:{QUEUE_STYLE[q][0]};{_delay(i, .07, .25)}'>"
        f"<span class='n'>{QUEUE_STYLE[q][1]} {q}</span>"
        f"<div class='track'><i style='width:{v * 100:.1f}%;{_delay(i, .07, .45)}'></i></div>"
        f"<span class='p'>{v:.0%}</span></div>" for i, (q, v) in enumerate(probs.items()) if q in QUEUE_STYLE)
    return f"<div class='card' style='animation-delay:.2s'><h4>{escape(title)}</h4>{rows}</div>"


def why_card(top_terms: list[tuple[str, float]], cleaned: str) -> str:
    chips = ("".join(f"<span class='chip' style='{_delay(i, .09, .4)}'>{escape(t)}<b>+{w:.2f}</b></span>"
                     for i, (t, w) in enumerate(top_terms))
             or "<span style='color:#6B6889'>No known word points to this queue.</span>")
    return (f"<div class='card' style='animation-delay:.3s'><h4>Why this queue</h4>{chips}"
            f"<div class='seen'>{escape(cleaned)}<span class='caret'></span></div>"
            "<div class='conf' style='margin-top:8px'>Text the model saw, after cleaning and anonymisation</div></div>")


def how_it_works() -> str:
    steps = [("✍️", "Ticket in", "Customer's free text"), ("🧹", "Clean", "Normalise + anonymise"),
             ("🔢", "TF-IDF", "Words & word pairs → numbers"), ("🎯", "Route", "Queue + urgent flag")]
    cells = "".join(f"<div class='step' style='{_delay(i, .12, .1)}'><div class='n'>{ic}</div><b>{t}</b><span>{d}</span></div>"
                    for i, (ic, t, d) in enumerate(steps))
    return ("<div class='section-title'>How it <span>works</span></div>"
            "<div class='flow'><div class='line'><span class='pkt'></span><span class='pkt p2'></span>"
            f"<span class='pkt p3'></span></div>{cells}</div>")


def queue_grid() -> str:
    return ("<div class='section-title'>The six <span>queues</span></div><div class='qgrid'>" + "".join(
        f"<div class='qcell' style='--qc:{c};{_delay(i, .07, .2)}'><span class='qi'>{ic}</span><b>{q}</b><div>{d}</div></div>"
        for i, (q, (c, ic, d)) in enumerate(QUEUE_STYLE.items())) + "</div>")


def footer() -> str:
    return ("<div class='footer'>Built by the <b>NLP capstone team</b> · Master 2 DSBA · EDC Paris Business School"
            "<br>Data: Hugging Face <code>Ataur77/ecommerce-customer-support</code></div>")
