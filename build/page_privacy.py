"""Privacy Policy. Plain-language policy that describes what this static site actually does:
the blog signup form and the Quick Check results form (ClickFunnels), no advertising cookies, Cloudflare hosting, cookie-free Web Analytics,
Amazon link click counts, offer and tagged-link counts, Google Fonts,
outbound links to Calendly and LinkedIn, and email through Gmail. Update it when the stack changes."""
from parts import *
import json

UPDATED = "December 3, 2026"
UPDATED_ISO = "2026-12-03"

SECTIONS = [
("Who we are", f'''
<p>This website, poguedigitalsolutions.com, is run by Pogue Digital Solutions, LLC, a veteran-owned consultancy based in Conroe, Texas. John M Pogue is the founder. When this policy says "we," "us," or "our," it means Pogue Digital Solutions, LLC.</p>
<p>This policy explains what information the website collects, why, who else touches it, and what you can ask us to do with it. We wrote it in plain language on purpose.</p>
'''),
("The short version", '''
<ul>
<li>There are four forms on this site: the blog signup, which asks for your first name and email so we can send you new articles; the optional results form at the end of the Brand Voice Quick Check, which asks for your first name and email so we can send you your results; the comment box under each blog post, which asks for a name and an optional email; and the message form on the contact page, which asks for your name, email, and message so John can reply. There are no accounts.</li>
<li>We do not use advertising cookies or tracking pixels, and we do not sell or rent your information to anyone.</li>
<li>We count visits with Cloudflare Web Analytics, which does not use cookies and does not follow you across other websites.</li>
<li>When you click a link to Amazon, we count which book or product was clicked and on which page. Nothing about you is recorded with that count.</li>
<li>When you click a link to one of our free assessments, the blog signup, the contact page, or the booking page, or you arrive through a tagged link from another site, we count the link and the page. Nothing about you is recorded with that count.</li>
<li>If you email us or book a call, we use what you send only to reply and to do the work you asked about.</li>
</ul>
'''),
("Information you choose to give us", f'''
<p><strong>Email.</strong> Buttons on this site that say "email" open your own email program with a message addressed to {EMAIL}. Nothing is sent until you press send. When you do, we receive whatever you wrote, along with your name and email address.</p>
<p><strong>Booking a call.</strong> The "Book a Strategy Call" buttons take you to Calendly, a separate scheduling service. Calendly collects the details you enter there, such as your name, email address, and answers to any booking questions, and shares them with us so we can hold the meeting. Calendly's own privacy policy covers how Calendly handles that information.</p>
<p><strong>Blog email updates.</strong> If you subscribe to the blog, you give us your first name and email address. The signup form is run by ClickFunnels, which stores your details as a contact for us and sends the emails. We use them only to send new articles and occasional updates from Pogue Digital Solutions, LLC. Every email has an unsubscribe link, and you can also ask us by email to remove you.</p>
<p><strong>Brand Voice Quick Check.</strong> The Quick Check scores your answers in your own browser and shows the result on the page. Your answers are not sent to us unless you ask for a copy of your results. If you do, you give us your first name and email address, and your answers and score are sent with them. That form is run by ClickFunnels, which stores them as a contact for us and sends your results by email. Every email has an unsubscribe link, and you can also ask us by email to remove you.</p>
<p><strong>Blog comments.</strong> If you comment on a blog post, you give us a display name, your comment, and, if you choose, an email address. The name and comment are shown publicly once John approves them. The email address is never shown and is used only if we need to reply to you about your comment. We also keep a scrambled (hashed) version of your IP address for a short time to limit spam; it cannot be turned back into your address. Comments are stored in a Cloudflare database. You can ask us to edit or delete a comment at any time.</p>
<p><strong>Contact form.</strong> If you use the message form on the contact page, you give us your name, email address, the topic you picked, and your message. We use them only to reply to you and to do the work you asked about. Messages are stored in a Cloudflare database, along with the same scrambled (hashed) IP address used to limit spam. You can ask us to delete your message at any time.</p>
<p><strong>Other assessments and workshop requests.</strong> These currently work by email, so the same rules as email apply.</p>
<p>We use this information to answer your questions, schedule and hold meetings, prepare proposals, and deliver services you hire us for. We keep it only as long as we need it for those purposes or as long as the law or our own records require, such as for tax and contract records.</p>
'''),
("Information collected automatically", '''
<p><strong>Visit counts.</strong> We use Cloudflare Web Analytics to see which pages people read, which sites sent them here, and general details such as country, browser, and device type. It does not set cookies, does not create a profile of you, and is not used for advertising.</p>
<p><strong>Amazon link clicks.</strong> Some pages link to books and products on Amazon, and some of those links earn us a commission. When you click one, your browser sends us three things: the page you were on, the Amazon product number, and the Amazon tracking code in the link. We store those with the date. We do not store your IP address, a cookie, your browser details, or the time of day, so a click cannot be traced back to you. We use these counts to see which books and products readers find useful. Amazon's own handling of your visit is covered by Amazon's privacy notice.</p>
<p><strong>Offer clicks and tagged links.</strong> When you click a link on this site to one of our free assessments, the blog signup, the contact page, or the Calendly booking page, we count which link it was, which page you were on, and where on the page the link sits. When you send the blog signup form or the Quick Check results form, we count that a form was sent and which page led you to it. Some links to this site from LinkedIn, Medium, Substack, and other places end with a short tag that names where the link was posted. If you arrive through one, we count the tag and the page you landed on, then remove the tag from your address bar. To connect a form to the page that led to it, your browser keeps a short note (the page, where the link sat, and the tag) until you close the tab. That note stays in your browser and is not a cookie. We store these counts with the date. We do not store your IP address, a cookie, your browser details, or the time of day, so a count cannot be traced back to you. We use the counts to see which articles and which outlets readers find useful.</p>
<p><strong>Server and security logs.</strong> Cloudflare hosts and protects this site. Like any web host, it processes technical information such as your IP address and browser details to deliver pages, block attacks, and keep the site running.</p>
<p><strong>Fonts.</strong> This site loads its typefaces from Google Fonts. When a page loads, your browser asks Google's servers for the font files, which means Google receives your IP address and basic browser information. Google says it does not use Google Fonts requests to build advertising profiles.</p>
<p><strong>Cookies.</strong> We do not set advertising cookies on this site. Cloudflare may use a strictly necessary security cookie to tell real visitors from automated attacks, and the comment and contact forms use Cloudflare Turnstile, a cookie-free check that stops bots without making you solve a puzzle. The blog signup form and the Quick Check results form load a ClickFunnels script that may set its own cookies and record that the form was viewed and submitted. Calendly and LinkedIn set their own cookies once you go to their sites.</p>
'''),
("Services we rely on", '''
<p>A few outside companies handle parts of how this site and business run. Each has its own privacy policy:</p>
<ul>
<li><strong>Cloudflare</strong>: website hosting, security, email forwarding, cookie-free visit counts, the Turnstile bot check, and storage for blog comments, Amazon link click counts, offer and tagged-link counts, and contact form messages.</li>
<li><strong>Google</strong>: Google Fonts on this site, and Gmail for business email.</li>
<li><strong>Calendly</strong>: scheduling calls.</li>
<li><strong>ClickFunnels</strong>: the blog signup form, the subscriber list, blog update emails, and the Quick Check results form and email.</li>
<li><strong>LinkedIn</strong>: only if you follow a link to John M Pogue's profile.</li>
</ul>
<p>Links to other websites, including the articles cited in our blog, lead to sites we do not control. Their privacy practices are their own.</p>
'''),
("When we share information", '''
<p>We do not sell, rent, or trade personal information. We share it only:</p>
<ul>
<li>with the service providers listed above, so they can do their part;</li>
<li>with your permission, for example when you ask us to coordinate with someone on your team;</li>
<li>when the law requires it, such as a valid subpoena or court order; or</li>
<li>to protect our rights or someone's safety if there is a real threat.</li>
</ul>
'''),
("Client work and AI tools", '''
<p>Our consulting work often involves AI tools. If you become a client, our written agreement with you will spell out how we handle the business information you share for a project, which tools may process it, and how a person reviews the work. We do not put a visitor's emails or booking details into AI tools for any purpose other than replying to and serving that person.</p>
'''),
("How we protect information", '''
<p>We use reasonable administrative and technical safeguards and reputable service providers to protect the information we hold. No website or email system is perfectly secure, so please do not send passwords, full account numbers, or other highly sensitive details by email.</p>
'''),
("Your choices and requests", f'''
<p>You can ask us to tell you what personal information we have about you, correct it, or delete it. Email <a href="mailto:{EMAIL}">{EMAIL}</a> and we will respond within a reasonable time. We may need to confirm who you are first, and we may keep records the law requires us to keep.</p>
<p>You can also block or delete cookies in your browser settings. Because this site does not depend on cookies, it will work the same either way.</p>
'''),
("Children", '''
<p>This site is meant for business owners and organizations. It is not directed to children under 13, and we do not knowingly collect information from them. If you believe a child has sent us personal information, email us and we will delete it.</p>
'''),
("Changes to this policy", f'''
<p>If the way this site works changes, for example if we add a form, a newsletter, or a new analytics tool, we will update this page and the date below. The date at the top always shows the latest version.</p>
'''),
("Contact", f'''
<p>Questions about this policy or your information:</p>
<p>Pogue Digital Solutions, LLC<br>Conroe, Texas<br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
'''),
]

toc = "".join(f'<li><a href="privacy.html#s{i}">{t}</a></li>' for i, (t, _) in enumerate(SECTIONS, 1))
body = "".join(f'<h2 id="s{i}">{t}</h2>\n{h.strip()}\n' for i, (t, h) in enumerate(SECTIONS, 1))

DESC = "How Pogue Digital Solutions, LLC handles information on poguedigitalsolutions.com: the blog signup, blog comments, cookie-free analytics, no advertising cookies, and plain answers about email and Calendly bookings."

jsonld = [json.dumps({
    "@context": "https://schema.org", "@type": "WebPage", "name": "Privacy Policy",
    "url": f"{SITE}/privacy", "description": DESC, "dateModified": UPDATED_ISO,
    "publisher": {"@id": ORG_ID}}, indent=2),
    breadcrumb("Privacy Policy", "privacy.html")]

page = head("Privacy Policy | Pogue Digital Solutions", DESC, "privacy.html", jsonld=jsonld) + header("") + f'''
<section class="on-ink tight" style="padding-top:56px; padding-bottom:64px;">
  {compass_svg()}
  <div class="wrap reveal" style="max-width:820px;">
    <nav aria-label="Breadcrumb" class="crumbs"><a href="index.html">Home</a> / Privacy Policy</nav>
    <span class="eyebrow" style="display:block; margin-top:22px;">Legal</span>
    <h1 style="font-size:clamp(32px,4.6vw,54px); color:#fff; margin-top:14px;">Privacy Policy</h1>
    <p style="font-size:17px; margin-top:18px; max-width:680px;">What this website collects, why, and what you can ask us to do with it.</p>
    <div class="article-meta" style="margin-top:28px;"><span>Last updated <time datetime="{UPDATED_ISO}">{UPDATED}</time></span></div>
  </div>
</section>

<section>
  <div class="wrap">
    <article class="article-body reveal">
<nav class="article-toc" aria-label="On this page"><span class="eyebrow">On this page</span><ol>{toc}</ol></nav>
{body}
    </article>
  </div>
</section>
''' + footer()

open("privacy.html", "w").write(page)
print("privacy.html", len(page))
