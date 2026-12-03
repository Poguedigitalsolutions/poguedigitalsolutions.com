"""Builds the blog: blog/index.html, one blog/<slug>.html per articles/*.md,
blog/feed.xml (RSS), and resources.html (which points into the blog).

Article front matter: title, slug, description, author, date, category, reading_time,
optional updated (YYYY-MM-DD), keywords (comma list), and image + image_alt (a hand-made social
banner, e.g. img/<slug>-social.jpg). Without image, og_cards.py draws a title card for the post.

Article template (every post): the short answer, the body, then "## References" (plain source
links, no affiliate links) and "## Further reading". Amazon links get rel="sponsored", and the
affiliate disclosure is placed directly under the Further reading heading automatically.
The build lists any post missing either section.

AEO hooks in the Markdown:
  - Open with a paragraph starting "**The short answer:**". It becomes the styled lede
    and the speakable / answer passage in the schema.
  - Every "## " heading gets a stable anchor and appears in the "In this article" list,
    so search and answer engines can link straight to a passage.
  - An optional final section "## Frequently Asked Questions" with "### Question" subheads
    renders as an accordion and FAQPage schema. Leave it out until the answers are approved.
"""
import json, re, glob, os, html as htmlmod
from datetime import datetime, timezone
from email.utils import format_datetime
import markdown
from parts import *
import print_view
import og_cards

ART_DIR = os.path.join(os.path.dirname(__file__), "articles")
PORTRAIT = "img/portrait-john-desk.jpg"
BLOG_ID = SITE + "/blog/#blog"
os.makedirs("blog/print", exist_ok=True)


def parse(path):
    raw = open(path).read()
    _, fm, body = raw.split("---", 2)
    meta = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in fm.strip().splitlines() if ":" in l)}
    meta.setdefault("updated", meta["date"])
    body = re.sub(r"^# .*\n", "", body.strip(), count=1)  # the hero renders the title
    return meta, body


def split_faq(body):
    """Pull an optional '## Frequently Asked Questions' section out of the body."""
    m = re.search(r"^## Frequently Asked Questions\s*$", body, re.M)
    if not m:
        return body, []
    faq_md = body[m.end():]
    items = []
    for q, a in re.findall(r"^### (.+?)\n(.*?)(?=^### |\Z)", faq_md, re.S | re.M):
        a_html = markdown.markdown(a.strip())
        a_html = re.sub(r"^<p>|</p>$", "", a_html.strip())
        items.append((htmlmod.escape(q.strip()), a_html))
    return body[: m.start()].rstrip(), items


def link_ctas(h):
    """Turn assessment and call references in article text into real links."""
    repl = {
        "Brand Voice Quick Check": '<a href="brand-voice-quick-check.html">Brand Voice Quick Check</a>',
        "AI Readiness Assessment": '<a href="assessments.html#ai-readiness">AI Readiness Assessment</a>',
        "Business Systems Assessment": '<a href="assessments.html#continuity">Business Systems Assessment</a>',
        "book a strategy call": f'<a href="{CALENDLY}" target="_blank" rel="noopener">book a strategy call</a>',
        "Brand Voice AI foundation session": '<a href="solutions.html#brand-voice-ai">Brand Voice AI foundation session</a>',
    }
    for k, v in repl.items():
        h = h.replace(k, v, 1)
    return h


# Free offer shown near the top of every post. One offer for the whole blog: change the copy or
# the link here and every post updates on the next build. Where it goes (see with_offer):
#   - a post that opens with "The short answer": right after the short answer and the
#     "In this article" list;
#   - any other post: at the end of the opening, just before the first section heading, or after
#     the first 80 words or so when the opening is very short, very long, or there are no headings.
# To place it by hand in one post, put the line <!-- offer --> where it should go in the Markdown.
# A post can opt out with "offer: no" in its front matter. The print view never shows it.
# data-offer / data-pos feed the cookie-free offer counts on /clicks-admin (see js/site.js).
OFFER_TOP = '''<aside class="article-offer" aria-label="Free Brand Voice Quick Check">
  <div>
    <span class="eyebrow">Free &middot; About 5 minutes</span>
    <p class="article-offer-title">Take the Brand Voice Quick Check</p>
    <p>Rate 12 statements and see your score right away, with no account. It shows whether your business sounds the same across people, platforms, and AI tools. Leave your email at the end only if you want the full results sent to you.</p>
  </div>
  <a href="brand-voice-quick-check.html" class="btn btn-gold" data-offer="quick-check" data-pos="top">Check Your Brand Voice <span class="btn-arrow">&rarr;</span></a>
</aside>'''
OFFER_MARK = re.compile(r"\s*<!--\s*offer\s*-->\s*")
BLOCK_TAG = re.compile(r"<(/?)(p|ul|ol|li|blockquote|nav|h[1-6]|div|table|pre|aside|figure|section|details)\b[^>]*>")


def top_blocks(h):
    """Split article HTML into its top-level blocks: (tag, opening tag text, start, end)."""
    blocks, depth, first = [], 0, None
    for m in BLOCK_TAG.finditer(h):
        if not m.group(1):
            if depth == 0:
                first = m
            depth += 1
        elif depth:
            depth -= 1
            if depth == 0:
                blocks.append((first.group(2), first.group(0), first.start(), m.end()))
    return blocks


def with_offer(h, meta):
    """Place the free offer near the top of the article (rules above OFFER_TOP). It never lands
    between a paragraph and the list or quote it introduces, or ahead of an affiliate disclosure."""
    if meta.get("offer", "").lower() in ("no", "none", "off"):
        return OFFER_MARK.sub("\n", h)
    if OFFER_MARK.search(h):
        return OFFER_MARK.sub("\n" + OFFER_TOP + "\n", h, count=1)
    blocks = top_blocks(h)
    words = lambda b: len(re.findall(r"\w+", plain(h[b[2]:b[3]]))) if b[0] == "p" else 0
    at = next((i + 1 for i, b in enumerate(blocks) if 'class="lede"' in b[1]), None)
    if at is None:
        first_h2 = next((i for i, b in enumerate(blocks) if b[0] == "h2"), None)
        opening = sum(words(b) for b in blocks[:first_h2]) if first_h2 is not None else 0
        if first_h2 is not None and 40 <= opening <= 250:
            at = first_h2
        else:
            seen = 0
            for i, b in enumerate(blocks):
                seen += words(b)
                if seen >= 80:
                    at = i + 1
                    break
    if at is None:
        return h
    while at < len(blocks) and (blocks[at][0] in ("nav", "ul", "ol", "blockquote") or "ffiliate" in h[blocks[at][2]:blocks[at][3]][:400]):
        at += 1
    if at >= len(blocks):
        return h
    cut = blocks[at - 1][3]
    return h[:cut] + "\n" + OFFER_TOP + h[cut:]


DISCLOSURE = ("<p class=\"affiliate-note\"><em>Some links in this article are affiliate links. "
              "As an Amazon Associate I earn from qualifying purchases, at no extra cost to you.</em></p>")
AMAZON = re.compile(r'<a href="(https://(?:link\.amazon|amzn\.to|www\.amazon\.com)[^"]*)"(?![^>]*rel=)')


def affiliate(h):
    """Mark Amazon links as sponsored and put the disclosure under the Further reading heading."""
    h = AMAZON.sub(r'<a href="\1" target="_blank" rel="sponsored nofollow noopener"', h)
    m = re.search(r'(<h2 id="further-reading">[^<]*</h2>)(.*?)(?=<h2 |\Z)', h, re.S | re.I)
    if m and re.search(r"link\.amazon|amzn\.to|amazon\.com", m.group(2)) and "Amazon Associate" not in m.group(2):
        h = h[:m.end(1)] + "\n" + DISCLOSURE + h[m.end(1):]
    return h


def plain(s):
    return htmlmod.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def nice_date(d):
    return datetime.strptime(d, "%Y-%m-%d").strftime("%B %-d, %Y")


def post_url(slug):
    return f"{SITE}/blog/{slug}"


AUTHOR = {"@type": "Person", "@id": PERSON_ID, "name": "John M Pogue", "url": SITE + "/about",
          "jobTitle": "Founder & Creative Strategist", "sameAs": [LINKEDIN, STARWEAVER],
          "worksFor": {"@id": ORG_ID}}
PUBLISHER = {"@type": "Organization", "@id": ORG_ID, "name": "Pogue Digital Solutions, LLC", "url": SITE + "/",
             "logo": {"@type": "ImageObject", "url": SITE + "/img/logo-horizontal.png"}}

# ---------------- posts ----------------
posts = []
for path in glob.glob(f"{ART_DIR}/*.md"):
    meta, body = parse(path)
    if meta.get("hold") == "yes":
        continue  # kept in the repo but not published
    body, faq_items = split_faq(body)
    md = markdown.Markdown(extensions=["toc"], extension_configs={"toc": {"toc_depth": "2"}})
    html_body = md.convert(body)
    toc = [(t["id"], t["name"]) for t in md.toc_tokens]

    short_answer = ""
    m = re.search(r"<p><strong>The short answer:</strong>(.*?)</p>", html_body, re.S)
    if m:
        short_answer = plain(m.group(1))
        lede_end = m.end()
        toc_html = ""
        if len(toc) >= 3:
            toc_html = '<nav class="article-toc" aria-label="In this article"><span class="eyebrow">In this article</span><ol>' + \
                "".join(f'<li><a href="#{i}">{n}</a></li>' for i, n in toc) + "</ol></nav>\n"
        html_body = html_body[:lede_end] + "\n" + toc_html + html_body[lede_end:]
        html_body = html_body.replace("<p><strong>The short answer:</strong>",
                                      '<p class="lede" id="short-answer"><strong>The short answer:</strong>', 1)
    elif len(toc) >= 4:
        html_body = ('<nav class="article-toc" aria-label="In this article"><span class="eyebrow">In this article</span><ol>' +
                     "".join(f'<li><a href="#{i}">{n}</a></li>' for i, n in toc) + "</ol></nav>\n" + html_body)
    html_body = affiliate(link_ctas(html_body))
    # Standing rule: the site is always the original. A LinkedIn copy is "also on", never the source.
    if meta.get("source"):
        html_body += (f'\n<p class="source-note">This article also appears on <a href="{meta["source"]}" target="_blank" rel="noopener">LinkedIn</a>, '
                      'where you can join the conversation.</p>')
    words = len(re.findall(r"\w+", plain(html_body)))
    meta.update(short_answer=short_answer, words=words, faq=faq_items, toc=toc)
    posts.append((meta, html_body))

posts.sort(key=lambda p: (p[0]["date"], p[0]["title"]), reverse=True)

def template_gaps(h):
    if 'id="references-and-further-reading"' in h:
        return ["References and Further reading share one heading"]
    return [sec for sec, anchor in (("References", "references"), ("Further reading", "further-reading"))
            if f'id="{anchor}"' not in h]
missing = [(m["slug"], template_gaps(h)) for m, h in posts]
missing = [(slug, secs) for slug, secs in missing if secs]
if missing:
    print(f"template check: {len(missing)} posts do not match the article template")
    for slug, secs in missing:
        print("  ", slug, "->", ", ".join(secs))

for idx, (meta, html_body) in enumerate(posts):
    slug, url = meta["slug"], post_url(meta["slug"])
    og_image = meta.get("image") or og_cards.card(slug, meta["title"], meta["category"])
    keywords = [k.strip() for k in meta.get("keywords", "").split(",") if k.strip()] or [meta["category"]]
    posting = {
        "@type": "BlogPosting", "@id": url + "#article", "headline": meta["title"],
        "description": meta["description"], "abstract": meta["short_answer"] or meta["description"],
        "author": AUTHOR, "publisher": PUBLISHER, "isPartOf": {"@id": BLOG_ID},
        "datePublished": meta["date"], "dateModified": meta["updated"],
        "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "url": url,
        "image": f"{SITE}/{og_image}", "articleSection": meta["category"],
        "keywords": keywords, "wordCount": meta["words"], "inLanguage": "en-US",
        "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["h1", "#short-answer"]},
    }
    if meta.get("source"):
        posting["sameAs"] = [meta["source"]]
    graph = [posting, {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog/"},
        {"@type": "ListItem", "position": 3, "name": meta["title"], "item": url}]}]
    jsonld = [json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=1)]
    faq_block = ""
    if meta["faq"]:
        jsonld.append(faq_jsonld(meta["faq"]))
        faq_block = f'''
<section class="on-paper-dim tight post-faq">
  <div class="wrap" style="max-width:760px;">
    <div class="section-head reveal"><span class="eyebrow">FAQ</span><h2 id="faq">Frequently Asked Questions</h2></div>
    {faq(meta["faq"])}
  </div>
</section>'''

    updated_line = f'<span>Updated {nice_date(meta["updated"])}</span>' if meta["updated"] != meta["date"] else ""
    extra = (f'<meta property="article:published_time" content="{meta["date"]}">\n'
             f'<meta property="article:modified_time" content="{meta["updated"]}">\n'
             f'<meta property="article:author" content="John M Pogue">\n'
             f'<meta property="article:section" content="{meta["category"]}">\n'
             f'<meta name="author" content="John M Pogue">\n')

    # Next article: the next newest post (published just before this one). The oldest loops to the newest.
    nxt = posts[(idx + 1) % len(posts)][0] if len(posts) > 1 else None
    next_block = ""
    if nxt:
        label = "Next Article" if idx + 1 < len(posts) else "Back to the Newest Article"
        next_block = f'''
<section class="tight next-section">
  <div class="wrap" style="max-width:760px;">
    <a class="next-post" href="blog/{nxt["slug"]}.html" rel="next">
      <span class="next-text"><span class="eyebrow">{label}</span><strong>{nxt["title"]}</strong><span class="next-meta">{nxt["category"]} &middot; {nxt["reading_time"]} read</span></span>
      <span class="next-arrow" aria-hidden="true">&rarr;</span>
    </a>
  </div>
</section>'''

    # Keep Reading: one more post from the same topic, skipping the Next Article so the two never repeat
    others = [p[0] for p in posts[idx + 1:] + posts[:idx] if not nxt or p[0]["slug"] != nxt["slug"]]
    rel = next((m for m in others if m["category"] == meta["category"]), others[0] if others else None)
    related = f'''
<section class="tight">
  <div class="wrap" style="max-width:900px;">
    <div class="section-head reveal"><span class="eyebrow">Keep Reading</span></div>
    <div class="article-list reveal">
<a class="article-row" href="blog/{rel["slug"]}.html">
  <div><span class="card-eyebrow">{rel["category"]} &middot; {rel["reading_time"]}</span><h3>{rel["title"]}</h3><p>{rel["description"]}</p></div>
  <span class="go">READ &rarr;</span>
</a>
    </div>
  </div>
</section>''' if rel else ""

    page = head(f'{meta["title"]} | Pogue Digital Solutions Blog', meta["description"], f"blog/{slug}.html",
                jsonld=jsonld, og_type="article", extra_meta=extra,
                og_image=og_image,
                og_image_alt=htmlmod.escape(meta.get("image_alt", ""), quote=True)) + header("blog/index.html") + f'''
<section class="on-ink tight post-hero" style="padding-top:56px; padding-bottom:64px;">
  {compass_svg()}
  <div class="wrap reveal" style="max-width:820px;">
    <nav aria-label="Breadcrumb" class="crumbs"><a href="index.html">Home</a> / <a href="blog/index.html">Blog</a></nav>
    <span class="eyebrow" style="display:block; margin-top:22px;">{meta["category"]}</span>
    <h1 style="font-size:clamp(32px,4.6vw,54px); color:#fff; margin-top:14px;">{meta["title"]}</h1>
    <p style="font-size:17px; margin-top:18px; max-width:680px;">{meta["description"]}</p>
    <div class="article-meta" style="margin-top:28px;">
      <span class="article-byline"><img src="{PORTRAIT}" alt=""><strong>John M Pogue</strong></span>
      <span>Published <time datetime="{meta["date"]}">{nice_date(meta["date"])}</time></span>
      {updated_line}
      <span>{meta["reading_time"]} read</span>
      <a class="print-link" href="blog/print/{slug}.html" rel="nofollow" title="Open a clean copy of this article to read or print">{READER_ICON}<span>Read &amp; Print</span></a>
    </div>
  </div>
</section>

<section class="post-body">
  <div class="wrap">
    <article class="article-body reveal">
{with_offer(html_body, meta)}
    </article>
  </div>
</section>
{faq_block}
<section class="tight sub-section">
  <div class="wrap" style="max-width:760px;">
    {subscribe_embed("post")}
  </div>
</section>
{next_block}
<section class="on-paper-dim tight">
  <div class="wrap" style="max-width:760px;">
    <div class="author-card reveal">
      <img src="{PORTRAIT}" alt="John M Pogue">
      <div>
        <span class="eyebrow">About the author</span>
        <h3 style="font-size:20px; margin-top:8px;">John M Pogue</h3>
        <p style="font-size:14.5px; margin-top:8px;">Founder and Creative Strategist of Pogue Digital Solutions, LLC. Navy veteran and former Hospital Corpsman with an M.S. in Digital Marketing from Full Sail University. He builds AI-assisted business systems that keep the founder's knowledge and voice at the center.</p>
        <a href="about.html" style="font-family:var(--font-mono); font-size:11.5px; letter-spacing:0.08em; text-transform:uppercase; color:var(--gold-dim);">Read John&rsquo;s story &rarr;</a>
      </div>
    </div>
  </div>
</section>
<section class="tight">
  <div class="wrap" style="max-width:760px;">
    {comments_block(slug)}
  </div>
</section>
{related}
{cta_band("Put This to Work", "Find out where your business stands with a free assessment, or talk it through with John.", primary=("Take an Assessment", "assessments.html"))}
''' + footer()
    page = page.replace("<body>", '<body class="post-page">', 1)
    open(f"blog/{slug}.html", "w").write(page)
    # Print view: same article, laid out for paper. Template lives in build/print_view.py.
    open(f"blog/print/{slug}.html", "w").write(print_view.render(meta, html_body))
    print("blog/" + slug, len(page))


def row(meta):
    return f'''<a class="article-row" data-cat="{meta["category"]}" href="blog/{meta["slug"]}.html">
  <div><span class="card-eyebrow">{meta["category"]} &middot; {nice_date(meta["date"])} &middot; {meta["reading_time"]}</span><h3>{meta["title"]}</h3><p>{meta["description"]}</p></div>
  <span class="go">READ &rarr;</span>
</a>
'''

rows = "".join(row(m) for m, _ in posts)
START_HERE = {"what-is-brand-voice-ai", "what-should-a-small-business-automate-first", "how-do-you-capture-the-knowledge-inside-a-founders-head"}

# ---------------- blog/index.html ----------------
BLOG_LD = json.dumps({"@context": "https://schema.org", "@graph": [
    {"@type": "Blog", "@id": BLOG_ID, "name": "Pogue Digital Solutions Blog", "url": SITE + "/blog/",
     "description": "Articles by John M Pogue on brand voice, AI adoption, automation, and capturing founder knowledge for small businesses.",
     "publisher": {"@id": ORG_ID}, "author": {"@id": PERSON_ID}, "inLanguage": "en-US",
     "blogPost": [{"@type": "BlogPosting", "@id": post_url(m["slug"]) + "#article", "headline": m["title"],
                   "url": post_url(m["slug"]), "datePublished": m["date"], "dateModified": m["updated"],
                   "author": {"@id": PERSON_ID}} for m, _ in posts]},
    json.loads(breadcrumb("Blog", "blog/"))]}, indent=1)

cats = sorted({m["category"] for m, _ in posts})
page = head("Blog | Brand Voice, AI, and Business Systems for Small Business",
            "The Pogue Digital Solutions blog. Plain answers from John M Pogue on brand voice, what to automate first, and getting a founder's knowledge into a system.",
            "blog/index.html", jsonld=[BLOG_LD]) + header("blog/index.html") + f'''
<section class="on-ink tight" style="padding-top:56px; padding-bottom:64px;">
  {compass_svg()}
  <div class="wrap reveal" style="max-width:760px;">
    <span class="eyebrow">Blog</span>
    <h1 style="font-size:clamp(34px,5vw,60px); color:#fff; margin-top:16px;">Brand Voice, AI, and Business Systems for Small Business</h1>
    <p style="font-size:17px; max-width:620px; margin-top:18px;">Each article answers one question founders ask before they hire anyone. The answer comes first, then the reasoning and the examples behind it.</p>
    <p style="margin-top:22px; font-family:var(--font-mono); font-size:11.5px; letter-spacing:0.1em; text-transform:uppercase; color:rgba(255,255,255,0.6);">Topics: {" &middot; ".join(cats)}</p>
  </div>
</section>

<section class="tight sub-section sub-section-index">
  <div class="wrap" style="max-width:900px;">
    {subscribe_embed("index")}
  </div>
</section>

<section style="padding-top:24px;">
  <div class="wrap" style="max-width:900px;">
    <div class="section-head reveal"><span class="eyebrow">Latest Articles</span><h2>Start with the question you have.</h2></div>
    <div class="cat-filter reveal" role="group" aria-label="Filter by topic">
      <button type="button" class="active" data-cat="">All ({len(posts)})</button>
      {"".join(f'<button type="button" data-cat="{c}">{c} ({sum(1 for m, _ in posts if m["category"] == c)})</button>' for c in cats)}
    </div>
    <div class="article-list reveal" id="post-list">
{rows}    </div>
    <p class="reveal" style="margin-top:28px; font-size:14px;">Follow along with the <a href="blog/feed.xml" style="color:var(--gold-dim);">RSS feed</a>, or connect with John on <a href="{LINKEDIN}" target="_blank" rel="noopener" style="color:var(--gold-dim);">LinkedIn</a>.</p>
  </div>
</section>

<script>
document.querySelectorAll('.cat-filter button').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('.cat-filter button').forEach(x => x.classList.toggle('active', x === b));
  document.querySelectorAll('#post-list .article-row').forEach(r => {{ r.hidden = !!b.dataset.cat && r.dataset.cat !== b.dataset.cat; }});
}}));
</script>
{cta_band("Not Sure Where to Start?", "Take a free assessment and the result will point you to the right article, tool, or conversation.", primary=("Take an Assessment", "assessments.html"))}
''' + footer()
open("blog/index.html", "w").write(page)
print("blog/index.html", len(page))

# ---------------- blog/feed.xml ----------------
def rfc822(d):
    return format_datetime(datetime.strptime(d, "%Y-%m-%d").replace(hour=12, tzinfo=timezone.utc))

items = "".join(f'''  <item>
    <title>{htmlmod.escape(m["title"])}</title>
    <link>{post_url(m["slug"])}</link>
    <guid isPermaLink="true">{post_url(m["slug"])}</guid>
    <pubDate>{rfc822(m["date"])}</pubDate>
    <category>{htmlmod.escape(m["category"])}</category>
    <dc:creator>John M Pogue</dc:creator>
    <description>{htmlmod.escape(m["description"])}</description>
  </item>
''' for m, _ in posts)
feed = f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/">
<channel>
  <title>Pogue Digital Solutions Blog</title>
  <link>{SITE}/blog/</link>
  <atom:link href="{SITE}/blog/feed.xml" rel="self" type="application/rss+xml"/>
  <description>Articles by John M Pogue on brand voice, AI adoption, automation, and capturing founder knowledge.</description>
  <language>en-us</language>
  <lastBuildDate>{rfc822(max(m["updated"] for m, _ in posts))}</lastBuildDate>
{items}</channel>
</rss>
'''
open("blog/feed.xml", "w").write(feed)
print("blog/feed.xml", len(feed))

# ---------------- resources.html ----------------
RES_LD = json.dumps({"@context": "https://schema.org", "@graph": [
    {"@type": "CollectionPage", "name": "Resources", "url": SITE + "/resources",
     "description": "Articles and tools from Pogue Digital Solutions on brand voice, AI adoption, automation, and capturing founder knowledge.",
     "hasPart": [{"@id": post_url(m["slug"]) + "#article"} for m, _ in posts]},
    json.loads(breadcrumb("Resources", "resources"))]}, indent=1)

page = head("Resources | Articles on Brand Voice, AI, and Business Systems",
            "Practical articles from John M Pogue on brand voice, what to automate first, and how to capture the knowledge inside a founder's head.",
            "resources.html", jsonld=[RES_LD]) + header("resources.html") + f'''
<section class="on-ink tight" style="padding-top:56px; padding-bottom:64px;">
  {compass_svg()}
  <div class="wrap reveal" style="max-width:760px;">
    <span class="eyebrow">Resources</span>
    <h1 style="font-size:clamp(34px,5vw,60px); color:#fff; margin-top:16px;">Practical Resources for Building a More Consistent Business</h1>
    <p style="font-size:17px; max-width:600px; margin-top:18px;">Articles written to answer the questions founders ask before they hire anyone: what Brand Voice AI is, what to automate first, and how to get the knowledge out of your head and into a system.</p>
  </div>
</section>

<section>
  <div class="wrap" style="max-width:900px;">
    <div class="section-head reveal"><span class="eyebrow">From the Blog</span><h2>Start here.</h2></div>
    <div class="article-list reveal">
{"".join(row(m) for m, _ in posts if m["slug"] in START_HERE)}    </div>
    <div class="reveal" style="margin-top:28px;"><a href="blog/index.html" class="btn btn-outline-navy">See all articles on the blog <span class="btn-arrow">&rarr;</span></a></div>
  </div>
</section>

{cta_band("Not Sure Where to Start?", "Take a free assessment and the result will point you to the right article, tool, or conversation.", primary=("Take an Assessment", "assessments.html"))}
''' + footer()
open("resources.html", "w").write(page)
print("resources.html", len(page))

# metadata for build_all.py (sitemap, llms.txt)
json.dump([{k: m[k] for k in ("title", "slug", "description", "category", "date", "updated", "short_answer")} for m, _ in posts],
          open(os.path.join(os.path.dirname(__file__), ".posts.json"), "w"), indent=1)

# Cross-post kit. Standing rule: publish on the site first, then copy to LinkedIn, Medium,
# Substack, etc. Every copy links back to the post here so the site stays the original.
# One Markdown file per post in build/crosspost/ with the footer to paste under each copy.
#
# Tagged links: every link back to the post carries a short tag naming the outlet (utm_source) and
# the kind of link (utm_medium: teaser, article, email, note, pitch). js/site.js counts each arrival
# by tag (cookie-free, report at /clicks-admin) and then removes the tag from the address bar, so
# the report shows which outlet and which kind of link sent readers to which post. The page's
# canonical link is always the plain address, so the tags never create a second copy for search.
XP_DIR = os.path.join(os.path.dirname(__file__), "crosspost")
os.makedirs(XP_DIR, exist_ok=True)


def tagged(url, source, medium):
    return f"{url}?utm_source={source}&utm_medium={medium}"


TEASER_OUTLETS = (("Facebook", "facebook", "teaser"), ("X", "x", "teaser"), ("Substack Note", "substack", "note"),
                  ("Nextdoor", "nextdoor", "teaser"), ("Patch", "patch", "teaser"),
                  ("Hyperentrepreneur community", "hyperentrepreneur", "teaser"),
                  ("Local news pitch email", "email", "pitch"))

for meta, _ in posts:
    url = post_url(meta["slug"])
    teasers = "\n".join(f"- {name}: {tagged(url, src, med)}" for name, src, med in TEASER_OUTLETS)
    kit = f"""# Cross-post kit: {meta["title"]}

Original (publish here first): {url}

Order: 1) this site  2) LinkedIn  3) Medium  4) Substack / anywhere else.
Paste the matching footer at the end of each copy.

Each link below ends with a short tag naming the outlet and the kind of link. The site counts
arrivals by tag on the private report at /clicks-admin, then removes the tag from the reader's
address bar. Use the link listed for that outlet exactly as written. Where an editor lets you
hyperlink words, keep the visible wording plain and put the tagged link behind it.

## LinkedIn article footer

Originally published at {url}

Link it to: {tagged(url, "linkedin", "article")}

## LinkedIn teaser post

Hook: written per article (five options drafted, John picks one), never the short answer.
End the post with:

Full article: {tagged(url, "linkedin", "teaser")}

## Other teaser links

End each teaser with "Full article:" and the link for that outlet.

{teasers}

## Medium footer

This article was first published on my site. Read the original, and the rest of the series, at {url}

Link it to: {tagged(url, "medium", "article")}

## Substack email post footer

Originally published at {url}

Link it to: {tagged(url, "substack", "email")}

## Writing.io footer

Originally published at {url}

Link it to: {tagged(url, "writingio", "article")}

## Plain link (no tag)

Use the plain link for the Medium canonical link setting, Hacker News, and anywhere not listed above.

{url}
"""
    open(os.path.join(XP_DIR, f"{meta['slug']}.md"), "w").write(kit)
print("crosspost kits", len(posts))
