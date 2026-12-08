/* Executive AI Readiness Assessment (/executive-ai-training#assessment).
   Scores in the browser. Nothing is stored or sent; "Email My Results" opens a pre-filled email. */
(function () {
  var EMAIL = "john@poguedigitalsolutions.com";
  var DIMS = [
    { name: "Leadership Fluency",
      gap: "Leaders are not using AI on their own work yet, so decisions about AI rest on secondhand opinions.",
      fix: "Start with a hands-on session where each leader uses AI on three of their own weekly tasks." },
    { name: "Strategy and Priorities",
      gap: "There is no ranked list of where AI should go first, so effort spreads thin or stalls.",
      fix: "Score your top ten time-consuming workflows by impact and effort, then commit to the first three." },
    { name: "Data and Safety",
      gap: "There are no clear rules for which tools are approved or what data can go into them.",
      fix: "Write one page of AI ground rules: approved tools, account types, and data that never goes in." },
    { name: "People and Skills",
      gap: "Staff skill and confidence vary widely, and no one owns helping them improve.",
      fix: "Name an AI lead, set a monthly skill check, and give teams a shared prompt library." },
    { name: "Workflows and Results",
      gap: "AI use is not tied to specific workflows or measured, so wins are hard to prove or repeat.",
      fix: "Pick one workflow, measure time spent before and after, and share the result with the team." }
  ];
  var Q = [
    [0, "How often do you personally use AI tools (ChatGPT, Claude, Gemini, or similar) for your own work?", ["Never", "I've tried it a few times", "Monthly", "Weekly", "Daily, on real work"]],
    [0, "How confident are you explaining what AI can and cannot do to your team?", ["Not at all", "Slightly", "Somewhat", "Confident", "Very confident, with examples from our business"]],
    [0, "How do your leaders talk about AI in meetings?", ["It doesn't come up", "Mostly news and hype", "Occasional ideas, no follow-up", "Specific use cases with owners", "Regular agenda item with results reported"]],
    [1, "Does your company have a written list of where AI should be used first?", ["No", "Informal ideas only", "A list, but not ranked", "A ranked list", "A ranked list with owners and dates"]],
    [1, "How is AI connected to your business goals for the next 12 months?", ["Not connected", "Mentioned, not planned", "Tied to one goal", "Tied to several goals", "Built into goals with budget and targets"]],
    [1, "Who decides which AI projects get time and money?", ["No one", "Whoever is interested", "One person, case by case", "A defined leader or group", "A defined group using clear criteria"]],
    [2, "Does your company have written rules for using AI with business data?", ["No", "We've talked about it", "Draft rules, not shared", "Written and shared", "Written, shared, trained, and reviewed"]],
    [2, "What kind of AI accounts do employees use for work?", ["Don't know", "Mostly free personal accounts", "A mix of free and paid", "Mostly company-paid business accounts", "Only approved business accounts with admin controls"]],
    [2, "Before AI output goes to a customer or the public, what happens?", ["Nothing specific", "Depends on the person", "Usually someone reads it", "A required human review", "Required review with a checklist for accuracy and tone"]],
    [3, "What share of your staff uses AI in their work at least weekly?", ["None or unknown", "Under 10%", "10 to 30%", "30 to 60%", "Over 60%"]],
    [3, "What AI training has your team received?", ["None", "Self-taught only", "One-time overview", "Role-specific training", "Ongoing training with skill checks"]],
    [3, "Is someone responsible for helping staff use AI well?", ["No", "Unofficially, one enthusiast", "Part of someone's job", "A named AI lead", "A named lead with time and budget"]],
    [4, "How many business workflows use AI on a regular basis?", ["None", "One person's experiments", "One workflow", "Two to four workflows", "Five or more across departments"]],
    [4, "Do you measure time or money saved from AI?", ["No", "Anecdotes only", "Rough estimates", "Measured for some workflows", "Measured and reported regularly"]],
    [4, "Have you documented the steps of your core workflows (SOPs or checklists)?", ["No", "A few are in people's heads", "Some written, out of date", "Most written and current", "Written, current, and reviewed for AI fit"]]
  ];
  var LEVELS = [
    [40, "Exploring", "Your team is curious about AI but has not started using it in a structured way. That is a common and fixable starting point.", "Recommended next step: the 90-minute Executive Briefing, so your leaders see what AI can do on work like yours before you invest more."],
    [60, "Experimenting", "Some people are using AI, but use is uneven and there is no shared plan or set of rules yet.", "Recommended next step: the half-day Leadership Workshop, to turn scattered experiments into ground rules and a short list of priorities."],
    [80, "Building", "You have real use and some structure. The next gains come from ranking projects, measuring results, and closing skill gaps.", "Recommended next step: the full-day Leadership Intensive, to rank your projects and leave with a 90-day plan."],
    [101, "Leading", "AI is part of how your leadership team works. The focus now is scaling what works and keeping skills current across the company.", "Recommended next step: the four-week Leadership Program, to spread your wins across departments with structured follow-through."]
  ];

  var $ = function (id) { return document.getElementById(id); };
  if (!$("ea-start")) return;
  var answers = [], cur = 0;

  function show(i) {
    cur = i;
    var q = Q[i];
    $("ea-dim").textContent = DIMS[q[0]].name.toUpperCase();
    $("ea-count").textContent = (i + 1) + " / " + Q.length;
    $("ea-bar").style.width = (i / Q.length * 100) + "%";
    $("ea-qtext").textContent = q[1];
    var box = $("ea-opts");
    box.textContent = "";
    q[2].forEach(function (label, v) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "ea-opt";
      b.textContent = label;
      b.setAttribute("aria-pressed", answers[i] === v ? "true" : "false");
      b.addEventListener("click", function () { choose(i, v, b); });
      box.appendChild(b);
    });
    $("ea-back").disabled = i === 0;
  }

  function choose(i, v, btn) {
    answers[i] = v;
    btn.setAttribute("aria-pressed", "true");
    setTimeout(function () { i < Q.length - 1 ? show(i + 1) : finish(); }, 200);
  }

  function finish() {
    var dims = DIMS.map(function (_, d) {
      var s = 0, n = 0;
      Q.forEach(function (q, i) { if (q[0] === d) { s += answers[i]; n++; } });
      return Math.round(s / (n * 4) * 100);
    });
    var total = Math.round(dims.reduce(function (a, b) { return a + b; }, 0) / dims.length);
    var L = LEVELS.filter(function (l) { return total < l[0]; })[0];

    $("ea-run").hidden = true;
    $("ea-results").hidden = false;
    $("ea-level").textContent = "Your team is " + L[1];
    $("ea-leveltext").textContent = L[2];
    $("ea-rec").textContent = L[3];
    $("ea-score").textContent = total;
    $("ea-dialring").style.background = "conic-gradient(#D4AF37 " + (total * 3.6) + "deg, rgba(255,255,255,0.14) 0)";

    var rows = $("ea-rows");
    rows.textContent = "";
    DIMS.forEach(function (dm, d) {
      var row = document.createElement("div");
      row.className = "ea-row";
      var name = document.createElement("span"); name.textContent = dm.name;
      var bar = document.createElement("div"); bar.className = "ea-progress";
      var fill = document.createElement("i"); bar.appendChild(fill);
      var val = document.createElement("span"); val.className = "ea-v"; val.textContent = dims[d];
      row.appendChild(name); row.appendChild(bar); row.appendChild(val);
      rows.appendChild(row);
      setTimeout(function () { fill.style.width = dims[d] + "%"; }, 60);
    });

    var gaps = $("ea-gaps");
    gaps.textContent = "";
    dims.map(function (s, d) { return { s: s, d: d }; })
      .sort(function (a, b) { return a.s - b.s; }).slice(0, 2)
      .forEach(function (o) {
        var dm = DIMS[o.d];
        var g = document.createElement("div");
        g.className = "card-glass ea-gap";
        g.innerHTML = "<b></b><p style=\"margin:6px 0 4px; font-size:15px;\"></p><p style=\"margin:0; font-size:15px;\"><strong>First move:</strong> <span></span></p>";
        g.querySelector("b").textContent = dm.name + " (" + o.s + ")";
        g.querySelector("p").textContent = dm.gap;
        g.querySelector("span").textContent = dm.fix;
        gaps.appendChild(g);
      });

    var lines = ["Executive AI Readiness Assessment results", "", "Overall score: " + total + " / 100 (" + L[1] + ")", ""];
    DIMS.forEach(function (dm, d) { lines.push(dm.name + ": " + dims[d]); });
    lines.push("", "Company:", "Number of leaders:", "Best time to talk:");
    $("ea-email").href = "mailto:" + EMAIL + "?subject=" + encodeURIComponent("My AI Readiness Assessment results (" + total + "/100)") + "&body=" + encodeURIComponent(lines.join("\n"));
    $("assessment").scrollIntoView({ behavior: "smooth", block: "start" });
  }

  $("ea-start").addEventListener("click", function () {
    $("ea-intro").hidden = true;
    $("ea-run").hidden = false;
    show(0);
  });
  $("ea-back").addEventListener("click", function () { if (cur > 0) show(cur - 1); });
  $("ea-retake").addEventListener("click", function () {
    answers = [];
    $("ea-results").hidden = true;
    $("ea-run").hidden = false;
    show(0);
    $("assessment").scrollIntoView({ block: "start" });
  });
})();
