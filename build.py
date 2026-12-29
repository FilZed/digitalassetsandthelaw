#!/usr/bin/env python3
"""Build the static site for digitalassetsandthelaw.com.

Usage:  python3 build.py

Reads src/ (style.css, intro.js, links.json, posts.json) and writes the pages into
docs/ (the folder GitHub Pages serves), next to docs/img/. It also writes preview/index.html, a single
page that shows every page of the site in one document, for review.
"""
import hashlib
import json
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "docs"
PREVIEW = ROOT / "preview"

SITE_URL = "https://digitalassetsandthelaw.com"
BOOK_TITLE = "Digital Assets and the Law"
BOOK_SUBTITLE = "Fiat Money in the Era of Digital Currency"
YEAR = 2027
CUSTOM_DOMAIN_LIVE = False

ROUTLEDGE = ("https://www.routledge.com/Digital-Assets-and-the-Law-Fiat-Money-in-the-Era-of-"
             "Digital-Currency/Zatti-Barresi/p/book/9781032192277")
GIAPPICHELLI = "https://www.giappichelli.it/digital-assets-and-the-law-9791221103809"
PREVIEW_URL = "https://books.google.it/books?id=k1XqEAAAQBAJ&lpg=PP1&pg=PP1"
AWARD_URL = "https://www.treasurychina.com/post/17068.html"
EBOOK_DOI = "10.4324/9781003258261"
SCOPUS_EID = "2-s2.0-85184561155"
SCOPUS_URL = "https://www.scopus.com/pages/publications/85184561155"
FLORE_URL = "https://hdl.handle.net/2158/1329672"
OPENALEX_URL = "https://openalex.org/W4390004955"

# slug, file name, label in the menu
NAV = [
    ("home", "index.html", "Home"),
    ("book", "meetthebook.html", "The Book"),
    ("symposium", "symposium.html", "Book Symposium"),
    ("events", "events.html", "Events"),
    ("editors", "meet-the-editors.html", "The Editors"),
    ("social", "linkedin.html", "On LinkedIn"),
]

AUTHORS = [
    "Roman Avdeev", "M. Cecilia del Barrio Arleo", "Aurelia Philine Birne", "Andrea Bracciali",
    "Sangita Gazi", "Gabriella Gimigliano", "Jonas Gross", "Caroline Kleiner", "Shuji Kobayakawa",
    "Ilona Larionova", "Eugenia Macchiavello", "Francesca Mattassoglio", "Franklin Noll",
    "Sebastian Omlor", "Reyes Pala Laguna", "Christian Pfister", "Poonam Puri", "Deyan Radev",
    "Arthur Rossi", "Philipp Sandner †", "David Tercero-Lucas", "Vincenzo Vespri",
]

# Source: Crossref, checked on 28 December 2026.
SYMPOSIUM = [
    ("Hiromi Yamaoka", "Digital Currency and Monetary System", "10.1515/ael-2025-0023"),
    ("Akio Hoshi", "Some Private Law Issues Towards the Introduction of Digital Yen",
     "10.1515/ael-2025-0036"),
    ("Horacio Ortiz", "Central Bank Digital Currencies and the Proliferation of Digital Assets",
     "10.1515/ael-2025-0030"),
    ("Christos V. Gortsos",
     "The European Commission’s Proposal for an EU Regulation “On the Establishment of the "
     "Digital Euro”: Its Provisions on the Legal Tender Status of the Digital Euro and on the "
     "Limits Imposed to Its Use as a Store of Value and as a Means of Payment",
     "10.1515/ael-2025-0053"),
    ("Geoffrey Goodell", "Digital Currency Hardware Wallets and the Essence of Money",
     "10.1515/ael-2025-0057"),
    ("Luca Fantacci and Jacopo Maria Magurno",
     "Cryptocurrencies and the Future of Money as a Public Good", "10.1515/ael-2025-0058"),
]

DESCRIPTIONS = {
    "home": "Digital Assets and the Law: Fiat Money in the Era of Digital Currency "
            "(Routledge-Giappichelli, 2024), edited by Filippo Zatti and Rosa Giovanna Barresi. "
            "The book, its authors, events and the book symposium.",
    "book": "Bibliographic details of Digital Assets and the Law (Routledge-Giappichelli, 2024) "
            "and where to find it: publishers, e-book, libraries and bookshops.",
    "symposium": "The book symposium on Digital Assets and the Law in Accounting, Economics, and "
                 "Law: A Convivium (De Gruyter): six contributions, with links.",
    "events": "Events and presentations of Digital Assets and the Law, edited by Filippo Zatti "
              "and Rosa Giovanna Barresi.",
    "editors": "Filippo Zatti and Rosa Giovanna Barresi, editors of Digital Assets and the Law "
               "(Routledge-Giappichelli, 2024).",
    "social": "LinkedIn posts by authors and institutions about Digital Assets and the Law.",
}

TITLES = {
    "home": f"{BOOK_TITLE}: {BOOK_SUBTITLE}",
    "book": f"The Book | {BOOK_TITLE}",
    "symposium": f"Book Symposium | {BOOK_TITLE}",
    "events": f"Events | {BOOK_TITLE}",
    "editors": f"The Editors | {BOOK_TITLE}",
    "social": f"On LinkedIn | {BOOK_TITLE}",
}


def versioned(name):
    """A file name followed by a short fingerprint of its content.

    Browsers keep style sheets and scripts in their cache; the fingerprint changes whenever
    the file changes, so visitors always get the current one.
    """
    source = SRC / name if (SRC / name).exists() else OUT / name
    return f"{name}?v={hashlib.sha256(source.read_bytes()).hexdigest()[:10]}"


def ext(url, text):
    """An external link."""
    return f'<a href="{escape(url, quote=True)}" rel="noopener">{text}</a>'


def page_home(href):
    authors = "\n".join(f"      <li>{escape(a)}</li>" for a in AUTHORS)
    return f"""
  <div class="wrap">
    <section class="hero">
      <div>
        <p class="kicker">Routledge-Giappichelli Studies in Law · 2024</p>
        <h1>{BOOK_TITLE}</h1>
        <p class="lead">{BOOK_SUBTITLE}</p>
        <p>Edited by Filippo Zatti and Rosa Giovanna Barresi</p>
        <div class="actions">
          <a class="button" href="{href('book')}">Meet the book</a>
          {ext(PREVIEW_URL, 'Book preview').replace('<a ', '<a class="button ghost" ')}
        </div>
      </div>
      <img class="cutout" src="img/book-cover-cutout.webp" width="740" height="1200"
           alt="The printed volume Digital Assets and the Law: Fiat Money in the Era of Digital Currency">
    </section>

    <section class="feature" aria-labelledby="chinese-title">
      <img src="img/chinese-cover.webp" width="720" height="1022" loading="lazy"
           alt="Cover of the Chinese edition, published by China Financial Publishing House">
      <div>
      <p class="kicker" id="chinese-title">Now in Chinese</p>
      <p class="feature-title" lang="zh-Hans">数字资产与法律</p>
      <p class="feature-sub" lang="zh-Hans">数字货币时代的法定货币</p>
      <p>The volume has been translated into simplified Chinese by Huang Xiwei
        (<span lang="zh-Hans">黄希韦</span>) and published by China Financial Publishing House
        (<span lang="zh-Hans">中国金融出版社</span>), Beijing, 2025.</p>
      <p class="feature-award">One of the ten Books of the Year 2025 in finance according to
        {ext(AWARD_URL, 'TreasuryChina')} (<span lang="zh-Hans">财资一家</span>).</p>
      <p><a class="button light" href="{href('book')}#chinese-edition">About the Chinese edition</a></p>
      </div>
    </section>

    <aside class="notice" aria-labelledby="notice-title">
      <p class="kicker" id="notice-title">Book Symposium</p>
      <p>Six contributions discussing the volume are now online in
        <cite>Accounting, Economics, and Law: A Convivium</cite>.</p>
      <p><a href="{href('symposium')}">Read the symposium</a></p>
    </aside>

    <section class="review" aria-labelledby="review-title">
      <h2 id="review-title">Reviews</h2>
      <figure>
        <blockquote>“… a valuable contribution to the understanding of a topic that […]
          should be better known.”</blockquote>
        <figcaption>Filippo Annunziata (Bocconi University), book review,
          <cite>European Law Review</cite>, (2025) 50 E.L. Rev. 234–236</figcaption>
      </figure>
      <figure>
        <blockquote>“… a commendable contribution to the academic literature on digital
          currencies.”</blockquote>
        <figcaption>Pier Mario Lupinu (University of Glasgow), book review, <cite>Banking &amp; Finance Law Review</cite>,
          (2024) 40(3) BFLR ({ext('https://doi.org/10.2139/ssrn.6802299', 'text on SSRN')})</figcaption>
      </figure>
    </section>

    <section aria-labelledby="authors-title">
      <h2 id="authors-title">The authors</h2>
      <ul class="authors">
{authors}
      </ul>
    </section>

    <section aria-labelledby="editors-title">
      <h2 id="editors-title">From the editors</h2>
      <div class="quotes">
        <figure>
          <blockquote>“Currency definition complexities grow with DLT advancements.
            Sovereignty's role in defining it poses unprecedented challenges.”</blockquote>
          <figcaption>Filippo Zatti, co-editor</figcaption>
        </figure>
        <figure>
          <blockquote>“New challenges in the payment sector: The future of money after central
            bank digital currencies, instant payments, and stablecoins.”</blockquote>
          <figcaption>Rosa Giovanna Barresi, co-editor</figcaption>
        </figure>
      </div>
      <p><a href="{href('editors')}">About the editors</a></p>
    </section>
  </div>"""


def long_date(iso):
    """2026-12-29 -> 29 December 2026"""
    months = ("January February March April May June July August September October "
              "November December").split()
    year, month, day = iso.split("-")
    return f"{int(day)} {months[int(month) - 1]} {year}"


def source_class(name):
    """Each source keeps its own colour in both charts (see style.css)."""
    return "src-" + name.lower().replace(" ", "-")


def citations_panel():
    """Citation counts as small bar charts; every value is also written as text."""
    data = json.loads((SRC / "citations.json").read_text(encoding="utf-8"))
    top = max(s["count"] for s in data["sources"])
    rows = "\n".join(
        f"""          <li>{ext(s['url'], escape(s['name']))}
            <span class="bar"><span class="{source_class(s['name'])}" style="width: {100 * s['count'] / top:.1f}%"></span></span>
            <strong>{s['count']}</strong></li>""" for s in data["sources"])
    dated = [s for s in data["sources"] if s.get("years")]
    undated = [escape(s["name"]) for s in data["sources"] if not s.get("years")]
    all_years = [int(y) for s in dated for y in s["years"]]
    years = [str(y) for y in range(min(all_years), max(all_years) + 1)][-6:]
    peak = max(n for s in dated for n in s["years"].values())
    cols = "\n".join(
        '          <li><span class="group">' + "".join(
            f"""<span class="item"><strong><span class="sr">{escape(s['name'])}: </span>{n}</strong>"""
            f"""<span class="col {source_class(s['name'])}" style="height: {5 * n / peak:.2f}rem"></span></span>"""
            for s in dated for n in [s["years"].get(y, 0)]) + f"</span><span>{y}</span></li>"
        for y in years)
    no_years = f" No yearly figures for {' and '.join(undated)}." if undated else ""
    by_date = {}
    for s in data["sources"]:
        by_date.setdefault(s["checked"], []).append(escape(s["name"]))
    checked = long_date(data["sources"][0]["checked"]) if len(by_date) == 1 else "; ".join(f"{' and '.join(names)}, {long_date(day)}"
                        for day, names in sorted(by_date.items(), reverse=True))
    return f"""<section class="cites" aria-labelledby="cites-title">
        <h2 id="cites-title">Citations of the book</h2>
        <h3>By database</h3>
        <ul class="cite-rows">
{rows}
        </ul>
        <h3>By year</h3>
        <ul class="cite-years">
{cols}
        </ul>
        <p>Last checked: {checked}. Each database covers different publications,
          so the totals differ. Citations of single chapters are not included.{no_years}</p>
      </section>"""


def page_book(href):
    groups = json.loads((SRC / "links.json").read_text(encoding="utf-8"))
    # On the old page the e-book link sat under "Libraries".
    by_name = {g["group"]: g for g in groups}
    libraries = by_name["Libraries"]["items"]
    ebook = [i for i in libraries if i["name"].startswith("Taylor")]
    by_name["Libraries"]["items"] = [i for i in libraries if i not in ebook]
    by_name["eBook"]["items"] = [{"name": "Taylor & Francis eBooks", "url": i["url"]} for i in ebook]

    sections = []
    for g in groups:
        items = "\n".join(
            "      <li>" + (ext(i["url"], escape(i["name"])) if i["url"] else escape(i["name"])) + "</li>"
            for i in g["items"])
        gid = "links-" + g["group"].lower()
        sections.append(f"""
    <section aria-labelledby="{gid}">
      <h2 id="{gid}">{escape(g['group'])}</h2>
      <ul class="links">
{items}
      </ul>
    </section>""")
    return f"""
  <div class="wrap">
    <section class="hero top">
      <div>
        <p class="kicker">The book</p>
        <h1>{BOOK_TITLE}</h1>
        <p class="lead">{BOOK_SUBTITLE}</p>
        <dl class="biblio">
          <dt>Editors</dt><dd>Filippo Zatti and Rosa Giovanna Barresi</dd>
          <dt>Series</dt><dd>Routledge-Giappichelli Studies in Law</dd>
          <dt>Year</dt><dd>2024</dd>
          <dt>ISBN</dt><dd>978-1-032-19227-7 (hardback)<br>978-1-032-19235-2 (paperback)<br>
            978-1-003-25826-1 (e-book)<br>979-12-211-0380-9 (Giappichelli)</dd>
          <dt>E-book DOI</dt><dd>{ext('https://doi.org/' + EBOOK_DOI, EBOOK_DOI)}</dd>
          <dt>Scopus ID</dt><dd>{ext(SCOPUS_URL, SCOPUS_EID)}</dd>
          <dt>Record</dt><dd>{ext(FLORE_URL, 'University of Florence research archive (FLORE)')}</dd>
        </dl>
      </div>
      <div class="aside">
      <img class="cutout" src="img/book-spine-cutout.webp?v=2" width="1066" height="872"
           alt="The printed volume lying open: back cover, spine and front cover">
      {citations_panel()}
      </div>
    </section>
    <section class="edition" aria-labelledby="chinese-edition">
      <img src="img/chinese-cover.webp" width="720" height="1022" loading="lazy"
           alt="Cover of the Chinese edition, published by China Financial Publishing House">
      <div>
      <h2 id="chinese-edition">Chinese edition</h2>
      <p>A translation into simplified Chinese was published in 2025.</p>
      <dl class="biblio">
        <dt>Title</dt><dd lang="zh-Hans">数字资产与法律 : 数字货币时代的法定货币</dd>
        <dt>Translator</dt><dd>Huang Xiwei (<span lang="zh-Hans">黄希韦</span>)</dd>
        <dt>Publisher</dt><dd>China Financial Publishing House (<span lang="zh-Hans">中国金融出版社</span>), Beijing</dd>
        <dt>Year</dt><dd>2025</dd>
        <dt>ISBN</dt><dd>978-7-5220-2743-2</dd>
        <dt>Recognition</dt><dd>One of the ten Books of the Year 2025 in finance according to
          {ext(AWARD_URL, 'TreasuryChina')} (<span lang="zh-Hans">财资一家</span>), November 2025</dd>
        <dt>Record</dt><dd>{ext('https://hdl.handle.net/2158/1502238', 'University of Florence research archive (FLORE)')}</dd>
      </dl>
      </div>
    </section>
    <section class="review" aria-labelledby="reviews">
      <h2 id="reviews">Reviews</h2>
      <figure>
        <blockquote>“… a valuable contribution to the understanding of a topic that […]
          should be better known.”</blockquote>
        <figcaption>Filippo Annunziata (Bocconi University), book review,
          <cite>European Law Review</cite>, (2025) 50 E.L. Rev. 234–236</figcaption>
      </figure>
      <figure>
        <blockquote>“… a commendable contribution to the academic literature on digital
          currencies.”</blockquote>
        <figcaption>Pier Mario Lupinu (University of Glasgow), book review, <cite>Banking &amp; Finance Law Review</cite>,
          (2024) 40(3) BFLR ({ext('https://doi.org/10.2139/ssrn.6802299', 'text on SSRN')})</figcaption>
      </figure>
    </section>
{''.join(sections)}
  </div>"""


def page_symposium(href):
    items = "\n".join(f"""      <li>
        <span class="title">{escape(title)}</span>
        <span class="meta">{escape(author)} · {ext('https://doi.org/' + doi, 'https://doi.org/' + doi)}</span>
      </li>""" for author, title, doi in SYMPOSIUM)
    return f"""
  <div class="wrap narrow">
    <p class="kicker">Accounting, Economics, and Law: A Convivium</p>
    <h1>Book Symposium</h1>
    <p class="lead"><cite>Accounting, Economics, and Law: A Convivium</cite> (De Gruyter) is
      hosting a book symposium on <cite>{BOOK_TITLE}: {BOOK_SUBTITLE}</cite>.</p>
    <p>Six contributions from scholars and practitioners in law, economics, central banking and
      computer science discuss the volume. They are available online ahead of print.</p>
    <h2>The contributions</h2>
    <ul class="refs">
{items}
    </ul>
    <p>The editors' response to the symposium is forthcoming in the same journal.</p>
  </div>"""


def page_events(href):
    return f"""
  <div class="wrap">
    <p class="kicker">Events</p>
    <h1>Events</h1>

    <h2>Upcoming</h2>
    <p>No events are scheduled at the moment. In the meantime, see the
      <a href="{href('symposium')}">book symposium</a>.</p>

    <h2>Past</h2>
    <article class="event">
      <img src="img/uzh-lecture-2024.jpg" width="1200" height="675"
           alt="Poster of the UZH Blockchain Center Lecture Series FS24: Digital Currency Revolution or Involution?, with Filippo Zatti and Rosa Giovanna Barresi, 12 March 2024">
      <div>
        <h3>Book launch: “Digital Currency Revolution or Involution?”</h3>
        <p><time datetime="2024-03-12T18:15">Tuesday 12 March 2024, 18:15–19:30</time><br>
          UZH Blockchain Center Lecture Series FS24, Rämistrasse 71, 8006 Zürich</p>
        <p>It all began with an idea - the Summer of 2021 saw our book proposal accepted. Our
          mission was to bring together distinguished scholars from around the world and
          collaborate like an orchestra. During this lecture we explored themes from the book
          that examine the dual nature of digital currencies, debating whether these innovations
          represent a revolutionary leap forward for global finance or an involution that
          complicates legal, economic, and societal frameworks.</p>
        <p>The session was led by Professor Claudio J. Tessone and included a discussion on
          CBDCs and stablecoins and a Q&amp;A with participants.</p>
        <p>{ext('https://uzh.mediaspace.cast.switch.ch/media/Digital+Currency+Revolution+or+InvolutionF/0_vpx54i3l', 'Watch the recording')}
          · {ext('https://www.blockchain.uzh.ch/digital-currency-revolution-or-involution/', 'Event page at UZH')}</p>
      </div>
    </article>
  </div>"""


def page_editors(href):
    photos = [
        ("photo-limerick-1.jpg", "The editors with a contributor, each holding a copy of the book, at the University of Limerick"),
        ("photo-limerick-2.jpg", "The editors and a contributor in front of the University of Limerick Foundation plaque"),
        ("photo-limerick-dinner.jpg", "The editors with a colleague holding the book, at a dinner in Limerick"),
        ("photo-zurich-1.jpg", "The editors with a colleague after the lecture at the UZH Blockchain Center"),
        ("photo-zurich-2.jpg", "The editors holding the book at the UZH Blockchain Center"),
        ("photo-rome-campus.jpg", "One of the editors with a colleague holding the book in a lecture room in Rome"),
        ("photo-rome-terrace.jpg", "One of the editors and a colleague with the book on a terrace in Rome"),
    ]
    gallery = "\n".join(
        f'      <img src="img/{f}" alt="{escape(alt, quote=True)}" loading="lazy">' for f, alt in photos)
    return f"""
  <div class="wrap">
    <p class="kicker">The editors</p>
    <h1>Meet the editors</h1>
    <div class="editors">
      <div class="editor">
        <img src="img/editor-zatti.jpg" width="499" height="499" alt="Portrait of Filippo Zatti">
        <h2>Filippo Zatti</h2>
        <p>Associate Professor at the University of Florence, Italy.</p>
        <p>{ext('https://it.linkedin.com/in/filippozatti', 'LinkedIn profile')} ·
          {ext('https://www.amazon.com/author/filippozatti', 'Author page')}</p>
      </div>
      <div class="editor">
        <img src="img/editor-barresi.jpg" width="739" height="739" alt="Portrait of Rosa Giovanna Barresi">
        <h2>Rosa Giovanna Barresi</h2>
        <p>Adjunct Professor at the University of Florence, Italy.</p>
        <p>{ext('https://www.linkedin.com/in/barresilaw/', 'LinkedIn profile')}</p>
      </div>
    </div>

    <h2 id="contact">Contact</h2>
    <p>To get in touch with the editors, please write to them through their profiles:
      {ext('https://it.linkedin.com/in/filippozatti', 'Filippo Zatti on LinkedIn')} ·
      {ext('https://www.linkedin.com/in/barresilaw/', 'Rosa Giovanna Barresi on LinkedIn')}.</p>

    <h2>With colleagues and friends</h2>
    <p class="narrow">We want to distribute the photos we captured of our colleagues and friends
      who have contributed to and continue to contribute to the book. The wider our outreach, the
      more we can raise awareness about the future of money among the individuals who are
      directly impacted: everyone…</p>
    <div class="gallery">
{gallery}
    </div>
  </div>"""


def page_social(href):
    posts = json.loads((SRC / "posts.json").read_text(encoding="utf-8"))
    items = "\n".join(
        f"      <li>{ext(p['url'], 'Post by ' + escape(p['name']))}</li>" for p in posts)
    return f"""
  <div class="wrap narrow">
    <p class="kicker">On LinkedIn</p>
    <h1>LinkedIn posts</h1>
    <p class="lead">What authors and institutions wrote about the book.</p>
    <ul class="refs">
{items}
    </ul>
  </div>"""


PAGES = {
    "home": page_home, "book": page_book, "symposium": page_symposium,
    "events": page_events, "editors": page_editors, "social": page_social,
}


def header(href, current):
    links = "\n".join(
        f'        <li><a href="{href(slug)}"' + (' aria-current="page"' if slug == current else "")
        + f">{label}</a></li>" for slug, _, label in NAV)
    return f"""<a class="skip" href="#content">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{href('home')}">{BOOK_TITLE}</a>
    <nav class="site-nav" aria-label="Main">
      <ul>
{links}
      </ul>
    </nav>
  </div>
</header>"""


FOOTER = f"""<footer class="site-footer">
  <div class="wrap">
    <p>© {YEAR} Filippo Zatti and Rosa Giovanna Barresi. <cite>{BOOK_TITLE}</cite> is published
      by <a href="{ROUTLEDGE}" rel="noopener">Routledge</a> and
      <a href="{GIAPPICHELLI}" rel="noopener">Giappichelli</a>.</p>
  </div>
</footer>"""

# Opening video of the home page; src/intro.js shows it and takes it away after 30 seconds.
def intro():
    # The names scroll in a band at the foot of the opening screen. The list is written twice
    # so that the band can loop without a gap; it is hidden from screen readers because the
    # same names are listed on the page itself.
    names = "".join(f"<span>{escape(a)}</span>" for a in AUTHORS)
    return f"""<div class="intro" id="intro" hidden
     style="background-image: url('{versioned('media/hero-poster.jpg')}')">
  <video autoplay muted loop playsinline preload="auto" poster="{versioned('media/hero-poster.jpg')}" aria-hidden="true">
    <source src="{versioned('media/hero.mp4')}" type="video/mp4">
  </video>
  <div class="intro-text">
    <p class="intro-kicker">Routledge-Giappichelli Studies in Law · 2024</p>
    <p class="intro-title">{BOOK_TITLE}</p>
    <p class="intro-sub">{BOOK_SUBTITLE}</p>
    <p class="intro-pitch">Twenty-two authors on central bank digital currencies, stablecoins
      and the law of money. Edited by Filippo Zatti and Rosa Giovanna Barresi.</p>
    <p class="intro-news"><strong>New:</strong> the Chinese edition (Beijing, 2025) and a book
      symposium in <cite>Accounting, Economics, and Law: A Convivium</cite>.</p>
    <button type="button">Explore the book</button>
    <div class="intro-progress" aria-hidden="true"><span></span></div>
  </div>
  <div class="intro-names" aria-hidden="true"><div>{names}{names}</div></div>
</div>
<script type="module" src="{versioned('intro.js')}"></script>
"""


BOOK_JSONLD = json.dumps({
    "@context": "https://schema.org",
    "@type": "Book",
    "name": f"{BOOK_TITLE}: {BOOK_SUBTITLE}",
    "editor": [{"@type": "Person", "name": "Filippo Zatti"},
               {"@type": "Person", "name": "Rosa Giovanna Barresi"}],
    "publisher": [{"@type": "Organization", "name": "Routledge"},
                  {"@type": "Organization", "name": "Giappichelli"}],
    "datePublished": "2024",
    "isbn": ["9781032192277", "9781032192352", "9781003258261", "9791221103809"],
    "identifier": [
        {"@type": "PropertyValue", "propertyID": "DOI", "value": EBOOK_DOI},
        {"@type": "PropertyValue", "propertyID": "Scopus EID", "value": SCOPUS_EID},
    ],
    "sameAs": [f"https://doi.org/{EBOOK_DOI}", FLORE_URL, OPENALEX_URL],
    "inLanguage": "en",
    "url": SITE_URL + "/",
    "image": SITE_URL + "/img/book-cover.jpg",
}, indent=2)


def build_site():
    files = {slug: name for slug, name, _ in NAV}

    def href(slug):
        return "./" if slug == "home" else files[slug]

    for name in ("style.css", "intro.js"):
        (OUT / name).write_text((SRC / name).read_text(encoding="utf-8"), encoding="utf-8")
    for slug, name, _ in NAV:
        canonical = SITE_URL + "/" + ("" if slug == "home" else name)
        jsonld = (f'\n<script type="application/ld+json">\n{BOOK_JSONLD}\n</script>'
                  if slug == "home" else "")
        html = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(TITLES[slug])}</title>
<meta name="description" content="{escape(DESCRIPTIONS[slug], quote=True)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(TITLES[slug], quote=True)}">
<meta property="og:description" content="{escape(DESCRIPTIONS[slug], quote=True)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE_URL}/img/book-cover.jpg">
<link rel="stylesheet" href="{versioned('style.css')}">{jsonld}
</head>
<body>
{intro() if slug == "home" else ""}{header(href, slug)}
<main id="content">{PAGES[slug](href)}
</main>
{FOOTER}
</body>
</html>
"""
        (OUT / name).write_text(html, encoding="utf-8")

    urls = "\n".join(
        f"  <url><loc>{SITE_URL}/{'' if slug == 'home' else name}</loc></url>" for slug, name, _ in NAV)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "\n</urlset>\n",
        encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n",
                                    encoding="utf-8")
    # The CNAME file tells GitHub Pages to serve the site on the book's own domain.
    # It is written only once the domain has been pointed to GitHub.
    if CUSTOM_DOMAIN_LIVE:
        (OUT / "CNAME").write_text("digitalassetsandthelaw.com\n", encoding="utf-8")
    elif (OUT / "CNAME").exists():
        (OUT / "CNAME").unlink()
    (OUT / ".nojekyll").write_text("", encoding="utf-8")


def build_preview():
    """One document with every page, switched by the #name in the address."""
    def href(slug):
        return "#" + slug

    PREVIEW.mkdir(exist_ok=True)
    if (PREVIEW / "img").exists():
        shutil.rmtree(PREVIEW / "img")
    shutil.copytree(OUT / "img", PREVIEW / "img")
    views = "\n".join(
        f'<div class="view" id="view-{slug}" hidden>\n{header(href, slug)}\n'
        f'<main>{PAGES[slug](href)}\n</main>\n</div>' for slug, _, _ in NAV)
    css = (SRC / "style.css").read_text(encoding="utf-8")
    html = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Preview: {BOOK_TITLE}</title>
<meta name="claude:search" content="Preview of the rebuilt website for the book Digital Assets and the Law. It shows the six pages of the site (home, the book, book symposium, events, editors, LinkedIn posts) in one document, switched from the menu. A plain academic layout in dark teal with serif headings.">
<style>
{css}
.preview-bar {{ background: #fff3cd; color: #4d3b00; font-size: 0.85rem; padding: 0.4rem 1.25rem; text-align: center; }}
</style>
</head>
<body>
<div class="preview-bar">Preview for review. Not yet online.</div>
{views}
{FOOTER}
<script>
const views = [...document.querySelectorAll('.view')];
function show() {{
  const name = location.hash.slice(1);
  const target = document.getElementById('view-' + name) || views[0];
  views.forEach(v => {{ v.hidden = v !== target; }});
  window.scrollTo(0, 0);
}}
addEventListener('hashchange', show);
show();
</script>
</body>
</html>
"""
    (PREVIEW / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    build_site()
    build_preview()
    print("Built", len(NAV), "pages in", OUT, "and the preview in", PREVIEW)
