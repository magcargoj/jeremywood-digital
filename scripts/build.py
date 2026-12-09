#!/usr/bin/env python3
"""Regenerates the static pages. Run: python3 -I scripts/build.py
Output is committed; GitHub Pages serves the files as they are (no build on deploy)."""
import os, html, json, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://jeremywood.digital"
BD = "jeremywood"  # Buttondown username
BUILT = "2026-12-09"

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
{canon}
<link rel="icon" href="/img/favicon.png" type="image/png">
<link rel="alternate" type="application/rss+xml" title="Jeremy Wood: Notes" href="/notes/feed.xml">
<meta property="og:type" content="{ogtype}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{site}/img/og-image.jpg">
<meta name="twitter:card" content="summary">
<meta name="jw:content-group" content="{group}">
<meta name="jw:slug" content="{slug}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">{ld}</script>
<script src="/assets/track.js"></script>
</head>
<body>
"""
CONSENT = """<div id="consent" role="dialog" aria-label="Analytics consent">I use Google Analytics and PostHog to see which pages get read. Nothing is sold or shared for ads. <a href="/privacy/">Details</a><br><button class="yes">Accept</button><button class="no">Decline</button></div>
"""
FOOT = """<footer>Personal site. Views are my own and do not represent my employer. No client or customer data appears here. <a href="/privacy/">Privacy</a></footer>
""" + CONSENT + "</body>\n</html>\n"
NAV = ('<div class="nav"><a class="brand" href="/">Jeremy Wood</a>'
       '<span><a href="/notes/">Notes</a><a href="/tools/utm/">Tools</a><a href="/about/">About</a></span></div>\n')


def sub_form():
    return f"""<form class="sub" action="https://buttondown.com/api/emails/embed-subscribe/{BD}" method="post">
<p><strong>Get new notes by email.</strong> Occasional, no spam. You will get a confirmation email first.</p>
<input type="email" name="email" placeholder="you@example.com" required aria-label="Email address">
<input type="hidden" value="1" name="embed">
<button type="submit">Subscribe</button>
</form>
"""


POSTS = [
    dict(slug="utm-naming-convention", date="2026-12-09",
         title="A UTM naming convention that survives reporting",
         desc="Lowercase, fixed vocab, and one place to write it down: how to keep UTM data usable in GA4.",
         related=["search-console-vs-ga4", "why-this-site"],
         body="""<p>UTM tags are free text, so small differences split one campaign into several rows. <code>LinkedIn</code>, <code>linkedin</code> and <code>linkedin.com</code> are three sources as far as reporting is concerned.</p>
<h2>The rules I use</h2>
<ul>
<li>Everything lowercase, words separated by hyphens.</li>
<li><code>utm_source</code> is the platform (<code>linkedin</code>, <code>newsletter</code>).</li>
<li><code>utm_medium</code> is the type of channel from a short fixed list (<code>social</code>, <code>email</code>, <code>cpc</code>).</li>
<li><code>utm_campaign</code> names the effort, ideally with a date (<code>notes-launch-2026-12</code>).</li>
<li><code>utm_content</code> tells apart two links inside the same post.</li>
</ul>
<h2>Why the medium matters</h2>
<p>GA4 assigns sessions to default channels using rules on source and medium. A medium that does not match those rules tends to land in Unassigned or Referral, which makes channel reports harder to read.</p>
<h2>Write it down</h2>
<p>Keep the convention and every link you have tagged in one sheet. Checking a link against the sheet before you post it takes seconds. Cleaning up a month of mixed-case data takes much longer.</p>
<p>I made a small <a href="/tools/utm/">UTM link builder</a> that applies these rules, and a <a href="/downloads/utm-tracking-template.csv">CSV template</a> for the tracking sheet.</p>"""),
    dict(slug="search-console-vs-ga4", date="2026-12-08",
         title="Search Console and GA4 will not match, and that is fine",
         desc="Why clicks in Search Console and sessions in GA4 differ, and how to read them side by side.",
         related=["utm-naming-convention", "why-this-site"],
         body="""<p>People often compare Search Console clicks with GA4 sessions and expect equal numbers. They measure different things.</p>
<h2>What each one counts</h2>
<ul>
<li>Search Console counts impressions and clicks on Google Search results, recorded by Google before anyone reaches your site.</li>
<li>GA4 counts sessions after a page loads and its tag runs. Visitors who decline consent, block scripts or leave before load are missing.</li>
</ul>
<h2>Other differences</h2>
<ul>
<li>Search Console data arrives with a delay of about a couple of days.</li>
<li>Some queries are hidden for privacy, so query totals can be lower than the page totals.</li>
<li>One click can produce zero, one or several sessions, depending on redirects and returning visitors.</li>
</ul>
<h2>How to use them together</h2>
<p>Use Search Console for what happens before the click: queries, pages, positions. Use GA4 for what happens after: engagement and conversions. Join them on page URL and date when you want a single view.</p>"""),
    dict(slug="why-this-site", date="2026-12-07",
         title="Why this site is my marketing data practice ground",
         desc="A personal, non-commercial site used to practice with real analytics data.",
         related=["utm-naming-convention", "search-console-vs-ga4"],
         body="""<p>Learning marketing data tools on sample data only goes so far. Real traffic has gaps, odd referrers and consent effects that tutorials skip.</p>
<h2>What this site is for</h2>
<ul>
<li>A small, real source of web analytics and search data to practice on.</li>
<li>A place to try tracking setups, such as event naming, UTM conventions and consent handling, and to see the results.</li>
<li>A record of what I learn, written as short notes.</li>
</ul>
<h2>What it is not</h2>
<p>It is not a business. There are no ads, affiliate links, paid products or client work here, and no customer or employer data. Everything on it is my own personal data and writing.</p>
<p>More about the site is on the <a href="/about/">About page</a>, and what gets collected is described on the <a href="/privacy/">privacy page</a>.</p>"""),
]
BY_SLUG = {p["slug"]: p for p in POSTS}


def ld(obj):
    return json.dumps(obj, separators=(",", ":")).replace("</", "<\\/")


def write(rel, content):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(content)


def page(rel, title, desc, path, body, ogtype="website", group="page", slug="", jsonld=None, noindex=False, nav=True, wrap=True):
    url = SITE + path
    canon = '<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{url}">'
    head = HEAD.format(title=html.escape(title), desc=html.escape(desc), canon=canon, url=url, ogtype=ogtype,
                       site=SITE, group=group, slug=slug, ld=ld(jsonld or {}))
    inner = body
    if wrap:
        inner = '<div class="wrap">\n' + (NAV if nav else "") + body + "</div>\n"
    write(rel, head + inner + FOOT)


# ---------- Home ----------
person = {"@context": "https://schema.org", "@type": "Person", "name": "Jeremy Wood", "url": SITE + "/",
          "jobTitle": "Senior Implementation Architect",
          "sameAs": ["https://www.linkedin.com/in/jeremy-wood-nc", "https://github.com/magcargoj"]}
home_body = """<div class="center"><div class="card">
<img class="avatar" src="/img/avatar.jpg" alt="Jeremy Wood" width="120" height="120">
<h1>Jeremy Wood</h1>
<div class="title">Senior Implementation Architect @ Supermetrics</div>
<div class="links">
<a href="/notes/" class="btn">Notes</a>
<a href="/tools/utm/" class="btn">UTM link builder</a>
<a href="mailto:jeremy@jeremywood.digital" class="btn">jeremy@jeremywood.digital</a>
<a href="https://www.linkedin.com/in/jeremy-wood-nc" class="btn" target="_blank" rel="noopener">LinkedIn</a>
<a href="https://github.com/magcargoj" class="btn" target="_blank" rel="noopener">GitHub</a>
</div>
<p class="fine">Personal site. Views are my own. <a href="/about/">About</a> · <a href="/privacy/">Privacy</a></p>
</div></div>
"""
home_head = HEAD.format(title="Jeremy Wood", desc="Jeremy Wood, Senior Implementation Architect. Notes on marketing data.",
                        canon=f'<link rel="canonical" href="{SITE}/">', url=SITE + "/", ogtype="website", site=SITE,
                        group="home", slug="home", ld=ld(person))
write("index.html", home_head + home_body + CONSENT + "</body>\n</html>\n")

# ---------- Notes index ----------
items = "".join(
    f'<li><a href="/notes/{p["slug"]}/">{html.escape(p["title"])}</a><div class="meta">{p["date"]}</div><div>{html.escape(p["desc"])}</div></li>\n'
    for p in POSTS)
page("notes/index.html", "Notes | Jeremy Wood", "Short notes on marketing data, analytics and tracking.", "/notes/",
     "<h1>Notes</h1>\n<ul class=\"post-list\">\n" + items + "</ul>\n" + sub_form(),
     group="notes-index", slug="notes",
     jsonld={"@context": "https://schema.org", "@type": "Blog", "name": "Jeremy Wood: Notes", "url": SITE + "/notes/"})

# ---------- Posts ----------
for p in POSTS:
    url = f'{SITE}/notes/{p["slug"]}/'
    rel_items = "".join(f'<li><a href="/notes/{s}/">{html.escape(BY_SLUG[s]["title"])}</a></li>' for s in p["related"])
    body = (f'<article>\n<h1>{html.escape(p["title"])}</h1>\n<div class="meta">{p["date"]}</div>\n{p["body"]}\n</article>\n'
            f'<div class="related"><h2>Related notes</h2><ul>{rel_items}</ul></div>\n' + sub_form())
    art = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "description": p["desc"],
           "datePublished": p["date"], "author": {"@type": "Person", "name": "Jeremy Wood", "url": SITE + "/"},
           "mainEntityOfPage": url, "image": SITE + "/img/og-image.jpg"}
    page(f'notes/{p["slug"]}/index.html', p["title"] + " | Jeremy Wood", p["desc"], f'/notes/{p["slug"]}/', body,
         ogtype="article", group="note", slug=p["slug"], jsonld=art)

# ---------- About ----------
about = """<h1>About</h1>
<p>I am Jeremy Wood, a Senior Implementation Architect at Supermetrics. I work with marketing data every day.</p>
<p>This site is my personal learning project. It gives me a small, real source of web analytics and search data to practice with, and a place to write down what I learn. It is not a business and it does not show client or employer data.</p>
<p>The site is built from plain HTML and the source is on <a href="https://github.com/magcargoj/jeremywood-digital" target="_blank" rel="noopener">GitHub</a>.</p>
<p>Get in touch: <a href="mailto:jeremy@jeremywood.digital">jeremy@jeremywood.digital</a> or <a href="https://www.linkedin.com/in/jeremy-wood-nc" target="_blank" rel="noopener">LinkedIn</a>.</p>
"""
page("about/index.html", "About | Jeremy Wood", "About Jeremy Wood and this personal learning site.", "/about/", about,
     group="page", slug="about", jsonld={"@context": "https://schema.org", "@type": "AboutPage", "url": SITE + "/about/"})

# ---------- Privacy ----------
privacy = """<h1>Privacy</h1>
<p>This is a personal site. I collect only basic usage data, and only after you accept the banner.</p>
<h2>What is collected</h2>
<ul>
<li><strong>Google Analytics 4</strong>: page views, approximate location, device and browser type, referrer and UTM tags, and clicks on email and outbound links.</li>
<li><strong>PostHog</strong>: the same kind of page and click data. It is used to compare against Google Analytics.</li>
<li><strong>Newsletter</strong>: if you subscribe, your email address is stored by Buttondown, which sends the confirmation and the emails.</li>
</ul>
<h2>What is not done</h2>
<p>No advertising cookies, no selling or sharing data for ads, and no tracking before you accept. If you decline, neither tool is switched on.</p>
<h2>Your choices</h2>
<p>Your choice is stored in your browser. Clear this site's local storage to be asked again. To unsubscribe, use the link in any newsletter email. For questions or deletion requests, write to <a href="mailto:jeremy@jeremywood.digital">jeremy@jeremywood.digital</a>.</p>
"""
page("privacy/index.html", "Privacy | Jeremy Wood", "What this site collects and why.", "/privacy/", privacy,
     group="page", slug="privacy", jsonld={"@context": "https://schema.org", "@type": "WebPage", "url": SITE + "/privacy/"})

# ---------- Thanks (noindex) ----------
thanks = """<h1>Check your email</h1>
<p>Thanks for subscribing. Buttondown sent you a confirmation email. Click the link in it to finish signing up.</p>
<p><a href="/notes/">Back to the notes</a></p>
"""
page("thanks/index.html", "Thanks | Jeremy Wood", "Thanks for subscribing.", "/thanks/", thanks,
     group="page", slug="thanks", noindex=True)

# ---------- UTM tool ----------
tool = """<h1>UTM link builder</h1>
<p>Builds a tagged link using the <a href="/notes/utm-naming-convention/">naming convention from my notes</a>: lowercase, spaces become hyphens. Nothing you type here is sent anywhere.</p>
<form id="utm" class="tool" onsubmit="return false">
<label>Page URL<input id="u_base" type="url" placeholder="https://jeremywood.digital/notes/" required></label>
<label>Source (platform)<input id="u_source" placeholder="linkedin"></label>
<label>Medium<select id="u_medium"><option>social</option><option>email</option><option>cpc</option><option>referral</option><option>newsletter</option></select></label>
<label>Campaign<input id="u_campaign" placeholder="notes-launch-2026-12"></label>
<label>Content (optional)<input id="u_content" placeholder="post-1"></label>
<label>Term (optional)<input id="u_term" placeholder=""></label>
</form>
<h2>Your link</h2>
<textarea id="u_out" readonly rows="3" aria-label="Tagged link"></textarea>
<p><button id="u_copy" type="button" class="btn-solid">Copy link</button> <span id="u_msg" class="meta"></span></p>
<p>Keep a record of every link you tag. Here is a <a href="/downloads/utm-tracking-template.csv" download>CSV template</a> for that.</p>
<script src="/assets/utm.js"></script>
"""
page("tools/utm/index.html", "UTM link builder | Jeremy Wood", "Build consistently named UTM links: lowercase, hyphenated, copy-ready.", "/tools/utm/", tool,
     group="tool", slug="utm-builder", jsonld={"@context": "https://schema.org", "@type": "WebApplication", "name": "UTM link builder", "url": SITE + "/tools/utm/", "applicationCategory": "BusinessApplication"})

# ---------- 404 ----------
page("404.html", "Page not found | Jeremy Wood", "Page not found.", "/404.html",
     '<h1>Page not found</h1>\n<p><a href="/">Back to the home page</a></p>\n', group="page", slug="404", noindex=True)

# ---------- CSV template ----------
write("downloads/utm-tracking-template.csv",
      "date,channel,page_url,utm_source,utm_medium,utm_campaign,utm_content,full_url,notes\n"
      "2026-12-09,linkedin post,https://jeremywood.digital/notes/,linkedin,social,notes-launch-2026-12,post-1,https://jeremywood.digital/notes/?utm_source=linkedin&utm_medium=social&utm_campaign=notes-launch-2026-12&utm_content=post-1,example row\n"
      "2026-12-16,newsletter,https://jeremywood.digital/notes/,newsletter,email,notes-digest-2026-12,,https://jeremywood.digital/notes/?utm_source=newsletter&utm_medium=email&utm_campaign=notes-digest-2026-12,example row\n")

# ---------- sitemap, robots, feed ----------
urls = [("/", BUILT), ("/notes/", BUILT), ("/about/", BUILT), ("/privacy/", BUILT), ("/tools/utm/", BUILT)] + \
       [(f'/notes/{p["slug"]}/', p["date"]) for p in POSTS]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u, d in urls:
    sm += f"<url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>\n"
sm += "</urlset>\n"
write("sitemap.xml", sm)
write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /thanks/\n\nSitemap: {SITE}/sitemap.xml\n")


def rfc(d):
    return datetime.datetime.strptime(d, "%Y-%m-%d").strftime("%a, %d %b %Y 08:00:00 +0000")


feed = f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>\n<title>Jeremy Wood: Notes</title><link>{SITE}/notes/</link><description>Short notes on marketing data, analytics and tracking.</description>\n'
for p in POSTS:
    feed += f'<item><title>{html.escape(p["title"])}</title><link>{SITE}/notes/{p["slug"]}/</link><guid>{SITE}/notes/{p["slug"]}/</guid><pubDate>{rfc(p["date"])}</pubDate><description>{html.escape(p["desc"])}</description></item>\n'
feed += "</channel></rss>\n"
write("notes/feed.xml", feed)
print("generated")
