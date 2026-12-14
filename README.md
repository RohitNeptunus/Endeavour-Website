# Endeavour Mind & Body Clinic — Website Template

Static HTML/CSS/JS site for Dr. Amey Jadyar's clinic, built from the Brevx proposal (27 Nov 2026).
There's no framework and no build step to deploy. Upload the folder to any host.

## Structure

```
endeavour-site/
├── index.html                  1  Home
├── about.html                  2  About Dr. Amey Jadyar
├── counselling.html            3  Counselling & Psychotherapy
├── hypnotherapy-nlp.html       4  Hypnotherapy & NLP
├── ayurvedic-consultation.html 5  Ayurvedic Consultation
├── holistic-wellness.html      6  Holistic Wellness (Reiki, acupressure…)
├── first-visit.html            7  Your First Visit
├── online-sessions.html        8  Online Sessions (→ "For families & parents" if no online)
├── faqs.html                   9  FAQs (+ FAQPage schema)
├── contact.html               10  Contact (3 ways to book, map, timings)
├── book.html                   +  Book Appointment: date & slot picker → Google Sheet + emails
├── privacy-policy.html        11  Privacy Policy (DPDP Act 2023 draft)
├── disclaimer.html            12  Disclaimer + Tele-MANAS 14416
├── thank-you.html              –  Booking ID and WhatsApp copy button (noindex)
├── 404.html                    –  Not found (noindex)
├── sitemap.xml / robots.txt
├── booking-backend/
│   ├── Code.gs                 Google Apps Script: slots, emails, status updates, reminders, optional WhatsApp API
│   └── SETUP.md                Step-by-step setup for the clinic's Google account
└── assets/
    ├── css/style.css           All styles; colours in :root at the top
    ├── js/main.js              Menu; phone number in CLINIC {}
    ├── js/booking.js           Booking form; set API_URL here (empty = demo mode)
    └── img/logo-placeholder.svg  Replace with the real logo file
```

`build.py` regenerates every page from one shared header and footer. Edit content there and run `python3 build.py`.
You can also edit the HTML files directly, but then stop using the build script.

## Placeholders

Everything waiting on the client is wrapped in `<span class="ph">…</span>` and shows in **yellow** in the browser.
Photo slots are striped boxes (`.ph-img`).

- Find them all: `grep -n 'class="ph' *.html`
- Before launch: remove `show-ph` from `<body class="show-ph">` and the `.ph-legend` div.
  Then confirm `grep 'class="ph' *.html` returns nothing.

## Client checklist (proposal page 5)

| # | Needed | Where it goes |
|---|--------|---------------|
| 1 | MCIM registration no.; RCI/CRR no. if any | Home, About, Disclaimer, footer |
| 2 | Certificates: hypnotherapy, NLP, Reiki, acupressure | About, therapy pages |
| 3 | Doctor photo and 4–6 clinic and entrance photos | Hero, About, service pages, First Visit |
| 4 | High-resolution logo | `assets/img/`; update `<img>` in header and footer |
| 5 | Working days, holidays, fees, online yes/no | Timings tables, First Visit, Online, FAQs, schema |
| 6 | Therapies to show and most common concerns | Home concern list, Holistic Wellness |
| 7 | Domain name | `SITE` in build.py, canonical/OG tags, sitemap, email |
| 8 | Google Business Profile (Maps embed, review link) | Home, Contact map, review button |
| – | Lat/long, walking directions from Thane station | Contact, `CLINIC_SCHEMA.geo` |
| – | About-me text (from kickoff call) | Home doctor block, About |

## Compliance notes (built in)

- **Titles:** the card says "General Physician & Surgeon" and "Clinical Psychologist". The template uses neither.
  It shows *B.A.M.S. (Mumbai) · M.A. (Clinical Psychology)* only.
  "Clinical Psychologist" generally requires RCI registration, so confirm before adding it.
- There are no cure claims and no "best doctor" phrasing. Complementary therapies carry a "not a replacement" note.
- The booking form asks for name, mobile, optional email, service, date and time, with a consent tick-box and no health details.
  Bookings are stored only in the clinic's own Google Sheet. See booking-backend/SETUP.md.
- The Tele-MANAS 14416 crisis line appears in the footer of every page, on Contact, on Disclaimer and on Thank-you.
- Reviews are placeholders only. Use real Google reviews, with permission.

## Launch to-dos

GA4 tag (marked in `<head>`) · Search Console + submit sitemap · `og-image.jpg` (1200×630) in `assets/img/` ·
host the fonts or keep Google Fonts · 301 rules on the host · test the form on a real phone.
