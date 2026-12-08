"""Builds executive-ai-training.html (/executive-ai-training): the Executive AI Leadership Program
and its free Executive AI Readiness Assessment.

The assessment runs in js/exec-assessment.js. It scores in the browser and saves nothing; the
visitor can email their results to John through a pre-filled mailto. Approved by John Dec 7, 2026.
"""
import json
from parts import *

PATH = "executive-ai-training.html"

FAQS = [
 ("Do our leaders need technical experience?", "No. The program is built for non-technical leaders. Everyone works on their own tasks in ChatGPT, Claude, and Gemini, with step-by-step guidance."),
 ("Which AI tools do you teach?", "The program is tool-neutral. Sessions use ChatGPT, Claude, and Gemini, plus any AI tools your company already pays for."),
 ("How long does the program take?", "Formats range from a 90-minute executive briefing to a four-week leadership program with 90 days of follow-through support."),
 ("Is our company data safe during training?", "Safety comes first. Leaders learn which tools and account types are approved for business data, why free consumer accounts are a risk for company information, and how to set simple ground rules before anyone shares sensitive data."),
 ("Do you work with smaller companies?", "Yes. Pogue Digital Solutions works with small business owners to large corporations. The format scales from a founder and two managers to a full leadership team."),
 ("What do we have when the program ends?", "A ranked list of the workflows where AI pays off first, scored for impact and effort; written AI ground rules for your team; a 90-day plan with owners; and a before-and-after readiness score."),
]

LD = json.dumps({"@context": "https://schema.org", "@type": "Service",
  "name": "Executive AI Leadership Program", "url": SITE + "/executive-ai-training",
  "serviceType": "AI training for executives and leadership teams",
  "provider": {"@id": ORG_ID}, "areaServed": ["Greater Houston", "United States"],
  "description": "Founder-led AI training for executives and leadership teams, built from the team's own workflows and ending in a ranked list of AI opportunities, written AI ground rules, and a 90-day plan."}, indent=1)

STYLE = """<style>
.ea-steps { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 22px; }
.ea-num { font-family: var(--font-mono); font-size: 12px; letter-spacing: 0.1em; color: var(--gold-bright); }
.ea-table-wrap { overflow-x: auto; border-radius: var(--radius); box-shadow: 0 18px 40px -30px rgba(6, 11, 20, 0.35); }
.ea-table { width: 100%; min-width: 640px; border-collapse: collapse; background: var(--white); }
.ea-table th, .ea-table td { text-align: left; padding: 16px 18px; vertical-align: top; border-bottom: 1px solid var(--line-light); font-size: 15px; }
.ea-table th { background: var(--ink); color: var(--white); font-family: var(--font-mono); font-weight: 500; font-size: 11.5px; letter-spacing: 0.1em; text-transform: uppercase; }
.ea-table td:first-child { font-weight: 600; color: var(--ink); width: 22%; }
.ea-table tr:last-child td { border-bottom: 0; }
.ea-format { display: flex; flex-direction: column; }
.ea-format ul { margin-bottom: 16px; }
.ea-best { margin-top: auto !important; font-size: 13.5px; border-top: 1px solid var(--line-light); padding-top: 12px; }
.ea-feature { background: linear-gradient(135deg, var(--ink) 0%, var(--navy) 100%); border-color: var(--gold); }
.ea-feature h3 { color: var(--white); }
.ea-feature p, .ea-feature ul li { color: var(--text-on-ink-dim) !important; }
.ea-out { list-style: none; margin: 0; padding: 0; }
.ea-out li { display: flex; gap: 12px; padding: 12px 0; border-bottom: 1px solid rgba(255,255,255,0.12); color: var(--text-on-ink); font-size: 15.5px; }
.ea-out li:last-child { border-bottom: 0; }
.ea-answer { background: var(--white); border-left: 4px solid var(--gold); border-radius: 0 var(--radius) var(--radius) 0; padding: 26px 30px; max-width: 900px; }
.ea-answer p { margin: 0; }
/* assessment */
.ea-quiz { max-width: 820px; margin: 0 auto; position: relative; z-index: 1; }
.ea-quiz [hidden] { display: none !important; }
.ea-meta { display: flex; justify-content: space-between; font-family: var(--font-mono); font-size: 12px; letter-spacing: 0.08em; color: var(--gold-bright); }
.ea-progress { height: 6px; background: rgba(255,255,255,0.14); border-radius: 99px; overflow: hidden; margin: 10px 0 6px; }
.ea-progress i { display: block; height: 100%; width: 0; background: var(--gold); transition: width .25s ease; }
.ea-q h3 { font-size: clamp(20px, 2.6vw, 24px); margin: 16px 0 20px; color: var(--white); }
.ea-opts { display: grid; gap: 10px; }
.ea-opt { font: inherit; font-size: 16px; text-align: left; width: 100%; cursor: pointer; padding: 14px 18px; border-radius: var(--radius-sm); border: 1px solid rgba(212,175,55,0.3); background: rgba(255,255,255,0.06); color: var(--text-on-ink); transition: background .15s, border-color .15s; }
.ea-opt:hover, .ea-opt[aria-pressed="true"] { background: rgba(212,175,55,0.18); border-color: var(--gold); }
.ea-quiz button:focus-visible, .ea-quiz a:focus-visible { outline: 3px solid var(--gold); outline-offset: 2px; }
.ea-link { font: inherit; font-size: 14px; background: none; border: 0; padding: 4px 0; color: var(--gold-bright); text-decoration: underline; text-underline-offset: 3px; cursor: pointer; }
.ea-link:disabled { opacity: .3; cursor: default; }
.ea-head { display: grid; grid-template-columns: 200px minmax(0, 1fr); gap: 30px; align-items: center; }
.ea-dial { width: 190px; height: 190px; border-radius: 50%; display: grid; place-items: center; }
.ea-dial > div { width: 150px; height: 150px; border-radius: 50%; background: var(--ink); display: grid; place-items: center; text-align: center; }
.ea-dial b { font-family: var(--font-display); font-size: 48px; line-height: 1; color: var(--white); }
.ea-dial small { display: block; font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.1em; color: var(--gold-bright); margin-top: 4px; }
.ea-rows { display: grid; gap: 12px; margin: 28px 0; }
.ea-row { display: grid; grid-template-columns: 190px minmax(0, 1fr) 44px; gap: 12px; align-items: center; font-size: 15px; color: var(--text-on-ink); }
.ea-row .ea-progress { height: 9px; margin: 0; }
.ea-row .ea-progress i { transition: width .8s ease; }
.ea-v { font-family: var(--font-mono); text-align: right; }
.ea-gap { margin-bottom: 12px; padding: 18px 20px !important; }
.ea-gap b { color: var(--gold-bright); }
.ea-small { font-size: 14px; }
@media (max-width: 900px) { #ea-hero { grid-template-columns: 1fr !important; gap: 36px !important; } }
@media (max-width: 980px) { .ea-steps { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 640px) {
  .ea-steps { grid-template-columns: 1fr; }
  .ea-head { grid-template-columns: 1fr; justify-items: start; }
  .ea-row { grid-template-columns: minmax(0, 1fr) 44px; }
  .ea-row .ea-progress { grid-column: 1 / -1; order: 3; }
}
@media (prefers-reduced-motion: reduce) { .ea-progress i { transition: none !important; } }
</style>
"""

def step(n, title, body):
    return f'<div class="card-glass" style="padding:28px;"><span class="ea-num">STEP {n}</span><h3 style="font-size:20px; margin:8px 0 10px;">{title}</h3><p style="font-size:14.5px;">{body}</p></div>'

def principle(eyebrow, title, body):
    return f'<div class="card"><span class="card-eyebrow">{eyebrow}</span><h3 style="font-size:19px;">{title}</h3><p style="font-size:14.5px;">{body}</p></div>'

def fmt(dur, title, items, best, feature=False):
    lis = "".join(f"<li>{i}</li>" for i in items)
    cls = "card ea-format ea-feature" if feature else "card ea-format"
    return f'<div class="{cls}"><span class="card-eyebrow">{dur}</span><h3 style="font-size:19px;">{title}</h3><ul>{lis}</ul><p class="ea-best"><strong>Best for:</strong> {best}</p></div>'

def table(head_cells, rows):
    th = "".join(f"<th>{h}</th>" for h in head_cells)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="ea-table-wrap reveal"><table class="ea-table"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'

CURRICULUM = [
 ("Before", "Readiness assessment for each leader. Short interviews on weekly tasks, bottlenecks, and current AI use. Review of the tools your company already pays for.", "A team readiness score and a session built around your real work"),
 ("In the room", "Hands-on practice on each leader&rsquo;s own tasks. Prompting that gets usable results. Live demos on your workflows. AI safety and data rules. Scoring opportunities by impact and effort.", "Personal skill, a shared vocabulary, and a scored list of opportunities"),
 ("Decision block", "Ranking the top projects. Assigning owners. Writing the first version of your AI ground rules. Choosing what gets measured.", "Your first three AI projects and written ground rules"),
 ("After", "A 90-day plan. Check-ins at 30, 60, and 90 days. A course coach (an AI assistant built only from your training material) in the four-week program. Readiness retake at day 90.", "Follow-through, measured progress, and a before-and-after score"),
]
COMPARE = [
 ("Built from your work", "Generic examples", "Yes, after a long discovery phase", "Yes, from interviews before the session"),
 ("Leaders use AI hands on", "Self-paced, often unfinished", "Often presented to, not practiced", "Every leader, on their own tasks"),
 ("Who teaches", "Recorded instructor", "Rotating team", "John M Pogue, start to finish"),
 ("What you leave with", "A certificate", "A strategy report", "Ranked projects, ground rules, and a 90-day plan"),
 ("Follow-through", "None", "Billed separately", "Check-ins and course coach in the four-week program"),
]

html = head("AI Training for Executives and Leadership Teams | Pogue Digital Solutions, LLC",
  "Founder-led AI training for executives and leadership teams in Conroe, TX and nationwide. Built from your team&rsquo;s real work, with a free Executive AI Readiness Assessment, ranked AI opportunities, and a 90-day plan.",
  PATH, jsonld=[LD, faq_jsonld(FAQS), breadcrumb("Executive AI Training", PATH)]) + header(PATH) + STYLE + f'''

<!-- HERO -->
<section class="on-ink tight" style="padding-top:56px; padding-bottom:80px;">
  {compass_svg()}
  <div class="wrap" style="display:grid; grid-template-columns:1.15fr 0.85fr; gap:56px; align-items:center; position:relative; z-index:1;" id="ea-hero">
    <div class="reveal">
      <span class="eyebrow">Executive AI Leadership Program</span>
      <h1 style="font-size:clamp(34px,4.6vw,56px); color:#fff; margin-top:16px;">AI Training for Executives and <em>Leadership Teams</em></h1>
      <p style="font-size:17.5px; max-width:580px; margin-top:22px;">Founder-led training built from your team&rsquo;s own work. Your leaders get hands-on with ChatGPT, Claude, and Gemini, then leave with a ranked list of where AI pays off first and a 90-day plan to make it happen.</p>
      <div style="display:flex; gap:16px; margin-top:32px; flex-wrap:wrap;">
        <a href="#assessment" class="btn btn-gold">Take the Free AI Readiness Assessment <span class="btn-arrow">&rarr;</span></a>
        <a href="{CALENDLY}" class="btn btn-outline-gold" target="_blank" rel="noopener">Book a 30-Minute Call</a>
      </div>
    </div>
    <div class="card-glass reveal" style="padding:30px 32px; border-color:rgba(242,214,128,0.4);">
      <div class="bearing" style="margin-bottom:10px;"><span class="bearing-label">YOUR TEAM WALKS AWAY WITH</span><div class="bearing-rule"></div></div>
      <ul class="ea-out">
        <li><span class="ea-num">01</span><span>A ranked list of AI opportunities, scored for impact and effort</span></li>
        <li><span class="ea-num">02</span><span>Written AI ground rules for company data and tools</span></li>
        <li><span class="ea-num">03</span><span>A 90-day plan with an owner for every action</span></li>
        <li><span class="ea-num">04</span><span>A before-and-after readiness score for every leader</span></li>
      </ul>
    </div>
  </div>
</section>

<!-- QUICK ANSWER -->
<section class="tight on-paper-dim">
  <div class="wrap">
    <div class="ea-answer reveal">
      <span class="card-eyebrow">Quick answer</span>
      <p style="margin-top:10px;"><strong>What is the Executive AI Leadership Program?</strong> It is a hands-on AI training for owners, executives, and managers, run by John M Pogue of Pogue Digital Solutions in Conroe, TX. Before the session, John interviews your leaders and scores your team&rsquo;s AI readiness. In the session, each leader uses AI on their own real tasks. Afterward, your team has a ranked list of AI projects, ground rules for safe use, and a 90-day plan. Formats run from a 90-minute briefing to a four-week program, for small business owners to large corporations.</p>
    </div>
  </div>
</section>

<!-- WHY IT WORKS -->
<section>
  <div class="wrap">
    <div class="section-head reveal"><span class="eyebrow">Why It Works</span><h2>Training that starts with your work, not a slide deck</h2></div>
    <div class="grid-4 reveal">
      {principle("Your workflows", "Built from interviews", "Every example comes from your leaders&rsquo; real weekly tasks, gathered in short one-on-one interviews before the session.")}
      {principle("Hands on first", "Use it before you plan it", "Leaders who use AI on their own work make better decisions about where it belongs. Strategy comes after personal experience.")}
      {principle("Safety first", "Ground rules from day one", "Your team learns which tools are approved for company data and why free consumer accounts put business information at risk.")}
      {principle("A plan, not a certificate", "Leave with decisions", "The session ends with ranked projects, named owners, and dates. The certificate is optional. The plan is not.")}
    </div>
  </div>
</section>

<!-- APPROACH -->
<section class="on-ink">
  {compass_svg()}
  <div class="wrap" style="position:relative; z-index:1;">
    <div class="section-head reveal"><span class="eyebrow">Our Approach</span><h2>Four steps from curiosity to a working plan</h2></div>
    <div class="ea-steps reveal">
      {step("01", "Baseline", "Every leader takes the Executive AI Readiness Assessment. John holds 20-minute interviews to map the tasks that eat the most time.")}
      {step("02", "Working session", "Leaders practice on their own tasks with ChatGPT, Claude, and Gemini, see live demos built on your workflows, and score each opportunity.")}
      {step("03", "Priority map", "The team ranks the opportunities by impact and effort, picks the first three projects, and writes AI ground rules for company data.")}
      {step("04", "Follow-through", "A 90-day plan with owners, check-ins, and a course coach built from your training material. Leaders retake the assessment at day 90.")}
    </div>
    <div class="grid-3 reveal" style="margin-top:28px;">
      <div class="card-glass" style="padding:26px;"><span class="card-eyebrow">Navigate</span><h3 style="font-size:18px; margin:6px 0 8px;">You set the direction</h3><p style="font-size:14.5px;">Leaders decide the goal, the audience, and the standard before AI touches the task.</p></div>
      <div class="card-glass" style="padding:26px;"><span class="card-eyebrow">Accelerate</span><h3 style="font-size:18px; margin:6px 0 8px;">AI does the heavy lifting</h3><p style="font-size:14.5px;">Drafts, research, summaries, and first passes that used to take hours now take minutes.</p></div>
      <div class="card-glass" style="padding:26px;"><span class="card-eyebrow">Validate</span><h3 style="font-size:18px; margin:6px 0 8px;">You check the work</h3><p style="font-size:14.5px;">Every output gets a human review for accuracy, tone, and risk before it leaves the building.</p></div>
    </div>
  </div>
</section>

<!-- CURRICULUM -->
<section>
  <div class="wrap">
    <div class="section-head reveal"><span class="eyebrow">Curriculum</span><h2>What happens before, during, and after</h2></div>
    {table(["Phase", "What happens", "What you get"], CURRICULUM)}
  </div>
</section>

<!-- FORMATS -->
<section class="on-paper-dim">
  <div class="wrap">
    <div class="section-head reveal"><span class="eyebrow">Formats</span><h2>Pick the depth that fits your team</h2><p>Every format includes the readiness assessment. Pricing is scoped on a free 30-minute call based on group size and format.</p></div>
    <div class="grid-4 reveal">
      {fmt("90 minutes", "Executive Briefing", ["What AI can and cannot do today", "Live demos on your industry", "AI safety and data basics"], "leadership teams deciding whether to invest")}
      {fmt("Half day", "Leadership Workshop", ["Hands-on practice on real tasks", "AI ground rules drafted in the room", "Top opportunities scored"], "owners and managers ready to start")}
      {fmt("Full day", "Leadership Intensive", ["Everything in the workshop", "Pre-session interviews", "Ranked project list and 90-day plan"], "teams that want decisions by end of day")}
      {fmt("Four weeks + 90 days", "Leadership Program", ["Weekly live sessions", "Course coach for 90-day follow-through", "30, 60, and 90-day check-ins", "Before-and-after readiness score"], "companies building AI into how they operate", feature=True)}
    </div>
  </div>
</section>

<!-- COMPARISON -->
<section>
  <div class="wrap">
    <div class="section-head reveal"><span class="eyebrow">The Difference</span><h2>How this compares to other options</h2></div>
    {table(["", "Online AI courses", "Large consulting firms", "Pogue Digital Solutions"], COMPARE)}
  </div>
</section>

<!-- ASSESSMENT -->
<section class="on-ink" id="assessment">
  {compass_svg()}
  <div class="wrap">
    <div class="ea-quiz">
      <div id="ea-intro" class="reveal">
        <span class="eyebrow">Executive AI Readiness Assessment</span>
        <h2 style="font-size:clamp(30px,3.8vw,44px); margin-top:16px;">Where does your leadership team stand on AI?</h2>
        <p style="font-size:17px; margin-top:16px;">Fifteen questions across five areas: leadership fluency, strategy, data and safety, people and skills, and workflows. Takes about four minutes. You get a score out of 100, your strongest and weakest areas, and a recommended next step.</p>
        <button type="button" class="btn btn-gold" id="ea-start" style="margin-top:20px;">Start the Assessment <span class="btn-arrow">&rarr;</span></button>
        <p class="ea-small" style="margin-top:18px;">Your answers stay in your browser. Nothing is saved or sent unless you choose to email your results.</p>
      </div>

      <div id="ea-run" hidden>
        <div class="ea-meta"><span id="ea-dim">LEADERSHIP FLUENCY</span><span id="ea-count">1 / 15</span></div>
        <div class="ea-progress"><i id="ea-bar"></i></div>
        <div class="ea-q"><h3 id="ea-qtext"></h3><div class="ea-opts" id="ea-opts"></div></div>
        <div style="margin-top:20px;"><button type="button" class="ea-link" id="ea-back" disabled>Back</button></div>
      </div>

      <div id="ea-results" hidden>
        <span class="eyebrow">Your Results</span>
        <h2 id="ea-level" style="font-size:clamp(30px,3.8vw,44px); margin:16px 0 24px;"></h2>
        <div class="ea-head">
          <div class="ea-dial" id="ea-dialring"><div><div><b id="ea-score">0</b><small>OUT OF 100</small></div></div></div>
          <div><p id="ea-leveltext" style="font-size:16.5px;"></p><p id="ea-rec" style="font-size:16.5px; margin-top:12px;"></p></div>
        </div>
        <div class="ea-rows" id="ea-rows"></div>
        <h3 style="font-size:20px; margin-bottom:14px;">Your two biggest gaps</h3>
        <div id="ea-gaps"></div>
        <div style="display:flex; flex-wrap:wrap; gap:14px; align-items:center; margin-top:24px;">
          <a href="{CALENDLY}" class="btn btn-gold" target="_blank" rel="noopener">Book a Free 30-Minute Call <span class="btn-arrow">&rarr;</span></a>
          <a href="mailto:{EMAIL}" class="btn btn-outline-gold" id="ea-email">Email My Results to John</a>
          <button type="button" class="ea-link" id="ea-retake">Retake</button>
        </div>
        <p class="ea-small" style="margin-top:18px;">This score is a starting point for conversation, not a formal audit. Bring it to your call and we will go through it together.</p>
      </div>
    </div>
  </div>
</section>

<!-- WHO TEACHES -->
<section>
  <div class="wrap">
    <div class="grid-2 reveal" style="gap:48px; align-items:start;">
      <div>
        <span class="eyebrow">Who Teaches</span>
        <h2 style="margin-top:14px;">John M Pogue</h2>
        <p style="margin-top:16px; font-size:16.5px;">Founder of Pogue Digital Solutions, LLC, a boutique digital strategy and AI consultancy in Conroe, TX, serving small business owners to large corporations.</p>
        <a href="about.html" class="btn btn-outline-navy" style="margin-top:18px;">More About John <span class="btn-arrow">&rarr;</span></a>
      </div>
      <div class="card">
        <ul>
          <li>Navy veteran and Hospital Corpsman who wrote standard operating procedures for surgical and sterile processing</li>
          <li>Taught in a surgical technology program and spent more than 20 years training alongside surgeons on orthopedic products, where clear instructions carry real stakes</li>
          <li>Instructor on <a href="{STARWEAVER}" target="_blank" rel="noopener">Starweaver</a> for <em>Strategic AI Marketing Implementation: Multi-Channel Campaigns and Performance Optimization</em>, built for non-technical professionals</li>
          <li>M.S. in Digital Marketing, Full Sail University</li>
          <li>Teaches with one method: Navigate, Accelerate, Validate</li>
        </ul>
      </div>
    </div>
  </div>
</section>

<!-- FAQ -->
<section class="on-paper-dim">
  <div class="wrap" style="max-width:820px;">
    <div class="section-head reveal"><span class="eyebrow">Common Questions</span><h2>Frequently Asked Questions</h2></div>
    {faq(FAQS)}
  </div>
</section>

{cta_band("Start With Your Score", "Take the four-minute assessment, then book a free 30-minute call to talk through your results and the right format for your team.", primary=("Take the Assessment", "#assessment"), secondary=("Book a 30-Minute Call", CALENDLY))}
<script src="js/exec-assessment.js?v={ASSET_VER}"></script>
''' + footer()

open("./" + PATH, "w").write(html)
print(PATH, len(html))
