"""Builds the Endeavour clinic static site from one shared layout.
Run: python3 build.py   (writes into ./endeavour-site)
Placeholders are wrapped in <span class="ph">…</span> so they're easy to find (grep 'class="ph').
"""
import json, pathlib

OUT = pathlib.Path(__file__).parent
SITE = "https://www.endeavourmindbody.in"  # PLACEHOLDER domain (from proposal example)
WA = "918879992413"
WA_LINK = f"https://wa.me/{WA}?text=Hello%2C%20I%20would%20like%20to%20book%20an%20appointment%20at%20Endeavour%20Mind%20%26%20Body%20Clinic."
TEL = "tel:+918879992413"
PHONE = "+91 88799 92413"

def ph(t):  # inline placeholder
    return f'<span class="ph">{t}</span>'

def img(t, h=None):
    style = f' style="min-height:{h}px"' if h else ""
    return f'<div class="ph-img"{style}>📷 {t}</div>'

ICON = {
    "wa": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3z"/></svg>',
    "call": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>',
    "mind": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M9 3a4 4 0 0 0-4 4v.5A3.5 3.5 0 0 0 3 11a3.5 3.5 0 0 0 2 3.2V15a4 4 0 0 0 4 4h1V3H9zm6 0a4 4 0 0 1 4 4v.5a3.5 3.5 0 0 1 2 3.5 3.5 3.5 0 0 1-2 3.2V15a4 4 0 0 1-4 4h-1V3h1z"/></svg>',
    "leaf": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.5 19 2c1 2 2 4.2 2 8 0 5.5-4.8 10-10 10z"/><path d="M2 21c0-3 1.9-5.4 5.1-6"/></svg>',
    "spark": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 3v4M12 17v4M3 12h4M17 12h4M5.6 5.6l2.8 2.8M15.6 15.6l2.8 2.8M5.6 18.4l2.8-2.8M15.6 8.4l2.8-2.8"/></svg>',
    "hands": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 21s-7-4.4-9.5-9A5.5 5.5 0 0 1 12 6a5.5 5.5 0 0 1 9.5 6c-2.5 4.6-9.5 9-9.5 9z"/></svg>',
    "video": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="2" y="6" width="14" height="12" rx="2"/><path d="m22 8-6 4 6 4V8z"/></svg>',
    "lock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 22s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/></svg>',
    "cal": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 6h18M3 12h18M3 18h18"/></svg>',
}

NAV = [
    ("index.html", "Home"),
    ("about.html", "About Dr. Jadyar"),
    ("#services", "Services", [
        ("counselling.html", "Counselling & Psychotherapy"),
        ("hypnotherapy-nlp.html", "Hypnotherapy & NLP"),
        ("ayurvedic-consultation.html", "Ayurvedic Consultation"),
        ("holistic-wellness.html", "Holistic Wellness"),
        ("online-sessions.html", "Online Sessions"),
    ]),
    ("first-visit.html", "Your First Visit"),
    ("faqs.html", "FAQs"),
    ("contact.html", "Contact"),
]

def nav_html():
    out = []
    for item in NAV:
        if len(item) == 3:
            sub = "".join(f'<a href="{h}">{t}</a>' for h, t in item[2])
            out.append(f'<div class="has-sub"><a href="counselling.html" aria-haspopup="true">{item[1]} ▾</a><div class="sub">{sub}</div></div>')
        else:
            out.append(f'<a href="{item[0]}">{item[1]}</a>')
    out.append(f'<a class="btn btn-primary nav-cta" href="book.html">{ICON["cal"]} Book Appointment</a>')
    return "".join(out)

TIMINGS_SHORT = "10am–1pm &amp; 6pm–9pm · By appointment"

def layout(slug, title, desc, body, schema=None, noindex=False):
    schema_tag = f'<script type="application/ld+json">{json.dumps(schema, indent=1)}</script>' if schema else ""
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}
<link rel="canonical" href="{SITE}/{'' if slug=='index.html' else slug}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE}/assets/img/og-image.jpg">
<link rel="icon" href="assets/img/logo-placeholder.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/style.css">
<!-- PLACEHOLDER: Google Analytics 4 tag goes here at launch -->
{schema_tag}
</head>
<body class="show-ph">
<a href="#main" class="sr-only" style="position:absolute;left:-9999px">Skip to content</a>
<div class="topbar"><div class="container">
  <span>Shop No. 4, Vaidya Building, Old Mumbai Road, Charai, Thane (W) · {TIMINGS_SHORT}</span>
  <span><a href="{TEL}">{PHONE}</a></span>
</div></div>
<header class="site-header"><div class="container">
  <a class="brand" href="index.html">
    <img src="assets/img/logo-placeholder.svg" alt="Endeavour Mind &amp; Body Clinic logo">
    <span class="brand-text"><strong>ENDEAVOUR</strong><span>Mind &amp; Body Clinic</span></span>
  </a>
  <button class="menu-toggle" aria-label="Open menu" aria-expanded="false">{ICON["menu"]}</button>
  <nav class="nav" aria-label="Main">{nav_html()}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="site-footer"><div class="container">
  <div class="footer-grid">
    <div>
      <a class="brand" href="index.html"><img src="assets/img/logo-placeholder.svg" alt=""><span class="brand-text"><strong style="color:#fff">ENDEAVOUR</strong><span style="color:#9fd3e2">Mind &amp; Body Clinic</span></span></a>
      <p style="margin-top:1rem">Care for the mind and body, under one roof — near Thane station. Counselling, Ayurvedic care and supportive therapies with Dr. Amey Jadyar.</p>
    </div>
    <div><h4>Services</h4><ul>
      <li><a href="counselling.html">Counselling &amp; Psychotherapy</a></li>
      <li><a href="hypnotherapy-nlp.html">Hypnotherapy &amp; NLP</a></li>
      <li><a href="ayurvedic-consultation.html">Ayurvedic Consultation</a></li>
      <li><a href="holistic-wellness.html">Holistic Wellness</a></li>
      <li><a href="online-sessions.html">Online Sessions</a></li>
    </ul></div>
    <div><h4>Clinic</h4><ul>
      <li><a href="book.html">Book Appointment</a></li>
      <li><a href="about.html">About Dr. Jadyar</a></li>
      <li><a href="first-visit.html">Your First Visit</a></li>
      <li><a href="faqs.html">FAQs</a></li>
      <li><a href="privacy-policy.html">Privacy Policy</a></li>
      <li><a href="disclaimer.html">Disclaimer</a></li>
    </ul></div>
    <div><h4>Visit &amp; contact</h4><ul>
      <li>Shop No. 4, Vaidya Building, Ground Floor, Old Mumbai Road, Charai, Thane (W) 400601</li>
      <li><a href="{TEL}">{PHONE}</a> (call / WhatsApp)</li>
      <li><a href="mailto:care@endeavourmindbody.in">{ph("care@endeavourmindbody.in")}</a></li>
      <li>10am–1pm &amp; 6pm–9pm · {ph("Working days")}</li>
    </ul></div>
  </div>
  <div class="footer-crisis">If you are in crisis or thinking of harming yourself, please call the <strong>Tele-MANAS</strong> helpline <a href="tel:14416">14416</a> (free, 24×7) or go to the nearest hospital emergency department. This clinic is not an emergency service.</div>
  <div class="footer-bottom">
    <span>© 2026 Endeavour Mind &amp; Body Clinic. Dr. Amey Jadyar, B.A.M.S. · {ph("MCIM Reg. No. ______")}</span>
    <span>Website by <a href="https://www.brevx.in" target="_blank" rel="noopener">Brevx</a></span>
  </div>
</div></footer>
<div class="sticky-actions">
  <a class="wa" href="{WA_LINK}" target="_blank" rel="noopener" aria-label="Message on WhatsApp">{ICON["wa"]}</a>
  <a class="call" href="{TEL}" aria-label="Call the clinic">{ICON["call"]}</a>
</div>
<div class="ph-legend">Yellow = waiting for client details <button data-hide-ph>Hide</button></div>
<script src="assets/js/main.js"></script>
<script src="assets/js/booking.js"></script>
</body>
</html>"""

def page_hero(crumb, eyebrow, h1, lead, extra=""):
    return f"""<section class="page-hero"><div class="container">
  <div class="breadcrumb"><a href="index.html">Home</a> / {crumb}</div>
  <span class="eyebrow">{eyebrow}</span>
  <h1>{h1}</h1>
  <p class="lead">{lead}</p>
  {extra}
</div></section>"""

def cta_band(h="Ready to take the first step?", p="Book a time online in under a minute, or send a private WhatsApp message."):
    return f"""<section><div class="container"><div class="cta-band">
  <div><h2>{h}</h2><p style="margin:0">{p}</p></div>
  <div class="btn-row" style="margin:0;justify-content:flex-end">
    <a class="btn btn-wa" href="book.html">{ICON["cal"]} Book appointment</a>
    <a class="btn btn-outline" href="{WA_LINK}" target="_blank" rel="noopener">{ICON["wa"]} WhatsApp us</a>
  </div>
</div></div></section>"""

def btns(primary_wa=True):
    return f"""<div class="btn-row">
  <a class="btn btn-primary" href="book.html">{ICON["cal"]} Book appointment</a>
  <a class="btn btn-wa" href="{WA_LINK}" target="_blank" rel="noopener">{ICON["wa"]} WhatsApp</a>
  <a class="btn btn-outline" href="{TEL}">{ICON["call"]} Call</a>
</div>"""

def card(icon, h, p, link=None, cls=""):
    more = f'<a class="more" href="{link}">Learn more</a>' if link else ""
    return f'<div class="card {cls}"><div class="icon">{ICON[icon]}</div><h3>{h}</h3><p>{p}</p>{more}</div>'

def faq_block(items):
    return '<div class="faq">' + "".join(f"<details><summary>{q}</summary><div><p>{a}</p></div></details>" for q, a in items) + "</div>"

def service_section(blocks):
    """blocks: list of (h, p)"""
    return '<div class="grid grid-2">' + "".join(f'<div class="card"><h3>{h}</h3><p>{p}</p></div>' for h, p in blocks) + "</div>"

CLINIC_SCHEMA = {
    "@context": "https://schema.org",
    "@type": "MedicalClinic",
    "name": "Endeavour Mind & Body Clinic",
    "url": SITE,
    "telephone": "+91-8879992413",
    "image": f"{SITE}/assets/img/og-image.jpg",
    "address": {"@type": "PostalAddress", "streetAddress": "Shop No. 4, Vaidya Building, Ground Floor, Old Mumbai Road, Charai",
                "addressLocality": "Thane West", "addressRegion": "Maharashtra", "postalCode": "400601", "addressCountry": "IN"},
    "geo": {"@type": "GeoCoordinates", "latitude": "PLACEHOLDER", "longitude": "PLACEHOLDER"},
    "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"], "opens": "10:00", "closes": "13:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"], "opens": "18:00", "closes": "21:00"}],
    "medicalSpecialty": ["Psychiatric", "Ayurvedic"],
    "employee": {"@type": "Person", "name": "Dr. Amey Jadyar", "honorificPrefix": "Dr.", "jobTitle": "Ayurvedic Physician & Counsellor"},
}

# Common FAQ content (reused on FAQ page and home)
FAQS = [
    ("Do I need a referral to book a session?", "No. You can book directly by WhatsApp or phone. If you have reports or prescriptions from another doctor, please bring them along."),
    ("Is what I share kept confidential?", "Yes. What you discuss stays between you and Dr. Jadyar. The only exceptions are the ones the law requires, such as a serious risk to your safety or someone else's, and these are explained in your first session."),
    ("How long is a session?", f"A first consultation usually takes about {ph('60')} minutes. Follow-up sessions take about {ph('45')} minutes."),
    ("What are the fees?", f"{ph('Fee details or “Fees are shared when you book”')}. You'll always know the fee before your session."),
    ("Can I come with a family member?", "Yes. You're welcome to bring someone you trust. For counselling, part of the session may be one-to-one so you can speak freely."),
    ("Do you see children and teenagers?", f"{ph('Yes / No — age range to confirm')}. For anyone under 18, a parent or guardian needs to give consent and attend the first visit."),
    ("Do you offer online sessions?", f"{ph('Yes, by video call on request / Not at present')}. See the Online Sessions page for details."),
    ("Is hypnotherapy safe? Will I lose control?", "Hypnotherapy is a guided state of focused relaxation. You stay aware and in control throughout, and you can stop at any time. It is used alongside, not instead of, medical care."),
    ("Will I have to stop my current medicines?", "No. Never stop or change medicines prescribed by another doctor without speaking to that doctor. Dr. Jadyar will ask what you're taking so your care fits together safely."),
    ("How many sessions will I need?", "It depends on what you've come for. After the first session, you'll get an honest idea of a plan, and you can review it together at any time."),
    ("Is this clinic suitable for an emergency?", "No. If you or someone you know is in danger, call 112, go to the nearest hospital, or call the Tele-MANAS helpline on 14416 (free, 24×7)."),
    ("Where exactly is the clinic?", f"Shop No. 4, Vaidya Building (ground floor), Old Mumbai Road, Charai, Thane (W) — about {ph('__ minutes')} walk from Thane station. Directions are on the Contact page."),
    ("Is there parking?", ph("Parking details to confirm")),
]

PAGES = {}

# ------------------------------------------------------------------ HOME
PAGES["index.html"] = dict(
    title="Endeavour Mind & Body Clinic | Counselling & Ayurvedic Care in Thane West",
    desc="Counselling, Ayurvedic consultation, hypnotherapy & NLP with Dr. Amey Jadyar at Charai, Thane (W), near Thane station. Book privately on WhatsApp.",
    schema=CLINIC_SCHEMA,
    body=f"""
<section class="hero"><div class="container hero-grid">
  <div>
    <span class="eyebrow">Charai · Thane West · Near Thane station</span>
    <h1>Care for the mind and body, under one roof.</h1>
    <p class="lead">Counselling, Ayurvedic care and supportive therapies with Dr. Amey Jadyar — in a calm, private clinic where your first conversation is easy.</p>
    {btns()}
    <div class="hero-badges">
      <span class="badge">Private &amp; confidential</span>
      <span class="badge">By appointment</span>
      <span class="badge">10am–1pm · 6pm–9pm</span>
    </div>
  </div>
  <div class="hero-card">
    {img("Photo of Dr. Amey Jadyar at the clinic", 360)}
    <div class="caption"><strong>Dr. Amey Jadyar</strong><span class="muted small">B.A.M.S. (Mumbai) · M.A. (Clinical Psychology) · {ph("Reg. No.")}</span></div>
  </div>
</div></section>

<section class="bg-white"><div class="container">
  <div class="section-head center">
    <span class="eyebrow">How we can help</span>
    <h2>You don't have to have it all figured out</h2>
    <p class="lead">People often come to us when something has been weighing on them for a while. Some of the things we help with:</p>
  </div>
  <div class="concern-list" style="justify-content:center">
    <span>Stress &amp; burnout</span><span>Anxiety &amp; worry</span><span>Low mood</span><span>Sleep problems</span>
    <span>Relationship difficulties</span><span>Exam &amp; work pressure</span><span>Habits &amp; smoking</span>
    <span>Confidence &amp; fears</span><span>Lifestyle &amp; digestion</span><span>{ph("+ concerns Dr. Jadyar sees most")}</span>
  </div>
</div></section>

<section id="services"><div class="container">
  <div class="section-head">
    <span class="eyebrow">Our services</span>
    <h2>Medical care first, with supportive therapies alongside</h2>
  </div>
  <div class="grid grid-4">
    {card("mind","Counselling &amp; Psychotherapy","Talk through stress, anxiety, low mood and life changes in a safe, structured space.","counselling.html","teal")}
    {card("spark","Hypnotherapy &amp; NLP","Guided techniques people use for habits, confidence, fears and stopping smoking.","hypnotherapy-nlp.html")}
    {card("leaf","Ayurvedic Consultation","General and lifestyle care rooted in Ayurveda, with clear advice on when to see a specialist.","ayurvedic-consultation.html","teal")}
    {card("hands","Holistic Wellness","Reiki, acupressure and other complementary therapies — alongside, never instead of, medical care.","holistic-wellness.html")}
  </div>
</div></section>

<section class="bg-white"><div class="container doctor">
  {img("Portrait of Dr. Amey Jadyar", 380)}
  <div>
    <span class="eyebrow">Meet your doctor</span>
    <h2>Dr. Amey Jadyar</h2>
    <p class="muted">B.A.M.S. (Mumbai) · M.A. (Clinical Psychology)</p>
    <p>{ph("2–3 sentences in Dr. Jadyar's own words: why he started Endeavour, the kind of people he helps, and how he works with them. To be written from the kickoff call.")}</p>
    <ul class="quals">
      <li>Registered with the Maharashtra Council of Indian Medicine — {ph("Reg. No. ______")}</li>
      <li>Trained in {ph("hypnotherapy, NLP, Reiki, acupressure — certifying bodies to confirm")}</li>
      <li>{ph("Years of practice / languages spoken (English, Marathi, Hindi?)")}</li>
    </ul>
    <a class="btn btn-outline" href="about.html">More about Dr. Jadyar</a>
  </div>
</div></section>

<section><div class="container">
  <div class="section-head center"><span class="eyebrow">How a visit works</span><h2>Four simple steps</h2></div>
  <div class="steps">
    <div class="step"><h3>Message or call</h3><p class="muted">Send a WhatsApp or call. You only need to share your name and a good time — no details about your concern.</p></div>
    <div class="step"><h3>Pick a time</h3><p class="muted">We'll confirm a slot in the morning (10–1) or evening (6–9) that suits you.</p></div>
    <div class="step"><h3>First session</h3><p class="muted">A relaxed conversation about what's going on, your health history and what you'd like to change.</p></div>
    <div class="step"><h3>Your plan</h3><p class="muted">An honest suggestion of next steps — which you're always free to question or change.</p></div>
  </div>
  <p class="center" style="margin-top:1.6rem"><a href="first-visit.html">What to expect at your first visit →</a></p>
</div></section>

<section class="bg-teal-soft"><div class="container">
  <div class="section-head center"><span class="eyebrow">Patient experiences</span><h2>What people say</h2>
  <p class="muted small">Real Google reviews will appear here once the clinic's Google profile is live. No reviews are invented.</p></div>
  <div class="grid grid-3">
    <div class="review"><div class="stars">★★★★★</div><p>{ph("Google review text #1 (with permission)")}</p><footer>{ph("First name, Google review")}</footer></div>
    <div class="review"><div class="stars">★★★★★</div><p>{ph("Google review text #2")}</p><footer>{ph("First name, Google review")}</footer></div>
    <div class="review"><div class="stars">★★★★★</div><p>{ph("Google review text #3")}</p><footer>{ph("First name, Google review")}</footer></div>
  </div>
  <p class="center" style="margin-top:1.4rem"><a class="btn btn-outline" href="#" title="PLACEHOLDER: Google review link">Read all reviews on Google {ph("(link)")}</a></p>
</div></section>

<section class="bg-white"><div class="container split">
  <div>
    <span class="eyebrow">Visit us</span>
    <h2>Near Thane station, on Old Mumbai Road</h2>
    <p>Shop No. 4, Vaidya Building, Ground Floor, Old Mumbai Road, Charai, Thane (W) 400601</p>
    <table class="timings">
      <tr><td>Morning</td><td>10:00 am – 1:00 pm</td></tr>
      <tr><td>Evening</td><td>6:00 pm – 9:00 pm</td></tr>
      <tr><td>Days</td><td>{ph("Mon–Sat? Sunday closed?")}</td></tr>
    </table>
    <p class="small muted" style="margin-top:.8rem">All visits are by appointment.</p>
    {btns()}
  </div>
  <div class="map-frame">{img("Google Map embed — paste the iframe from the Google Business Profile here", 360)}</div>
</div></section>

<section><div class="container">
  <div class="section-head"><span class="eyebrow">Common questions</span><h2>Before you book</h2></div>
  {faq_block(FAQS[:4])}
  <p><a href="faqs.html">See all FAQs →</a></p>
</div></section>
{cta_band()}
""")

# ------------------------------------------------------------------ ABOUT
PAGES["about.html"] = dict(
    title="About Dr. Amey Jadyar | Endeavour Mind & Body Clinic, Thane",
    desc="Dr. Amey Jadyar, B.A.M.S. (Mumbai), M.A. (Clinical Psychology) — qualifications, registration and approach to care at Endeavour Mind & Body Clinic, Thane (W).",
    schema={"@context":"https://schema.org","@type":"Physician","name":"Dr. Amey Jadyar","medicalSpecialty":"Ayurvedic",
            "worksFor":{"@type":"MedicalClinic","name":"Endeavour Mind & Body Clinic"},"telephone":"+91-8879992413"},
    body=page_hero("About", "Meet your doctor", "Dr. Amey Jadyar",
        "B.A.M.S. (Mumbai) · M.A. (Clinical Psychology) — founder of Endeavour Mind &amp; Body Clinic, Thane (W).") + f"""
<section class="bg-white"><div class="container doctor">
  {img("Professional portrait of Dr. Jadyar (client to supply)", 420)}
  <div>
    <h2>My approach</h2>
    <p>{ph("Paragraph 1 — Why Dr. Jadyar combines Ayurvedic medicine and psychology; what he believes about treating the mind and body together.")}</p>
    <p>{ph("Paragraph 2 — What a patient can expect from him: listening, practical steps, no judgement, honest referral when something needs a specialist.")}</p>
    <p>{ph("Paragraph 3 — Languages spoken, years in practice, anything personal he's comfortable sharing.")}</p>
  </div>
</div></section>

<section><div class="container grid grid-2">
  <div class="card">
    <h3>Qualifications</h3>
    <ul class="quals">
      <li>B.A.M.S. — {ph("University / college, year")}</li>
      <li>M.A. in Clinical Psychology — {ph("University, year")}</li>
      <li>{ph("Any other degree or diploma")}</li>
    </ul>
  </div>
  <div class="card">
    <h3>Registration</h3>
    <ul class="quals">
      <li>Maharashtra Council of Indian Medicine — {ph("Reg. No. ______")}</li>
      <li>{ph("Rehabilitation Council of India (CRR No.) — only if registered; otherwise remove this line")}</li>
    </ul>
    <p class="small muted">Registration numbers can be checked on the councils' public registers.</p>
  </div>
  <div class="card">
    <h3>Training &amp; certificates</h3>
    <ul class="quals">
      <li>Hypnotherapy — {ph("certifying body, year")}</li>
      <li>Neuro-Linguistic Programming (NLP) — {ph("certifying body, year")}</li>
      <li>Karuna Reiki — {ph("level, teacher/body")}</li>
      <li>Acupressure — {ph("certifying body")}</li>
    </ul>
  </div>
  <div class="card">
    <h3>At the clinic</h3>
    {img("Clinic interior / consultation room photo", 220)}
  </div>
</div></section>
{cta_band("Would you like to speak with Dr. Jadyar?")}
""")

# ------------------------------------------------------------------ SERVICE PAGES
def service_page(slug, title, desc, crumb, eyebrow, h1, lead, intro_h, intro_p, blocks_h, blocks, expect, disclaimer, faqs):
    PAGES[slug] = dict(title=title, desc=desc, schema=None, body=
        page_hero(crumb, eyebrow, h1, lead, btns()) + f"""
<section class="bg-white"><div class="container split">
  <div><h2>{intro_h}</h2>{intro_p}</div>
  {img(f"Calm photo for {crumb} (stock until clinic photos arrive)", 320)}
</div></section>
<section><div class="container">
  <div class="section-head"><h2>{blocks_h}</h2></div>
  {service_section(blocks)}
</div></section>
<section class="bg-white"><div class="container split" style="align-items:start">
  <div><h2>What a session is like</h2>{expect}</div>
  <div>
    <h2>Questions</h2>
    {faq_block(faqs)}
  </div>
</div></section>
<section style="padding-top:0" class="bg-white"><div class="container"><div class="notice {'green' if 'Ayur' in crumb else ''}">{disclaimer}</div></div></section>
{cta_band()}
""")

service_page("counselling.html",
    "Counselling & Psychotherapy in Thane West | Endeavour Mind & Body Clinic",
    "Private counselling for stress, anxiety, low mood, sleep, relationships and exam stress at Charai, Thane (W). Book a confidential session on WhatsApp.",
    "Counselling &amp; Psychotherapy", "Counselling", "Counselling &amp; Psychotherapy in Thane West",
    "A private, unhurried space to talk about what's been weighing on you — and to work out practical next steps together.",
    "Talking helps more than people expect",
    "<p>Counselling is a structured conversation with a trained professional. It gives you time to understand what you're feeling, why, and what you can do about it.</p><p>You don't need a diagnosis to come in. Many people book simply because they've felt \"not themselves\" for a while.</p>",
    "Common reasons people come in",
    [("Stress &amp; burnout","Feeling stretched thin by work, home or both — tired, irritable, unable to switch off."),
     ("Anxiety &amp; worry","Racing thoughts, constant \"what ifs\", restlessness, or physical signs like a pounding heart."),
     ("Low mood","Losing interest in things you used to enjoy, feeling flat, tearful or hopeless."),
     ("Sleep problems","Trouble falling asleep, waking often, or waking up tired even after a full night."),
     ("Relationships","Conflict with a partner or family, communication breaking down, or going through a separation."),
     ("Exam &amp; career stress","Pressure before exams or interviews, fear of failure, or uncertainty about the future.")],
    "<p>Your first session is mostly listening. Dr. Jadyar will ask about what's been happening, your health and your daily life. Together you'll agree on what you'd like to work on.</p><p>Later sessions may include talking techniques, simple exercises to practise between sessions, and regular check-ins on how you're doing.</p><p><strong>Sessions:</strong> about " + ph("45–60") + " minutes · in person or " + ph("online") + "</p>",
    "<strong>Please note:</strong> counselling supports wellbeing and coping. It is not an emergency service. If you are thinking of harming yourself, call <strong>Tele-MANAS 14416</strong> (free, 24×7) or go to the nearest hospital. Where a psychiatric assessment or medication may help, you'll be referred to a psychiatrist.",
    [("Will anyone else know I came?","No. Your visit and what you discuss are kept confidential."),
     ("Do I have to talk about everything at once?","Not at all. You set the pace and share only what you're ready to.")])

service_page("hypnotherapy-nlp.html",
    "Hypnotherapy & NLP in Thane | Endeavour Mind & Body Clinic",
    "Hypnotherapy and Neuro-Linguistic Programming (NLP) at Charai, Thane (W) for habits, confidence, fears and quitting smoking. What it is, safety, and what a session is like.",
    "Hypnotherapy &amp; NLP", "Supportive therapy", "Hypnotherapy &amp; NLP",
    "Guided relaxation and practical mind techniques that many people use to change habits and build confidence.",
    "What are hypnotherapy and NLP?",
    "<p><strong>Hypnotherapy</strong> uses guided relaxation to bring you into a calm, focused state. In that state, it can be easier to work on unhelpful habits and reactions. You stay aware and in control throughout.</p><p><strong>Neuro-Linguistic Programming (NLP)</strong> is a set of techniques that look at how your thoughts, words and actions connect, and offer practical ways to respond differently.</p>",
    "What people use them for",
    [("Habits","Nail-biting, overeating, procrastination and other patterns that are hard to break alone."),
     ("Quitting smoking","Support with cravings and motivation, alongside other quit-smoking help."),
     ("Confidence","Public speaking, interviews, exams or social situations."),
     ("Fears &amp; phobias","Everyday fears such as flying, heights or injections."),
     ("Relaxation","Learning to calm your body and mind when stress builds up."),
     (ph("Other uses Dr. Jadyar offers"), ph("Short description"))],
    "<p>The first session starts with a conversation about what you'd like to change. Dr. Jadyar will explain what will happen before anything begins.</p><p>You'll sit comfortably while he guides you into relaxation. Afterwards you'll talk through how it felt. Most people describe it as deeply restful.</p><p><strong>Sessions:</strong> about " + ph("60") + " minutes · " + ph("typical number of sessions") + "</p>",
    "<strong>Safety:</strong> hypnotherapy and NLP are complementary approaches. They are not a substitute for medical or psychiatric treatment, and results vary from person to person. They may not be suitable for people with some conditions, such as psychosis or certain types of epilepsy — please mention your health history at booking.",
    [("Can I be made to do something against my will?","No. You remain aware and in control, and can open your eyes and stop at any time."),
     ("What if I can't be hypnotised?","Everyone relaxes differently. Dr. Jadyar will adapt the approach, and NLP techniques don't need hypnosis at all.")])

service_page("ayurvedic-consultation.html",
    "Ayurvedic Consultation in Thane West | Dr. Amey Jadyar, B.A.M.S.",
    "Ayurvedic consultation with Dr. Amey Jadyar (B.A.M.S.) at Charai, Thane (W) for general health and lifestyle concerns. What to expect and when to see a specialist.",
    "Ayurvedic Consultation", "Ayurveda", "Ayurvedic Consultation",
    "General and lifestyle care rooted in Ayurveda, from a registered B.A.M.S. doctor.",
    "Care that looks at your whole routine",
    "<p>An Ayurvedic consultation looks at your symptoms together with your diet, sleep, digestion, stress and daily routine. Advice is practical and fits your life.</p><p>Dr. Jadyar is a registered Ayurvedic physician (B.A.M.S.). " + ph("Confirm: does he prescribe Ayurvedic medicines at the clinic?") + "</p>",
    "Common concerns",
    [("Digestion","Acidity, bloating, irregular appetite and similar everyday complaints."),
     ("Sleep &amp; energy","Feeling tired, poor sleep, or low energy through the day."),
     ("Lifestyle advice","Diet, routine and seasonal guidance based on your constitution."),
     ("Stress-related symptoms","Headaches, tension and other symptoms linked with stress."),
     (ph("Concern 5"), ph("Short description")),
     (ph("Concern 6"), ph("Short description"))],
    "<p>Dr. Jadyar will ask about your symptoms, health history, current medicines and daily habits, and may do a simple examination.</p><p>You'll leave with clear advice and, where appropriate, " + ph("an Ayurvedic prescription") + ". Please bring any reports or prescriptions you have.</p>",
    "<strong>When to see a specialist:</strong> if you have chest pain, breathlessness, sudden weakness, high fever, or any serious or worsening symptom, please see a hospital or specialist doctor straight away. Do not stop medicines prescribed by another doctor without consulting them.",
    [("Can I take Ayurvedic medicine with my regular medicines?","Please tell Dr. Jadyar about everything you take. He will advise what is safe, and when to check with your other doctor."),
     ("Do I need to bring reports?","If you have recent blood tests or prescriptions, bring them — it helps.")])

service_page("holistic-wellness.html",
    "Holistic Wellness: Reiki, Acupressure & More | Endeavour, Thane",
    "Complementary therapies at Endeavour Mind & Body Clinic, Thane (W): Karuna Reiki, acupressure and other relaxation-based approaches, offered alongside medical care.",
    "Holistic Wellness", "Complementary therapies", "Holistic Wellness",
    "Gentle, relaxation-based therapies offered alongside — never instead of — medical care.",
    "Supportive, not a replacement",
    "<p>Some people find that complementary therapies help them relax and feel more balanced. At Endeavour, these are offered as an addition to medical and counselling care, never as a replacement.</p><p>" + ph("Final list of therapies to show — confirm with Dr. Jadyar at kickoff. Suggested to show only those with a certificate.") + "</p>",
    "Therapies offered",
    [("Karuna Reiki","A gentle, hands-on or hands-near relaxation practice. Many people find it calming."),
     ("Acupressure","Firm pressure on specific points of the body, often used for relaxation and tension relief."),
     (ph("Therapy 3 (e.g. Energy medicine)"), ph("Plain description, no health claims")),
     (ph("Therapy 4"), ph("Plain description, no health claims"))],
    "<p>Sessions are calm and quiet. You stay fully clothed. Dr. Jadyar will explain each step before he begins and check you're comfortable throughout.</p><p><strong>Sessions:</strong> about " + ph("30–45") + " minutes</p>",
    "<strong>Important:</strong> these complementary therapies are not a substitute for diagnosis or treatment by a qualified doctor. They are not intended to diagnose, treat or cure any disease. Please continue any treatment your doctor has prescribed.",
    [("Can I combine these with counselling?","Yes. Many people book them alongside counselling sessions."),
     ("Is there any preparation?","Wear comfortable clothes and avoid a heavy meal just before the session.")])

# ------------------------------------------------------------------ FIRST VISIT
PAGES["first-visit.html"] = dict(
    title="Your First Visit | Endeavour Mind & Body Clinic, Thane",
    desc="What happens at your first visit to Endeavour Mind & Body Clinic: how to book, what the first session is like, confidentiality, fees and what to bring.",
    schema=None,
    body=page_hero("Your First Visit", "New patients", "Your first visit",
        "Feeling a little nervous is completely normal. Here's exactly what to expect, so there are no surprises.") + f"""
<section class="bg-white"><div class="container">
  <div class="steps">
    <div class="step"><h3>Book</h3><p class="muted">WhatsApp or call {PHONE}. Share your name and a preferred time — nothing more.</p></div>
    <div class="step"><h3>Arrive</h3><p class="muted">Come 5 minutes early. The clinic is on the ground floor of Vaidya Building, Old Mumbai Road.</p></div>
    <div class="step"><h3>Talk</h3><p class="muted">A relaxed conversation, at your pace, about what brought you in.</p></div>
    <div class="step"><h3>Plan</h3><p class="muted">You'll agree on next steps together, with no pressure to commit.</p></div>
  </div>
</div></section>
<section><div class="container grid grid-3">
  <div class="card teal"><div class="icon">{ICON["lock"]}</div><h3>Confidentiality</h3><p>What you share stays between you and Dr. Jadyar, except where the law requires otherwise — for example, a serious risk to someone's safety. This is explained at the start.</p></div>
  <div class="card"><div class="icon">{ICON["hands"]}</div><h3>Fees</h3><p>{ph("First consultation ₹____ · Follow-up ₹____")}<br>{ph("— or — Fees are shared when you book.")}<br>Payment by {ph("cash / UPI")}.</p></div>
  <div class="card teal"><div class="icon">{ICON["leaf"]}</div><h3>What to bring</h3><p>Any recent reports or prescriptions, a list of medicines you take, and a family member if you'd like company.</p></div>
</div></section>
<section class="bg-white"><div class="container split">
  <div>
    <h2>Questions people often ask before coming in</h2>
    {faq_block([FAQS[0], FAQS[2], FAQS[4], FAQS[9]])}
  </div>
  {img("Photo of clinic entrance / signboard so patients recognise it", 360)}
</div></section>
{cta_band()}
""")

# ------------------------------------------------------------------ ONLINE SESSIONS
PAGES["online-sessions.html"] = dict(
    title="Online Counselling Sessions | Endeavour Mind & Body Clinic",
    desc="Video consultations with Dr. Amey Jadyar from Endeavour Mind & Body Clinic, Thane. How online sessions work, privacy and booking.",
    schema=None,
    body=page_hero("Online Sessions", "From home", "Online sessions",
        "Can't come to Thane? Talk to Dr. Jadyar by private video call from wherever you are.",
        f'<div class="notice" style="max-width:640px">{ph("If the clinic does NOT offer online sessions, this page becomes “For families &amp; parents” (proposal p.3). Confirm at kickoff.")}</div>') + f"""
<section class="bg-white"><div class="container grid grid-3">
  {card("video","How it works",f"Book on WhatsApp, and you'll get a link for a {ph('Google Meet / Zoom / WhatsApp video')} call at your time.", None, "teal")}
  {card("lock","Private &amp; secure","Join from a quiet, private room. Sessions are never recorded.")}
  {card("hands","Who it suits","People who live far away, travel often, or feel more comfortable starting from home.", None, "teal")}
</div></section>
<section><div class="container split">
  <div>
    <h2>Before your online session</h2>
    <ul>
      <li>Use a phone or laptop with a working camera and microphone</li>
      <li>Check your internet connection and charge your device</li>
      <li>Find a quiet, private space where you won't be overheard</li>
      <li>Keep a glass of water and a notebook nearby</li>
    </ul>
    <p><strong>Fees &amp; payment:</strong> {ph("Online fee ₹____, paid by UPI before the session")}</p>
  </div>
  <div class="notice crisis">Online sessions are not suitable for emergencies. If you are in crisis, call <strong>Tele-MANAS 14416</strong> or <strong>112</strong>.</div>
</div></section>
{cta_band("Book an online session")}
""")

# ------------------------------------------------------------------ FAQS
PAGES["faqs.html"] = dict(
    title="FAQs | Endeavour Mind & Body Clinic, Thane",
    desc="Answers to common questions about counselling, hypnotherapy, Ayurvedic consultation, fees, confidentiality and booking at Endeavour Mind & Body Clinic, Thane (W).",
    schema={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a.replace('<span class="ph">','').replace('</span>','')}} for q,a in FAQS]},
    body=page_hero("FAQs", "Help", "Frequently asked questions",
        "If your question isn't here, send us a WhatsApp — we're happy to help.") + f"""
<section class="bg-white"><div class="container" style="max-width:860px">
  {faq_block(FAQS)}
  <p class="small muted">{ph("Final list: 12–15 questions, confirmed with Dr. Jadyar. Answers above are drafts.")}</p>
</div></section>
{cta_band("Still have a question?")}
""")

# ------------------------------------------------------------------ CONTACT
PAGES["contact.html"] = dict(
    title="Contact & Book | Endeavour Mind & Body Clinic, Charai, Thane (W)",
    desc="Book an appointment at Endeavour Mind & Body Clinic, Shop No. 4, Vaidya Building, Old Mumbai Road, Charai, Thane (W). WhatsApp or call +91 88799 92413.",
    schema=CLINIC_SCHEMA,
    body=page_hero("Contact", "Book an appointment", "Contact &amp; book",
        "Book online in under a minute, or reach us on WhatsApp or phone. You don't need to explain your concern to book.") + f"""
<section class="bg-white"><div class="container split" style="align-items:start">
  <div class="form-card">
    <h2 style="font-size:1.6rem">Three ways to book</h2>
    <div class="side-card" style="margin-top:1rem">
      <h3>1. Book online</h3>
      <p class="muted">Pick a date and a free time slot. You'll get a booking ID straight away, and an email confirmation if you add your email address.</p>
      <a class="btn btn-primary" href="book.html">{ICON["cal"]} Book appointment</a>
    </div>
    <div class="side-card">
      <h3>2. WhatsApp</h3>
      <p class="muted">Send your name and a good time. No need to explain your concern.</p>
      <a class="btn btn-wa" href="{WA_LINK}" target="_blank" rel="noopener">{ICON["wa"]} WhatsApp {PHONE}</a>
    </div>
    <div class="side-card" style="margin-bottom:0">
      <h3>3. Call</h3>
      <p class="muted">During clinic hours: 10am–1pm and 6pm–9pm.</p>
      <a class="btn btn-outline" href="{TEL}">{ICON["call"]} Call {PHONE}</a>
    </div>
  </div>
  <div>
    <h2 style="font-size:1.6rem">Visit the clinic</h2>
    <p><strong>Endeavour Mind &amp; Body Clinic</strong><br>Shop No. 4, Vaidya Building, Ground Floor,<br>Old Mumbai Road, Charai, Thane (W) 400601</p>
    <p><a href="{TEL}">{PHONE}</a> (call / WhatsApp)<br><a href="mailto:care@endeavourmindbody.in">{ph("care@endeavourmindbody.in")}</a></p>
    <table class="timings">
      <tr><td>Morning</td><td>10:00 am – 1:00 pm</td></tr>
      <tr><td>Evening</td><td>6:00 pm – 9:00 pm</td></tr>
      <tr><td>Days</td><td>{ph("Mon–Sat")}</td></tr>
      <tr><td>Holidays</td><td>{ph("Closed / by appointment")}</td></tr>
    </table>
    <div class="map-frame" style="margin-top:1.4rem">{img("Google Map iframe (from Google Business Profile)", 300)}</div>
    <h3 style="margin-top:1.6rem">Walking from Thane station</h3>
    <p>{ph("Step-by-step walking directions from Thane station (West exit) with landmarks — approx. __ minutes.")}</p>
  </div>
</div></section>
<section style="padding-top:0" class="bg-white"><div class="container"><div class="notice crisis"><strong>In an emergency</strong>, don't wait for a reply. Call <strong>112</strong>, go to the nearest hospital, or call the Tele-MANAS helpline <strong>14416</strong> (free, 24×7).</div></div></section>
""")

# ------------------------------------------------------------------ BOOK
SERVICE_OPTS = ["Counselling & Psychotherapy", "Hypnotherapy & NLP", "Ayurvedic Consultation", "Holistic Wellness", "Not sure yet"]
PAGES["book.html"] = dict(
    title="Book an Appointment | Endeavour Mind & Body Clinic, Thane (W)",
    desc="Book an appointment online with Dr. Amey Jadyar at Endeavour Mind & Body Clinic, Charai, Thane (W). Choose a date and time; get confirmation by email and WhatsApp.",
    schema=None,
    body=page_hero("Book Appointment", "Online booking", "Book an appointment",
        "Choose a date and a free time slot. It takes under a minute, and you don't need to share any health details.") + f"""
<section class="bg-white"><div class="container book-grid">
  <div class="form-card">
    <div class="demo-banner" id="demo-banner" hidden><strong>Demo mode:</strong> the booking system isn't connected yet, so nothing is sent or saved. (Set <code>API_URL</code> in assets/js/booking.js.)</div>
    <form id="booking-form" novalidate>
      <div class="form-step"><b>1</b> What would you like to book?</div>
      <div class="field"><label for="b-service">Service</label>
        <select id="b-service" name="service">{"".join(f'<option>{o.replace("&","&amp;")}</option>' for o in SERVICE_OPTS)}</select></div>
      <div class="field"><label>Session type</label>
        <div class="choice-row">
          <label class="choice"><input type="radio" name="mode" value="At the clinic" checked><span>At the clinic</span></label>
          <label class="choice"><input type="radio" name="mode" value="Online (video)"><span>Online (video) {ph("if offered")}</span></label>
        </div></div>

      <div class="form-step"><b>2</b> Choose a date and time</div>
      <div class="field"><label for="b-date">Date</label><input type="date" id="b-date" name="date" required>
        <div class="error" id="e-date">Please choose a date.</div></div>
      <div id="slot-box" aria-live="polite"></div>
      <div id="slot-msg">Pick a date to see available times.</div>
      <div class="error" id="e-time">Please choose a time slot.</div>

      <div class="form-step"><b>3</b> Your details</div>
      <div class="field-row">
        <div class="field"><label for="b-name">Full name</label><input id="b-name" name="name" autocomplete="name" required>
          <div class="error" id="e-name">Please enter your name.</div></div>
        <div class="field"><label for="b-mobile">Mobile (WhatsApp)</label><input id="b-mobile" name="mobile" type="tel" inputmode="tel" autocomplete="tel" placeholder="10-digit number" required>
          <div class="error" id="e-mobile">Please enter a valid 10-digit mobile number.</div></div>
      </div>
      <div class="field"><label for="b-email">Email <span class="opt">(optional — for your email confirmation)</span></label><input id="b-email" name="email" type="email" autocomplete="email">
        <div class="error" id="e-email">Please enter a valid email address.</div></div>
      <input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
      <label class="consent"><input type="checkbox" id="b-consent">
        <span>I agree that Endeavour Mind &amp; Body Clinic may store these details and contact me by WhatsApp, phone or email about my appointment. I've read the <a href="privacy-policy.html">Privacy Policy</a>.</span></label>
      <div class="error" id="e-consent" style="margin-top:-.8rem;margin-bottom:1rem">Please tick the consent box to continue.</div>
      <button class="btn btn-primary" id="b-submit" type="submit">Confirm booking request</button>
      <div id="form-msg" role="alert"></div>
      <p class="form-note">Please don't include health details. You can share those privately at your session.</p>
    </form>
  </div>
  <aside>
    <div class="side-card">
      <h3>What happens next</h3>
      <ol>
        <li>You get a <strong>booking ID</strong> on screen straight away.</li>
        <li>If you gave an email, a <strong>confirmation email</strong> arrives within a minute.</li>
        <li>The clinic is notified and <strong>confirms on WhatsApp</strong> {ph("within a few hours")} during clinic hours.</li>
        <li>You get a <strong>reminder</strong> the evening before.</li>
      </ol>
    </div>
    <div class="side-card">
      <h3>Clinic timings</h3>
      <table class="timings">
        <tr><td>Morning</td><td>10:00 am – 1:00 pm</td></tr>
        <tr><td>Evening</td><td>6:00 pm – 9:00 pm</td></tr>
        <tr><td>Days</td><td>{ph("Mon–Sat")}</td></tr>
      </table>
    </div>
    <div class="side-card">
      <h3>Prefer to talk?</h3>
      <p class="muted">WhatsApp or call us and we'll book it for you.</p>
      <div class="btn-row" style="margin-top:.6rem"><a class="btn btn-wa" href="{WA_LINK}" target="_blank" rel="noopener">{ICON["wa"]} WhatsApp</a><a class="btn btn-outline" href="{TEL}">{ICON["call"]} Call</a></div>
    </div>
    <div class="notice crisis">Online booking is not for emergencies. If you are in crisis, call <strong>Tele-MANAS 14416</strong> or <strong>112</strong>.</div>
  </aside>
</div></section>
""")

# ------------------------------------------------------------------ PRIVACY
PAGES["privacy-policy.html"] = dict(
    title="Privacy Policy | Endeavour Mind & Body Clinic",
    desc="How Endeavour Mind & Body Clinic collects, uses and protects your personal data under India's Digital Personal Data Protection Act, 2023.",
    schema=None,
    body=page_hero("Privacy Policy", "Your data", "Privacy policy",
        f"Last updated: {ph('launch date')}. This policy explains what personal data this website collects and how it is used.") + f"""
<section class="bg-white"><div class="container prose">
  <div class="notice">{ph("DRAFT — to be reviewed and confirmed by the clinic before launch. This is not legal advice.")}</div>
  <h2>Who we are</h2>
  <p>Endeavour Mind &amp; Body Clinic ("the clinic", "we"), Shop No. 4, Vaidya Building, Old Mumbai Road, Charai, Thane (W) 400601, run by Dr. Amey Jadyar, is responsible for your personal data under the Digital Personal Data Protection Act, 2023.</p>
  <h2>What we collect</h2>
  <ul>
    <li><strong>Booking form:</strong> your name, mobile number, email address (optional), the service, session type, and the date and time you choose. These are saved in a secure Google Sheet in the clinic's own Google account and used to send you booking emails.</li>
    <li><strong>WhatsApp and phone:</strong> messages and call details you send us, to arrange your appointment.</li>
    <li><strong>Website analytics:</strong> anonymous usage data (pages visited, device type, general location) through Google Analytics, to improve the website.</li>
  </ul>
  <p>We do not ask for health details through this website. Please don't send them through the form.</p>
  <h2>Why we use it</h2>
  <p>Only to respond to your enquiry, confirm and remind you about appointments (by email and WhatsApp), and improve the website. We never sell your data or use it for unrelated marketing.</p>
  <h2>Consent</h2>
  <p>By ticking the consent box on the form, you agree to be contacted about your appointment. You can withdraw consent at any time by messaging us.</p>
  <h2>How long we keep it</h2>
  <p>Booking details and enquiry messages are kept for {ph("__ months")} and then deleted, unless you become a patient. Clinical records are kept as required by medical regulations.</p>
  <h2>Who we share it with</h2>
  <p>We use Google (Sheets and Gmail for bookings, Analytics, Maps), WhatsApp (Meta) and our website host {ph("(hosting provider)")} to run this website. Each has its own privacy policy. We don't share your data with anyone else unless the law requires it.</p>
  <h2>Your rights</h2>
  <p>You can ask to see, correct or delete the personal data we hold about you, or raise a concern. Contact: {ph("Grievance contact name")}, <a href="mailto:care@endeavourmindbody.in">{ph("care@endeavourmindbody.in")}</a>, {PHONE}. We will reply within {ph("__ days")}.</p>
  <h2>Cookies</h2>
  <p>This website uses cookies only for Google Analytics. You can block cookies in your browser settings.</p>
  <h2>Changes</h2>
  <p>If we update this policy, the new version will be posted here with a new date.</p>
</div></section>
""")

# ------------------------------------------------------------------ DISCLAIMER
PAGES["disclaimer.html"] = dict(
    title="Medical & Therapy Disclaimer | Endeavour Mind & Body Clinic",
    desc="Medical and therapy disclaimer for Endeavour Mind & Body Clinic, Thane, including the Tele-MANAS 14416 mental health helpline for emergencies.",
    schema=None,
    body=page_hero("Disclaimer", "Please read", "Medical &amp; therapy disclaimer",
        "Important information about the content on this website and the services we offer.") + f"""
<section class="bg-white"><div class="container prose">
  <div class="notice crisis"><strong>If you are in crisis:</strong> call the Tele-MANAS mental health helpline <strong><a href="tel:14416">14416</a></strong> or <strong>1-800-891-4416</strong> (free, 24×7, multiple languages), call <strong>112</strong>, or go to the nearest hospital emergency department. This clinic is not an emergency service and WhatsApp messages may not be seen immediately.</div>
  <h2>General information only</h2>
  <p>The content on this website is for general information. It is not a diagnosis or a substitute for a consultation with a qualified doctor or mental health professional.</p>
  <h2>No guaranteed results</h2>
  <p>Every person is different. We do not promise or guarantee any particular outcome from counselling, Ayurvedic consultation, hypnotherapy, NLP or any other service.</p>
  <h2>Complementary therapies</h2>
  <p>Hypnotherapy, NLP, Reiki, acupressure and other holistic therapies are offered as complementary approaches to support relaxation and wellbeing. They are not intended to diagnose, treat or cure any disease, and are not a replacement for medical or psychiatric treatment.</p>
  <h2>Your current treatment</h2>
  <p>Do not stop or change any medicine prescribed by another doctor without consulting them.</p>
  <h2>Qualifications</h2>
  <p>Dr. Amey Jadyar holds a B.A.M.S. degree and is registered with the Maharashtra Council of Indian Medicine ({ph("Reg. No. ______")}). He also holds an M.A. in Clinical Psychology. {ph("Add RCI registration line only if applicable.")}</p>
  <h2>External links</h2>
  <p>Links to other websites are provided for convenience. We are not responsible for their content.</p>
</div></section>
""")

# ------------------------------------------------------------------ THANK YOU / 404
PAGES["thank-you.html"] = dict(
    title="Booking received | Endeavour Mind & Body Clinic", desc="Thank you for your booking.", schema=None, noindex=True,
    body=f"""<section class="hero"><div class="container center" style="max-width:680px">
  <div id="booking-summary" hidden>
    <span class="eyebrow">Booking request received</span>
    <h1>Thank you. We've got your request.</h1>
    <dl class="summary">
      <dt>Booking ID</dt><dd id="s-id"></dd>
      <dt>Requested time</dt><dd id="s-when"></dd>
      <dt>Where</dt><dd style="font-size:1rem">Shop No. 4, Vaidya Building, Old Mumbai Road, Charai, Thane (W)</dd>
    </dl>
    <p class="lead" style="margin-inline:auto">The clinic will confirm your appointment on WhatsApp {ph("within a few hours")} during clinic hours.<span id="s-email"> A confirmation email is on its way to you, so please check your spam folder too.</span></p>
    <p class="muted">Want a copy in your WhatsApp? Send your booking ID to the clinic:</p>
    <div class="btn-row" style="justify-content:center"><a class="btn btn-wa" id="s-wa" href="{WA_LINK}" target="_blank" rel="noopener">{ICON["wa"]} Send booking ID on WhatsApp</a><a class="btn btn-outline" href="first-visit.html">What to expect at your first visit</a></div>
  </div>
  <div id="generic-thanks">
    <span class="eyebrow">Thank you</span>
    <h1>Thank you for reaching out.</h1>
    <p class="lead" style="margin-inline:auto">We'll get back to you {ph("within a few hours")} during clinic hours.</p>
    <div class="btn-row" style="justify-content:center"><a class="btn btn-primary" href="first-visit.html">What to expect at your first visit</a><a class="btn btn-outline" href="index.html">Back to home</a></div>
  </div>
  <div class="notice crisis" style="text-align:left;margin-top:2.5rem">If you need urgent help, call Tele-MANAS <strong>14416</strong> or <strong>112</strong>.</div>
</div></section>""")

PAGES["404.html"] = dict(
    title="Page not found | Endeavour Mind & Body Clinic", desc="Page not found.", schema=None, noindex=True,
    body=f"""<section class="hero"><div class="container center" style="max-width:640px">
  <span class="eyebrow">404</span><h1>We couldn't find that page.</h1>
  <p class="lead">It may have moved. Try one of these instead:</p>
  <div class="btn-row" style="justify-content:center"><a class="btn btn-primary" href="index.html">Home</a><a class="btn btn-outline" href="book.html">Book appointment</a><a class="btn btn-outline" href="faqs.html">FAQs</a></div>
</div></section>""")

# ------------------------------------------------------------------ WRITE
for slug, p in PAGES.items():
    html = layout(slug, p["title"], p["desc"], p["body"], p.get("schema"), p.get("noindex", False))
    (OUT / slug).write_text(html, encoding="utf-8")

urls = [s for s in PAGES if s not in ("thank-you.html", "404.html")]
sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
    "".join(f"  <url><loc>{SITE}/{'' if u=='index.html' else u}</loc></url>\n" for u in urls) + "</urlset>\n"
(OUT / "sitemap.xml").write_text(sitemap)
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print("Built", len(PAGES), "pages")
