"""Build the Lahore service website as static HTML."""
import argparse
import html
import json
import shutil
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape as xml

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
ORIGIN = "https://mirajhomeservices.com"
SITEMAP_PATH = "/sitemap/"
SITEMAP_INDEX = "sitemap_index.xml"
BUSINESS = "Miraj Home Services"
OWNER = "Shakeel Sukhera"
PARENT_NAME = "Miraj Builders"
PARENT = "https://www.mirajbuilders.com/"
PHONE = "0325 9326164"
E164 = "+923259326164"
EMAIL = "support@mirajhomeservices.com"
DATA = json.loads((SRC / "pages.json").read_text())
SEO = json.loads((SRC / "seo-content.json").read_text())
SERVICES = DATA["services"]
AREAS = DATA["areas"]
BY_KEY = {service["key"]: service for service in SERVICES}
SITE_NAV = (
    ("Services", "services", "#services", "/services/"),
    ("Areas", "areas", "#coverage", "/areas/"),
    ("About", "about", "/about/", "/about/"),
    ("Pricing", "pricing", "/pricing/", "/pricing/"),
    ("FAQ", "faq", "#faq", "/faq/"),
)
HOME_AREAS = ("DHA", "Bahria Town Lahore", "Johar Town", "Gulberg", "Model Town", "Wapda Town",
              "Allama Iqbal Town", "Lahore Cantt")
FOOTER_AREAS = HOME_AREAS[:5]
AREA_GROUPS = {
    "DHA": ("DHA Phase 9 Prism", "DHA Rahbar"),
    "Askari": ("Askari", "Askari 10", "Askari 11"),
}
CITIES = ("Lahore", "Karachi", "Faisalabad", "Peshawar", "Multan", "Sukkur")
VISIT_FEE = "Rs 500 visit fee"
WARRANTY = "15-day warranty"
HOME_SERVICE_CARDS = (
    ("emergency", "Emergency electrician", "Short circuits, tripping breakers, sparking sockets. 24/7.", "Most booked"),
    ("wiring", "Wiring & DB board", "Breakers, switchboards, sockets and wiring faults.", ""),
    ("ups", "UPS & inverter", "Installation, changeover wiring and backup faults.", "Load-shedding"),
    ("house-wiring", "Complete house wiring", "New homes and full rewiring, from DB board to every point.", ""),
    ("geyser", "Gas geyser", "Not heating, servicing and installation enquiries.", "Winter"),
    ("heater", "Electric heater", "Element, thermostat and heater socket repair.", "Winter"),
)
HOME_SERVICE_LINKS = ("lighting", "fan", "ac", "solar")
SERVICE_GROUPS = (
    ("Electrical & power", "bolt", ("emergency", "house-wiring", "wiring", "ups", "lighting", "fan")),
    ("Heating & cooling", "heat", ("ac", "geyser", "heater")),
    ("Solar", "sun", ("solar",)),
)

ICONS = {
    "pin": '<path d="M20 10c0 5-8 10-8 10s-8-5-8-10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.7"/>',
    "close": '<path d="m6 6 12 12M18 6 6 18"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "cash": '<rect x="3" y="6" width="18" height="12" rx="2"/><circle cx="12" cy="12" r="2"/><path d="M6 12h.1M18 12h.1"/>',
    "shield": '<path d="M12 3l8 3v5c0 5-3.3 8-8 10-4.7-2-8-5-8-10V6l8-3Z"/><path d="m8.5 12 2 2 5-5"/>',
    "phone": '<path d="M22 17v3a2 2 0 0 1-2.2 2A19 19 0 0 1 2 4.2 2 2 0 0 1 4 2h3a2 2 0 0 1 2 1.7l.6 3a2 2 0 0 1-.5 2.1l-1.3 1.3a15.5 15.5 0 0 0 6.1 6.1l1.3-1.3a2 2 0 0 1 2.1-.5l3 .6A2 2 0 0 1 22 17Z"/>',
    "whatsapp": '<path d="M20.5 3.6A11.4 11.4 0 0 0 2.7 17.3L1 23l5.9-1.6a11.4 11.4 0 0 0 5.5 1.4h.1A11.4 11.4 0 0 0 20.5 3.6Zm-8 17.3h-.1a9.5 9.5 0 0 1-4.8-1.3l-.3-.2-3.5.9.9-3.4-.2-.4a9.5 9.5 0 1 1 8 4.4Zm5.2-7-1.9-.9c-.3-.1-.5-.1-.8.2l-.9 1c-.2.2-.4.2-.7.1-.3-.2-1.3-.5-2.4-1.5a9 9 0 0 1-1.7-2.1c-.2-.3 0-.5.1-.6l.5-.5.3-.5c.1-.2 0-.4 0-.5l-.9-2.1c-.2-.5-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.4s1 2.8 1.2 3c.1.2 2 3.2 5 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.9-.8 2.1-1.5.3-.7.3-1.3.2-1.5-.1-.1-.3-.2-.6-.3Z"/>',
    "home": '<path d="m3 11 9-8 9 8M5 10v11h14V10M10 21v-6h4v6"/>',
    "receipt": '<path d="M5 3h14v18l-3-2-4 2-4-2-3 2V3Zm4 5h6m-6 4h6"/>',
    "bolt": '<path d="m13 2-9 12h7l-1 8 10-12h-7l1-8Z"/>',
    "grid": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h2m4 0h2M8 12h2m4 0h2M8 17h8"/>',
    "battery": '<rect x="3" y="6" width="16" height="12" rx="2"/><path d="M21 10v4m-10-5-3 4h4l-2 3"/>',
    "heat": '<path d="M5 20c5-4-5-7 0-12m7 12c5-6-5-10 0-16m7 16c5-4-5-7 0-12"/>',
    "drop": '<path d="M12 3C10 7 5 11 5 15a7 7 0 0 0 14 0c0-4-5-8-7-12Z"/><path d="M9 15a3 3 0 0 0 3 3"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
    "light": '<path d="M9 18h6m-5 3h4M8 15c0-1-.5-1.5-1.1-2.2a6 6 0 1 1 10.2 0c-.6.7-1.1 1.2-1.1 2.2v1H8v-1Z"/>',
    "cool": '<path d="M12 2v20M3.3 7l17.4 10M3.3 17 20.7 7M9 4l3 3 3-3M9 20l3-3 3 3"/>',
    "fan": '<circle cx="12" cy="12" r="2"/><path d="M12 10c-4-2-4-7-1-8 3-1 5 3 3 8m0 3c4-2 8 0 7.5 3.1S16 20 13 15m-3-2c0 5-4 7-6.5 5S3 11 10 11"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M8 3v4m8-4v4M3 10h18m-12 5 2 2 4-4"/>',
    "check": '<path d="m5 12 4 4L19 6"/>',
    "chevron": '<path d="m6 9 6 6 6-6"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 6 9 7 9-7"/>',
}


def e(value):
    return html.escape(str(value), quote=True)


def icon(name, class_name="icon"):
    extra = 'fill="currentColor" stroke="none"' if name == "whatsapp" else 'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
    return f'<svg viewBox="0 0 24 24" class="{class_name}" aria-hidden="true" {extra}>{ICONS[name]}</svg>'


def service_url(service):
    return f'/{service["slug"]}/'


def whatsapp(service=None, area=None, message=None):
    parts = [message or "Hi Miraj Home Services, I’d like to request a home visit in Lahore."]
    if service:
        parts.append(f"Service: {service}")
    if area:
        parts.append(f"Area: {area}, Lahore")
    return "https://wa.me/923259326164?text=" + quote("\n".join(parts), safe="")


def phone_button(label=None, *, emphasize=False):
    theme = "yellow" if emphasize else "border"
    return f'<a class="action {theme}" href="tel:{E164}">{icon("phone")}{e(label or f"Call {PHONE}")}</a>'


def booking_attributes(service=None, *, note=None, area=None):
    url = "/book-visit/"
    context = ""
    if service:
        url += f"?service={quote(service, safe='')}"
        context += f' data-book-service="{e(service)}"'
    if note:
        context += f' data-book-note="{e(note)}"'
    if area:
        context += f' data-book-area="{e(area)}"'
    return f'href="{url}#appointment" aria-haspopup="dialog" data-book{context}'


def booking_button(label="Book a Visit", *, service=None, area=None, style="blue"):
    return f'<a class="action {style}" {booking_attributes(service, area=area)}>{icon("calendar")}{e(label)}</a>'


def whatsapp_button(*, service=None, area=None, style="yellow"):
    url = whatsapp(BY_KEY[service]["name"] if service else None, area=area)
    return f'<a class="action {style}" href="{e(url)}">{icon("whatsapp")}WhatsApp us</a>'


def visit_actions(*, service=None, area=None, booking_label="Book a Visit"):
    return whatsapp_button(service=service, area=area) + booking_button(booking_label, service=service, area=area, style="border")


def card_action(label):
    return f'<span class="card-action">{e(label)} <span class="card-arrow" aria-hidden="true">→</span></span>'


def emergency_contact():
    return whatsapp(message="Hi Miraj Home Services, I need an emergency electrician in Lahore right now. My area: ")


def emergency_actions():
    return (phone_button(emphasize=True) + booking_button(service="emergency", style="border") +
            f'<a class="action blue" href="{e(emergency_contact())}">{icon("whatsapp")}WhatsApp now</a>')


def wizard_steps(labels):
    current = ' aria-current="step"'
    items = "".join(f'<li{current if i == 1 else ""}><span>{i}</span>{e(label)}</li>'
                    for i, label in enumerate(labels, 1))
    return f'<ol class="wizard-steps" aria-label="Steps">{items}</ol>'


def wizard_actions(send_label):
    return f'''
<div class="wizard-actions">
  <button class="action border wizard-back" type="button" data-back hidden>Back</button>
  <button class="action blue wizard-next" type="submit" data-next disabled>Continue</button>
  <a class="action blue wizard-next" href="{e(whatsapp())}" data-send hidden>{icon("whatsapp")}{e(send_label)}</a>
</div>'''


def other_areas():
    grouped = {name for names in AREA_GROUPS.values() for name in names}
    return sorted(set(AREAS) - set(HOME_AREAS) - grouped, key=str.casefold)


def area_options():
    groups = {"Popular areas": HOME_AREAS, **AREA_GROUPS, "Other Lahore areas (A–Z)": other_areas()}
    return "".join(
        f'<optgroup label="{e(label)}">' + "".join(f'<option value="{e(name)}">{e(name)}</option>' for name in names) + '</optgroup>'
        for label, names in groups.items()
    )


def wizard_contact_fields():
    return f'''
<div class="wizard-fields">
  <label class="wizard-field" for="booking-name">Full name<input type="text" id="booking-name" name="name" autocomplete="name" maxlength="80" required placeholder="Your name"></label>
  <label class="wizard-field" for="booking-phone">Phone number <span class="field-hint" data-optional-for="phone" hidden>Optional</span><input type="tel" id="booking-phone" name="phone" autocomplete="tel" maxlength="24" required placeholder="03XX XXXXXXX"></label>
  <label class="wizard-field wizard-full" for="booking-area">Lahore area <span class="field-hint" data-optional-for="area">Optional</span><select id="booking-area" name="area"><option value="">Select your area</option>{area_options()}<option value="other">Another Lahore area</option></select></label>
  <label class="wizard-field wizard-full" for="booking-other-area" data-other-area hidden>Neighbourhood name <span class="field-hint" data-optional-for="other_area">Optional</span><input type="text" id="booking-other-area" name="other_area" maxlength="90" placeholder="Your Lahore neighbourhood"></label>
  <label class="wizard-field wizard-full" for="booking-address">Address <span class="field-hint" data-optional-for="address" hidden>Optional</span><textarea id="booking-address" name="address" autocomplete="street-address" rows="2" maxlength="300" required placeholder="House, street and neighbourhood, phase or block"></textarea></label>
  <label class="wizard-field wizard-full" for="booking-note">Message or note <span class="field-hint">Optional</span><textarea id="booking-note" name="note" rows="2" maxlength="600" placeholder="Anything that will help us plan the visit"></textarea></label>
</div>'''


def booking_dialog():
    options = []
    for service in sorted(SERVICES, key=lambda item: item["key"] != "emergency"):
        urgent = service["key"] == "emergency"
        label = "Right now / ASAP" if urgent else service["name"]
        subtitle = '<small>Emergency electrician · 24/7</small>' if urgent else ""
        options.append(f'''
<label class="wizard-option{" wizard-option-urgent" if urgent else ""}">
  <input type="radio" name="booking_service" value="{e(service["key"])}" data-label="{e(service["name"])}">
  <span class="wizard-option-main"><span class="wizard-option-icon">{icon(service["icon"])}</span><span><strong>{e(label)}</strong>{subtitle}</span></span>
</label>''')
    days = "".join(f'<span aria-label="{label}">{short}</span>' for short, label in (
        ("Mo", "Monday"), ("Tu", "Tuesday"), ("We", "Wednesday"), ("Th", "Thursday"),
        ("Fr", "Friday"), ("Sa", "Saturday"), ("Su", "Sunday"),
    ))
    return f'''
<dialog class="booking-dialog" id="booking-dialog" aria-labelledby="booking-title">
  <form class="wizard booking-wizard" id="booking-wizard" novalidate>
    <div class="wizard-top">
      <div class="wizard-title-group">
        <span class="wizard-title-icon">{icon("calendar")}</span>
        <div><p id="booking-title" class="wizard-title">Book a home visit</p><p class="wizard-location">Miraj Home Services · Lahore</p></div>
      </div>
      <button class="wizard-icon-button wizard-close" type="button" data-book-close aria-label="Close booking">{icon("close")}</button>
    </div>
    {wizard_steps(("Service", "Date & time", "Your details"))}
    <div class="wizard-content">
      <section class="wizard-panel" data-panel aria-labelledby="booking-service-heading">
        <h2 id="booking-service-heading" tabindex="-1">Select a service</h2>
        <p class="wizard-description">Choose a service to continue.</p>
        <div class="wizard-choices" role="group" aria-label="Services">{"".join(options)}</div>
      </section>
      <section class="wizard-panel" data-panel aria-labelledby="booking-time-heading" hidden>
        <h2 id="booking-time-heading" tabindex="-1">Choose a date and time</h2>
        <p class="wizard-description" data-book-service-summary></p>
        <div class="booking-schedule">
          <div class="booking-calendar" aria-label="Preferred date">
            <div class="calendar-header">
              <button class="wizard-icon-button calendar-prev" type="button" data-month-prev aria-label="Previous month">{icon("chevron")}</button>
              <strong data-calendar-month aria-live="polite"></strong>
              <button class="wizard-icon-button calendar-next" type="button" data-month-next aria-label="Next month">{icon("chevron")}</button>
            </div>
            <div class="calendar-days" aria-hidden="true">{days}</div>
            <div class="calendar-days calendar-dates" data-calendar-days role="group" aria-label="Choose a date"></div>
          </div>
          <div class="booking-time">
            <h3>Preferred time <span>PKT</span></h3>
            <p class="wizard-description" data-time-help>Select a date to see times.</p>
            <div class="time-grid" data-time-options role="group" aria-label="Preferred time"></div>
          </div>
        </div>
        <p class="wizard-description schedule-note">Your date and time are preferences. We’ll confirm technician availability and the visit fee on WhatsApp.</p>
      </section>
      <section class="wizard-panel" data-panel aria-labelledby="booking-details-heading" hidden>
        <h2 id="booking-details-heading" tabindex="-1">Your visit details</h2>
        <div class="wizard-summary">{icon("calendar")}<span data-booking-summary></span></div>
        <p class="wizard-description" data-urgent-booking hidden>Tell us your Lahore area or <a href="tel:{E164}">call {PHONE}</a> now for 24/7 emergency help.</p>
        {wizard_contact_fields()}
        <p class="wizard-description">We’ll open WhatsApp with your request ready to send.</p>
      </section>
      <p class="wizard-error" data-wizard-error role="alert" hidden></p>
    </div>
    {wizard_actions("Send booking on WhatsApp")}
  </form>
</dialog>'''


def image(key, alt, *, hero=False, eager=False, class_name="", sizes="(max-width: 890px) 100vw, 48vw"):
    widths = (640, 1100, 1536) if hero else (540, 900)
    default_width = widths[1]
    sources = ", ".join(f"/assets/{key}-{width}.webp {width}w" for width in widths)
    loading = 'fetchpriority="high" loading="eager"' if hero or eager else 'loading="lazy"'
    return (f'<img class="{class_name}" src="/assets/{key}-{default_width}.webp" srcset="{sources}" '
            f'sizes="{e(sizes)}" alt="{e(alt)}" {loading} decoding="async">')


def organization():
    return {
        "@type": "Electrician",
        "@id": ORIGIN + "/#business",
        "name": BUSINESS,
        "url": ORIGIN + "/",
        "logo": ORIGIN + "/assets/miraj-website-logo.png",
        "telephone": E164,
        "email": EMAIL,
        "description": "Same-day visits and 24/7 emergency service across Lahore. Rs 500 visit fee, 15-day warranty on work.",
        "areaServed": {"@type": "City", "name": "Lahore", "containedInPlace": {"@type": "Country", "name": "Pakistan"}},
        "founder": {"@id": ORIGIN + "/about/#shakeel"},
        "openingHoursSpecification": {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "00:00",
            "closes": "23:59",
        },
        "priceRange": VISIT_FEE,
        "parentOrganization": {"@type": "Organization", "name": PARENT_NAME, "url": PARENT},
    }

def lead_electrician():
    person = {
        "@type": "Person", "@id": ORIGIN + "/about/#shakeel", "name": OWNER,
        "jobTitle": "Lead Electrician", "worksFor": {"@id": ORIGIN + "/#business"},
        "knowsAbout": ["House wiring", "DB board repair", "UPS and inverter installation", "Emergency electrical repair"],
    }
    if photo := owner_photo():
        person["image"] = ORIGIN + "/assets/" + photo
    return person


def faq_schema(items):
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": answer}}
            for question, answer in items
        ],
    }


def quick_answer(key):
    question, answer = SEO[key]["answer"]
    title = f"<strong>{e(question)}</strong>" if question and question != "Quick answer" else ""
    return f'<aside class="quick-answer"><span class="tile" aria-hidden="true">?</span><div><span>Quick answer</span>{title}<p>{e(answer)}</p></div></aside>'


def area_jobs(area):
    return [job for job in area.get("jobs", []) if (SRC / "media" / job["photo"]).is_file()]


def publish_area(area):
    return area.get("approved_for_launch", False) and len({job["photo"] for job in area_jobs(area)}) >= 2


def area_link(name, preview):
    item = next((area for area in DATA["area_pages"] if area["anchor"] == name), None)
    if item and (preview or publish_area(item)):
        return f'/areas/{item["slug"]}/'
    return f"/areas/#{area_id(name)}"


def breadcrumb(name, path, *, service=False):
    trail = [("Home", "/")]
    if service:
        trail.append(("Services", "/services/"))
    trail.append((name, path))
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": position, "name": label, "item": ORIGIN + route}
            for position, (label, route) in enumerate(trail, 1)
        ],
    }


def layout(*, active, path, title, description, main, preview, graph=None):
    canonical = ORIGIN + path
    social = "og-" + (path.strip("/").replace("/", "-") or "home") + ".png"
    if active == "sitemap":
        social = "og-home.png"
    structured = json.dumps({"@context": "https://schema.org", "@graph": graph or [organization()]}, ensure_ascii=False).replace("<", "\\u003c")
    home = active == "home"
    inner_styles = '<link rel="stylesheet" href="/assets/inner-pages.css">' if not home else ""
    header = site_header(active)
    page_footer = site_footer(active, preview)
    index_status = '<meta name="robots" content="noindex, nofollow">' if preview else ""
    return f'''<!doctype html>
<html lang="en-PK">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#061e4d">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
{index_status}
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="en_PK">
<meta property="og:site_name" content="{BUSINESS}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{ORIGIN}/assets/{e(social)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" href="/assets/miraj-favicon.png" type="image/png" sizes="192x192">
<link rel="preload" href="/assets/manrope.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/homepage.css?v=miraj-wordmark">
<link rel="stylesheet" href="/assets/booking.css">
{inner_styles}
<script type="application/ld+json">{structured}</script>
<script defer src="/assets/homepage.js"></script>
<script type="module" src="/assets/booking.js"></script>
</head>
<body data-page="{e(active)}">
{header}
<main id="content">{main}</main>
{page_footer}
{booking_dialog()}
</body>
</html>
'''


def faq(items):
    return "".join(f'<details><summary><span>{e(question)}</span><span class="faq-icon">{icon("plus")}</span></summary><p>{e(answer)}</p></details>' for question, answer in items)


def area_id(area):
    return area.lower().replace(" ", "-")


def services_menu(active, target):
    groups = []
    for heading, _, keys in SERVICE_GROUPS:
        items = []
        for key in keys:
            if key == "emergency":
                continue
            service = BY_KEY[key]
            current = ' aria-current="page"' if active == key else ""
            items.append(f'<li><a href="{service_url(service)}"{current}><span class="tile">{icon(service["icon"])}</span>{e(service["name"])}</a></li>')
        groups.append(f'<div class="services-menu-group"><strong>{e(heading)}</strong><ul>{"".join(items)}</ul></div>')
    current = ' class="section-current"' if active == "services" or active in BY_KEY else ""
    emergency_current = ' aria-current="page"' if active == "emergency" else ""
    all_current = ' aria-current="page"' if active == "services" else ""
    return f'''
<details class="nav-services">
  <summary{current}>Services {icon("chevron")}</summary>
  <div class="services-menu-panel">
    <div class="services-menu-grid">
      <div class="services-menu-column">{groups[0]}</div>
      <div class="services-menu-column">{"".join(groups[1:])}</div>
      <div class="services-menu-emergency">
        <span class="tile">{icon("bolt")}</span>
        <a class="emergency-menu-link" href="{service_url(BY_KEY['emergency'])}"{emergency_current}>Emergency electrician <span aria-hidden="true">→</span></a>
        <p>24/7 help with power faults across Lahore.</p>
        {phone_button(emphasize=True)}
      </div>
    </div>
    <div class="services-menu-footer"><a href="{target}"{all_current}>{card_action(f'View all {len(SERVICES)} services')}</a></div>
  </div>
</details>'''


def site_header(active):
    links = []
    for label, page, home_target, target in SITE_NAV:
        if page == "services":
            links.append(services_menu(active, target))
            continue
        status = ""
        if page == active:
            status = ' aria-current="page"'
        links.append(f'<a href="{home_target if active == "home" else target}"{status}>{label}</a>')
    service = active if active in BY_KEY else None
    phone_style, book_style = ("yellow", "border") if active == "emergency" else ("border", "blue")
    return f'''
<a class="skip" href="#content">Skip to content</a>
<header class="home-header">
  <div class="utility"><div class="wrap utility-inner">
    <p><span class="same-day">24/7</span> emergency · Same-day visits across Lahore</p>
    <div><a href="mailto:{EMAIL}">{EMAIL}</a><a class="utility-phone" href="tel:{E164}">{PHONE}</a></div>
  </div></div>
  <div class="wrap home-nav-row">
    <a href="/" class="wordmark"><img src="/assets/miraj-website-logo.png" width="1440" height="440" alt="Miraj Home Services"></a>
    <button class="home-menu" type="button" aria-expanded="false" aria-controls="home-nav">{icon("menu", "icon menu-open-icon")}{icon("close", "icon menu-close-icon")}<span>Menu</span></button>
    <nav class="home-nav" id="home-nav" aria-label="Main navigation">{"".join(links)}</nav>
    <div class="nav-actions">
      <a class="action {phone_style} nav-phone" href="tel:{E164}">{icon("phone")}{PHONE}</a>
      <a class="action {book_style} nav-book" {booking_attributes(service)}>{icon("calendar")}Book a Visit</a>
    </div>
  </div>
</header>'''


def site_footer(active, preview):
    service = BY_KEY.get(active)
    urgent = active == "emergency"
    contact = emergency_contact() if urgent else whatsapp(service["name"] if service else None)
    book = booking_button("Book", service=active if service else None, style="border" if urgent else "yellow")
    message = f'<a class="action blue" href="{e(contact)}">{icon("whatsapp")}WhatsApp</a>'
    mobile_contact = message + book if urgent else book + message
    service_groups = (
        ("Electrical", ("emergency", "house-wiring", "wiring", "ups", "lighting", "fan")),
        ("Heating & cooling", ("geyser", "heater", "ac", "solar")),
    )
    links = []
    for title, keys in service_groups:
        items = "".join(f'<a href="{service_url(BY_KEY[key])}">{e(BY_KEY[key]["name"])}</a>' for key in keys if key in BY_KEY)
        links.append(f'<div><h2>{title}</h2>{items}</div>')
    areas = "".join(f'<a href="{area_link(area, preview)}">{e(area)}</a>' for area in FOOTER_AREAS)
    return f'''
<footer class="home-footer">
  <div class="wrap">
    <div class="footer-overview">
      <div>
        <a href="/" class="wordmark footer-mark"><img src="/assets/miraj-website-logo-dark.png" width="1440" height="440" alt="Miraj Home Services"></a>
        <p>Same-day visits and 24/7 emergency service across Lahore.</p>
        <p>A division of <a href="{PARENT}">{PARENT_NAME}</a>. Led by <a href="/about/#shakeel">{OWNER}</a>.</p>
      </div>
      <div class="footer-contact-grid">
        <a href="tel:{E164}"><span>Call</span>{PHONE}</a>
        <a class="footer-whatsapp" href="{e(contact)}"><span>WhatsApp</span>Message us</a>
        <a class="footer-email" href="mailto:{EMAIL}"><span>Email</span>{EMAIL}</a>
      </div>
    </div>
    <div class="footer-columns">
      {"".join(links)}
      <div><h2>Company</h2><a href="/about/">About Miraj</a><a href="/pricing/">Pricing &amp; warranty</a><a href="/services/">All services</a><a {booking_attributes(active if service else None)}>Book a visit</a><a href="/book-visit/#contact-inquiry">Contact</a><a href="/faq/">FAQ</a></div>
      <div><h2>Areas</h2>{areas}<a class="footer-all-areas" href="/areas/">All Lahore areas <span aria-hidden="true">→</span></a></div>
    </div>
  </div>
  <div class="footer-legal"><div class="wrap"><span>© 2026 Miraj Home Services · Lahore, Pakistan · Rs 500 visit fee · 15-day warranty · 24/7 emergency</span><span><a href="/privacy/">Privacy Policy</a><a href="/terms/">Terms of Service</a><a href="{SITEMAP_PATH}">Sitemap</a></span></div></div>
</footer>
<div class="home-mobile-actions" aria-label="Quick contact">
  {phone_button("Call", emphasize=urgent)}
  {mobile_contact}
</div>
<a class="whatsapp-float" href="{e(contact)}" aria-label="Chat with Miraj Home Services on WhatsApp" title="Chat on WhatsApp">{icon("whatsapp")}</a>'''


def intro_video():
    return '''<div class="film">
      <video id="miraj-film" aria-label="About Miraj Home Services" controls playsinline preload="none" poster="/assets/miraj-intro-poster.webp" width="1280" height="560">
        <source src="/assets/miraj-home-services-intro.mp4" type="video/mp4">
        <track kind="captions" src="/assets/miraj-intro-ur.vtt" srclang="ur" label="Urdu">
        <track kind="subtitles" src="/assets/miraj-intro-en.vtt" srclang="en" label="English" default>
        <a href="/assets/miraj-home-services-intro.mp4">Watch the Miraj Home Services video</a>
      </video>
      <button class="film-play" type="button" aria-controls="miraj-film" aria-label="Play the Miraj Home Services video" hidden><span></span></button>
    </div>'''

def owner_photo():
    portrait = "shakeel-sukhera.webp"
    return portrait if (SRC / "media" / portrait).is_file() else None


def lead_visual(*, eager=False):
    if photo := owner_photo():
        loading = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
        return f'<div class="lead-photo"><img src="/assets/{photo}" alt="{OWNER}, lead electrician at {BUSINESS}" {loading} decoding="async"></div>'
    return f'''
<div class="lead-nameplate">
  <img src="/assets/miraj-favicon.png" width="90" height="90" alt="" aria-hidden="true">
  <div><p>Lead electrician</p><strong>{OWNER}</strong><span>9 years of electrical work</span></div>
</div>'''


def jobs_section(jobs, heading):
    if not jobs:
        return ""
    photos = "".join(
        f'<figure><img src="/assets/{e(job["photo"])}" alt="{e(job["alt"])}" loading="lazy" decoding="async"><figcaption>{e(job["caption"])}</figcaption></figure>'
        for job in jobs
    )
    return f'''
<section class="block work-block" aria-labelledby="work-title">
  <div class="wrap">
    <div class="work-head"><div><p class="eyebrow">On the job</p><h2 id="work-title">{e(heading)}</h2></div></div>
    <div class="work-grid">{photos}</div>
  </div>
</section>'''


def home_service_grid():
    cards = []
    for key, label, description, badge in HOME_SERVICE_CARDS:
        service = BY_KEY[key]
        badge_markup = f'<span class="service-badge">{e(badge)}</span>' if badge else ""
        cards.append(f'''<a class="service-card" href="{service_url(service)}">
  <div class="service-card-top"><span class="tile">{icon(service["icon"])}</span>{badge_markup}</div>
  <h3>{e(label)}</h3><p>{e(description)}</p>
  {card_action("Learn more")}
</a>''')
    more = "".join(f'<li><a href="{service_url(BY_KEY[key])}">{e(BY_KEY[key]["name"])}</a></li>' for key in HOME_SERVICE_LINKS)
    help_url = whatsapp(message="Hi Miraj Home Services, I’m not sure which service I need. Can you help me identify the issue from a photo?")
    return f'''
<div class="services-grid">{"".join(cards)}
  <div class="service-card all-services-card">
    <h3>All {len(SERVICES)} services</h3>
    <ul class="service-shortcuts">{more}</ul>
    <a class="card-action" href="/services/">View all services <span class="card-arrow" aria-hidden="true">→</span></a>
  </div>
  <a class="service-card help-card" href="{e(help_url)}"><h3>Not sure what’s wrong?</h3><p>Send a photo on WhatsApp and we’ll tell you which technician you need.</p>{card_action("Ask on WhatsApp")}</a>
</div>'''


def home_page(preview):
    area_links = "".join(f'<a href="{area_link(area, preview)}">{e(area)}</a>' for area in HOME_AREAS)
    features = (
        ("clock", "Same-day visits", "Call or WhatsApp for 24/7 emergency service."),
        ("cash", VISIT_FEE, "Told upfront. No surprise charges."),
        ("receipt", "Estimate before work", "Nothing starts until you agree."),
        ("shield", WARRANTY, "If our work fails, we come back."),
    )
    feature_items = "".join(f'<li><span class="tile">{icon(glyph)}</span><div><strong>{label}</strong><p>{text}</p></div></li>' for glyph, label, text in features)
    checklist = ("Who the technician is", "What time they'll arrive", "The Rs 500 visit fee",
                 "The repair, parts and price, for your approval", "15-day warranty on the work")
    check_items = "".join(f'<li><span>{icon("check")}</span>{label}</li>' for label in checklist)
    steps = (
        ("Select a service", "Choose the electrical or home repair service you need."),
        ("Pick a date and time", "Choose your preferred time in PKT. For an emergency, choose Right now / ASAP."),
        ("Send your details", "Share your contact and visit details on WhatsApp. For emergencies, just your name and Lahore area are required."),
    )
    step_items = "".join(f'<li><span>{i}</span><h3>{label}</h3><p>{text}</p></li>' for i, (label, text) in enumerate(steps, 1))
    homepage_jobs = [job for area in DATA["area_pages"] for job in area_jobs(area)][:3]
    work = jobs_section(homepage_jobs, "Recent work in Lahore homes")
    home_faq = SEO["home"]["faq"]
    faq_items = "".join(f'''<details{" open" if i == 1 else ""}>
      <summary><span class="question-number">{i:02}</span><span>{e(question)}</span><span class="faq-icon">{icon("plus")}</span></summary>
      <p>{e(answer)}</p>
    </details>''' for i, (question, answer) in enumerate(home_faq, 1))
    hero = image("editorial-home", "Technician walking toward a Lahore home's entrance",
                 hero=True, class_name="editorial-hero-image",
                 sizes="(max-width: 760px) 132vw, (max-width: 1360px) 66vw, 950px")
    cities = "".join(f"<li>{city}</li>" for city in CITIES)
    main = f'''
<section class="home-hero" aria-labelledby="home-heading">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <h1 id="home-heading">Trusted <mark>electricians</mark><br> for Lahore homes,<br> 24/7.</h1>
      <p>Same-day visits and 24/7 emergency service across Lahore for electrical faults and home repairs. Get an estimate before work starts and a 15-day warranty on our work.</p>
      <div class="hero-book-actions">{booking_button(style="yellow")}{phone_button()}</div>
      {quick_answer("home")}
    </div>
    <div class="hero-media">
      <div class="hero-photo">{hero}</div>
      <div class="photo-note fee-note"><span class="tile">{icon("shield")}</span><div><strong>9 years’ experience</strong><span>led by {OWNER}</span></div></div>
      <div class="photo-note visit-note">{icon("clock")}<div><strong>24/7 emergency</strong><span>same-day across Lahore</span></div></div>
    </div>
  </div>
</section>
<div class="trust"><ul class="wrap">{feature_items}</ul></div>
<section class="block services-block" id="services" aria-labelledby="services-title">
  <div class="wrap">
    <div class="center-heading"><p class="eyebrow">Our services</p><h2 id="services-title">Electrical services for Lahore homes</h2>
    <p class="heading-lede">From a single breaker to wiring a complete house, every job starts with the same Rs 500 visit and an estimate you approve.</p></div>
    {home_service_grid()}
  </div>
</section>
<section class="block about-block" id="about-miraj" aria-labelledby="about-title">
  <div class="wrap">
    <div class="meet-grid">
      <div class="meet-portrait">{lead_visual()}</div>
      <div><p class="eyebrow">Meet your electrician</p><h2 id="about-title">Shakeel Sukhera leads every Miraj visit.</h2>
        <p class="meet-copy">Shakeel has 9 years of experience wiring and repairing homes in Lahore, Karachi, Faisalabad, Peshawar, Multan and Sukkur, including complete house wiring contracts. Today he works across Lahore under {BUSINESS}, the home repair and maintenance branch of <a href="{PARENT}">{PARENT_NAME}</a>.</p>
        <ul class="city-chips">{cities}</ul>
        <a class="action yellow" href="/about/#shakeel">About Shakeel and Miraj</a>
      </div>
    </div>
    {intro_video()}
  </div>
</section>
<section class="block expectations" aria-labelledby="expectations-title">
  <div class="wrap expectations-grid">
    <div><p class="eyebrow">No surprises</p><h2 id="expectations-title">Before any work starts, you’ll know exactly what’s happening.</h2><p>Straight answers, in writing, before the technician starts the job.</p><a class="text-cta" href="/pricing/">See pricing and warranty</a></div>
    <ul>{check_items}</ul>
  </div>
</section>
<section class="block steps-block" id="how-it-works" aria-labelledby="steps-title">
  <div class="wrap">
    <div class="center-heading"><p class="eyebrow">How it works</p><h2 id="steps-title">Book a same-day visit in three steps</h2></div>
    <ol class="steps-grid">{step_items}</ol>
  </div>
</section>
{work}
<section class="block coverage-block" id="coverage" aria-labelledby="coverage-title">
  <div class="wrap coverage-grid">
    <div><h2 id="coverage-title">24/7 electricians across all of <em>Lahore</em></h2><p>We cover the whole city. Searching for an electrician near you? WhatsApp your society, phase or block and we’ll confirm how soon we can be there.</p></div>
    <div class="coverage-links">{area_links}<a class="action yellow" href="/areas/">See all Lahore areas</a></div>
  </div>
</section>
<section class="block faq-block" id="faq" aria-labelledby="faq-title">
  <div class="wrap faq-grid">
    <div class="faq-intro">
      <p class="eyebrow">FAQ</p><h2 id="faq-title">Questions before you book?</h2>
      <p>Here are the ones we hear most. Anything else, ask us directly.</p>
      <a class="action blue" href="{e(whatsapp())}">Ask on WhatsApp</a>
      <a class="faq-phone" href="tel:{E164}">or call {PHONE}</a>
    </div>
    <div class="questions">{faq_items}</div>
  </div>
</section>
<section class="book-banner" aria-labelledby="book-title">
  <div class="wrap">
    <div><h2 id="book-title">Need an electrician today?</h2><p>Choose your service and preferred time. We reply 24/7.</p></div>
    <div class="book-actions">{booking_button()}{phone_button()}</div>
  </div>
</section>'''
    return layout(active="home", path="/", title=SEO["home"]["title"], description=SEO["home"]["description"],
                  main=main, preview=preview, graph=[organization(), lead_electrician(), faq_schema(home_faq),
                  {"@type": "WebSite", "@id": ORIGIN + "/#website", "name": BUSINESS, "url": ORIGIN + "/"}])


def bread_markup(name, *, service=False, parent=None):
    parent = ("Services", "/services/") if service else parent
    category = f'<span aria-hidden="true">/</span><a href="{e(parent[1])}">{e(parent[0])}</a>' if parent else ""
    return f'<nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">Home</a>{category}<span aria-hidden="true">/</span><span aria-current="page">{e(name)}</span></nav>'


def page_hero(name, title, lede, *, category="", side="", actions="", extra="", service=False, parent=None, highlight=""):
    eyebrow = f'<p class="inside-kicker">{e(category)}</p>' if category else ""
    buttons = f'<div class="inside-actions">{actions}</div>' if actions else ""
    title_html = e(title)
    if highlight and highlight in title:
        before, phrase, after = title.partition(highlight)
        title_html = f'{e(before)}<mark>{e(phrase)}</mark>{e(after)}'
    side_markup = f'<div class="inside-side">{side}</div>' if side else ""
    return f'''
<section class="inside-hero{' inside-hero-compact' if not side else ''}" aria-labelledby="page-title">
  <div class="wrap">
    {bread_markup(name, service=service, parent=parent)}
    <div class="inside-head{" inside-split" if side else ""}">
      <div class="inside-copy">
        {eyebrow}
        <h1 id="page-title">{title_html}</h1>
        <p class="inside-lede">{e(lede)}</p>
        {buttons}{extra}
      </div>
      {side_markup}
    </div>
  </div>
</section>'''


def page_photo(key, alt):
    photo = image(key, alt, eager=True, sizes="(max-width: 760px) 93vw, (max-width: 1380px) 46vw, 610px")
    return f'<div class="inside-picture">{photo}</div>'


def booking_band(service=None, *, heading="Need an electrician today?", lede="Tell us what you need and where you are in Lahore."):
    if service == "emergency":
        heading = "Power trouble right now?"
        lede = "Call or WhatsApp for 24/7 emergency service and same-day visits across Lahore."
        actions = emergency_actions()
    else:
        actions = whatsapp_button(service=service, style="blue") + booking_button(service=service, style="border")
    return f'''
<section class="book-banner" aria-labelledby="inside-book-title">
  <div class="wrap">
    <div><h2 id="inside-book-title">{heading}</h2><p>{lede}</p></div>
    <div class="book-actions">{actions}</div>
  </div>
</section>'''


def services_page(preview):
    groups = []
    directory_links = []
    for index, (heading, glyph, keys) in enumerate(SERVICE_GROUPS):
        cards = []
        for key in keys:
            service = BY_KEY.get(key)
            if service:
                cards.append(f'''
<a class="directory-card" href="{service_url(service)}">
  <span class="directory-photo">{image(service.get("image", key), "", sizes="(max-width: 540px) 91vw, (max-width: 900px) 44vw, 30vw")}</span>
  <span class="directory-card-copy">
    <span class="tile">{icon(service["icon"])}</span>
    <strong>{e(service["name"])}</strong><span>{e(service["short"])}</span>
    {card_action("View service")}
  </span>
</a>''')
        if cards:
            directory_links.append(
                f'<li><a href="#directory-{index}"><span class="tile">{icon(glyph)}</span>'
                f'<span><strong>{e(heading)}</strong><small>{len(cards)} {"services" if len(cards) != 1 else "service"}</small></span></a></li>'
            )
            groups.append(f'''
<section class="directory-section" id="directory-{index}" aria-labelledby="directory-title-{index}">
  <h2 id="directory-title-{index}">{e(heading)}</h2>
  <div class="directory-grid">{"".join(cards)}</div>
</section>''')
    path = "/services/"
    seo = SEO["services"]
    side = f'''
<nav class="hero-panel blue-panel" aria-label="Service categories">
  <h2>Find the service you need</h2>
  <ul class="panel-links">{"".join(directory_links)}</ul>
</nav>'''
    hero = page_hero(
        "Services", seo["heading"],
        "Choose your service and see what the visit covers. Rs 500 visit fee, an estimate before work, and a 15-day warranty.",
        side=side,
        actions=visit_actions(),
        highlight="Lahore",
    )
    main = f'''
{hero}
<div class="block wrap directory" id="browse-services">{"".join(groups)}</div>
{booking_band(heading="Which electrician service do you need?", lede="Share the problem and we’ll help you choose the right service.")}'''
    return layout(active="services", path=path, title=seo["title"],
                  description=seo["description"], main=main, preview=preview,
                  graph=[organization(), breadcrumb("Services", path)])


def safety_markup(kind):
    guidance = {
        "fire": 'For a fire or immediate danger, move to safety and call Punjab Rescue <a href="tel:1122">1122</a>.',
        "gas": 'If you smell gas, leave the premises and call SNGPL on <a href="tel:1199">1199</a> from a safe place.',
    }
    if kind in guidance:
        return f'<p class="service-safety">{icon("shield")}<span>{guidance[kind]}</span></p>'
    return ""

def feature_cards(items, *, kind=""):
    cards = "".join(
        f'<article class="feature-card"><span class="tile">{icon(glyph)}</span>'
        f'<h3>{e(title)}</h3><p>{e(copy)}</p></article>' for glyph, title, copy in items
    )
    return f'<div class="feature-grid {kind}">{cards}</div>'


def house_wiring_projects():
    stages = (
        ("Site visit", "The electrician reviews the property, drawings and the points you need. The site visit fee is Rs 500."),
        ("Written quote", "Review the scope and the separate materials and labour costs, then agree the schedule for each floor or stage."),
        ("Wiring work", "The team follows the agreed circuit and fitting plan as each floor or stage is ready."),
        ("Test and hand over", "The electrician tests the circuits and explains the completed work and 15-day work warranty."),
    )
    steps = "".join(f'<li><span>{i}</span><h3>{name}</h3><p>{copy}</p></li>'
                    for i, (name, copy) in enumerate(stages, 1))
    sizes = (
        ("lighting", "5 marla", "Plan switch and socket points, room lighting and the loads needed for each floor."),
        ("wiring", "10 marla", "Map the main board, floor circuits and backup points alongside the room layout."),
        ("house-wiring", "1 kanal", "Plan circuits and distribution across floors, outdoor areas and larger appliances."),
    )
    projects = "".join(f'''
<article class="project-card">
  <div class="directory-photo">{image(key, "", sizes="(max-width: 640px) 92vw, 32vw")}</div>
  <div><h3>{size} homes</h3><p>{copy}</p></div>
</article>''' for key, size, copy in sizes)
    return f'''
<section class="block service-process" aria-labelledby="wiring-process">
  <div class="wrap"><h2 id="wiring-process">How a wiring project works</h2><ol class="steps-grid">{steps}</ol></div>
</section>
<section class="block" aria-labelledby="wiring-projects">
  <div class="wrap"><h2 id="wiring-projects">House wiring project types</h2>
    <p class="section-lede">What to discuss at your site visit for a 5 marla, 10 marla or 1 kanal home.</p>
    <div class="feature-grid">{projects}</div>
  </div>
</section>'''


def service_feature(key, detail):
    if key == "house-wiring":
        return house_wiring_projects()
    if "feature" not in detail:
        return ""
    title, items = detail["feature"]
    cards = feature_cards(items, kind="ups-paths" if key == "ups" else "")
    return f'<section class="block service-feature" aria-labelledby="service-feature"><div class="wrap"><h2 id="service-feature">{e(title)}</h2>{cards}</div></section>'


def service_page(service, detail, preview):
    key = service["key"]
    path = service_url(service)
    name = service["name"]
    seo = SEO[key]
    title = seo["heading"]
    media = service.get("image", key)
    booking_label = "Book a Rs 500 site visit" if key == "house-wiring" else "Book a Visit"
    buttons = emergency_actions() if key == "emergency" else visit_actions(service=key, booking_label=booking_label)
    answer = quick_answer(key)
    extra = safety_markup(detail.get("safety"))
    scope_answer = ""
    if key == "emergency":
        cases = ("Short circuit", "Breaker keeps tripping", "Half the house has no power", "Burning smell",
                 "Sparking switch or socket", "Everything trips when the UPS switches over")
        cards = "".join(f'<a class="related-card" href="{e(whatsapp(name, message=f"Hi Miraj Home Services, I need an emergency electrician in Lahore. Problem: {case}. My area: "))}"><span class="tile">{icon("bolt")}</span><strong>{e(case)}</strong></a>' for case in cases)
        extra += f'<section class="emergency-cases"><h2>What’s happening?</h2><div class="related-grid">{cards}</div></section>'
        scope_answer = answer
        detail = {**detail, "heading": "What an emergency visit covers", "work": [
            ("Safety check", "The electrician assesses the fault and isolates the affected circuit if needed."),
            ("Find the cause", "The technician checks the DB board, breakers, sockets and any affected appliances."),
            ("Explain and estimate", "We explain what failed, what needs replacing and the price for your approval."),
            ("Repair and test", "After you approve, the electrician makes the repair and tests affected circuits. Our work carries a 15-day warranty."),
        ]}
    else:
        extra += answer
    hero = page_hero(
        name, title, detail["lede"], category="24/7 emergency" if key == "emergency" else "Lahore home visits",
        side=page_photo(media, detail["alt"]), actions=buttons, service=True, highlight="Lahore", extra=extra,
    )
    scope = "".join(f'<li><span class="tile">{icon("check")}</span><div><h3>{e(label)}</h3><p>{e(text)}</p></div></li>'
                    for label, text in detail["work"])
    choices = ""
    if service.get("booking_options"):
        links = "".join(f'<li><a {booking_attributes(key, note=option)}>{icon("calendar")}{e(option)}</a></li>'
                        for option in service["booking_options"])
        choices = f'<div class="visit-options"><h3>Ask about a specific job</h3><ul>{links}</ul></div>'
    related = "".join(f'''
<a class="related-card" href="{service_url(BY_KEY[k])}">
  <span class="tile">{icon(BY_KEY[k]["icon"])}</span>
  <span><strong>{e(BY_KEY[k]["name"])}</strong><span>{e(BY_KEY[k]["short"])}</span>{card_action("View service")}</span>
</a>''' for k in detail["related"] if k in BY_KEY)
    related_section = ""
    if related:
        related_section = f'''
<section class="block" id="related-services" aria-labelledby="related-title">
  <div class="wrap">
    <div class="related-heading"><h2 id="related-title">Related services</h2><a class="inside-link" href="/services/">View all services</a></div>
    <div class="related-grid">{related}</div>
  </div>
</section>'''
    main = f'''
{hero}
{service_feature(key, detail)}
<section class="block" id="service-work" aria-labelledby="service-work-title">
  <div class="wrap scope-layout">
    <div>
      <h2 id="service-work-title">{e(detail["heading"])}</h2>
      <p class="section-lede">{e(detail["intro"])}</p>
      {scope_answer}
      <ul class="scope-grid">{scope}</ul>
    </div>
    <aside class="visit-card">
      <span class="tile">{icon("calendar")}</span>
      <h2>Before your visit</h2>
      <p>{e(detail["visit"])}</p>
      <p class="fee-row">{icon("receipt")} Rs 500 visit fee. Approve the repair estimate after inspection. 15-day warranty on work.</p>
      <a class="inside-link" href="/pricing/">See pricing and warranty</a>
      <a class="inside-link" href="/areas/">DHA, Johar Town, Gulberg, Model Town and all Lahore areas</a>
      {choices}
    </aside>
  </div>
</section>
<section class="block service-faq" id="service-faq" aria-labelledby="service-faq-title">
  <div class="wrap service-faq-grid">
    <div class="faq-intro"><h2 id="service-faq-title">Common questions</h2><p class="section-lede">For visit fees, timing and booking, see the <a class="inside-link" href="/faq/">general FAQ</a>.</p></div>
    <div class="questions page-questions">{faq(detail["faq"])}</div>
  </div>
</section>
{related_section}
{booking_band(key, heading=detail["cta"][0], lede=detail["cta"][1])}'''
    schema = {
        "@type": "Service",
        "@id": ORIGIN + path + "#service",
        "name": title,
        "description": detail["description"],
        "url": ORIGIN + path,
        "serviceType": name,
        "provider": {"@id": ORIGIN + "/#business"},
        "areaServed": {"@type": "City", "name": "Lahore"},
        "availableChannel": {"@type": "ServiceChannel", "servicePhone": {
            "@type": "ContactPoint", "telephone": E164, "contactType": "customer service",
            "availableLanguage": ["English", "Urdu"],
        }},
        "offers": {"@type": "Offer", "description": "Visit fee", "price": "500", "priceCurrency": "PKR"},
    }
    return layout(active=key, path=path, title=seo["title"],
                  description=seo["description"],
                  main=main, preview=preview, graph=[organization(), schema, faq_schema(detail["faq"]),
                  breadcrumb(name, path, service=True)])


def areas_page(preview):
    seo = SEO["areas"]
    chips = "".join(f'<a href="{area_link(name, preview)}">{icon("pin")}{e(name)}</a>' for name in HOME_AREAS)
    side = f"""
<div class="hero-panel area-summary">
  <span class="tile">{icon("pin")}</span>
  <h2>Find your neighbourhood</h2>
  <div class="area-chips">{chips}</div>
  <a class="inside-link" href="#lahore-neighbourhoods">See all Lahore areas</a>
</div>"""
    hero = page_hero(
        "Service Areas", seo["heading"],
        "Request a visit from anywhere in Lahore. Send your neighbourhood, phase or block so we can confirm the technician, visit fee and time.",
        category="Lahore, Pakistan", side=side, actions=visit_actions(),
        extra=quick_answer("areas"), highlight="Lahore",
    )
    priority = []
    for area in DATA["area_pages"]:
        name = area["anchor"]
        link = area_link(name, preview)
        has_page = not link.startswith("/areas/#")
        area_action = f'href="{e(link)}"' if has_page else booking_attributes(area=name)
        priority.append(f"""
<a class="area-card" id="{area_id(name)}" {area_action}>
  <span class="tile">{icon("pin")}</span><div><h3>{e(area["name"])}</h3><p>{e(area["local_heading"])}</p>{card_action("View area services" if has_page else "Request a visit")}</div>
</a>""")
    remaining = "".join(f'<li id="{area_id(name)}">{e(name)}</li>' for name in other_areas())
    main = f"""
{hero}
<section class="block" id="lahore-neighbourhoods" aria-labelledby="neighbourhood-title">
  <div class="wrap">
    <div class="inside-section-head"><h2 id="neighbourhood-title">Lahore neighbourhoods</h2></div>
    <div class="area-grid area-primary">{"".join(priority)}</div>
    <h3 class="more-areas-title">More Lahore areas we cover</h3>
    <ul class="more-areas">{remaining}</ul>
    <p class="area-extra">Searching for an electrician near you in Lahore? <a class="inside-link" href="/book-visit/">Send us your location</a> and a nearby landmark so we can confirm the visit.</p>
  </div>
</section>
{booking_band(heading="Need an electrician in your area?", lede="Send your Lahore neighbourhood and a nearby landmark on WhatsApp.")}"""
    path = "/areas/"
    return layout(active="areas", path=path, title=seo["title"], description=seo["description"],
                  main=main, preview=preview, graph=[organization(), breadcrumb("Service Areas", path)])


def area_page(area, preview):
    name = area["name"]
    path = f'/areas/{area["slug"]}/'
    title = f"Electrician in {name}"
    answer = f"Miraj Home Services offers same-day visits and 24/7 emergency service in {name}. Rs 500 visit fee, repair quoted first, 15-day warranty. Add your {area['address'].lower()} when you message us."
    items = (
        (f"Which parts of {name} do you cover?", f"We cover all of {name}. To arrange access, send your {area['address'].lower()}."),
        (f"How quickly can you reach {name}?", "We offer same-day visits and 24/7 emergency service. WhatsApp your location to confirm an arrival time."),
        (f"How much does a visit in {name} cost?", "The visit fee is Rs 500. The repair quote comes after inspection and work starts when you approve it."),
    )
    request = booking_attributes(area=area["anchor"])
    actions = visit_actions(area=area["anchor"])
    quick = f'<aside class="quick-answer"><span class="tile" aria-hidden="true">?</span><div><span>Quick answer</span><p>{e(answer)}</p></div></aside>'
    side = f'''
<div class="hero-panel blue-panel area-visit">
  <span class="tile">{icon("pin")}</span>
  <h2>Planning a visit in {e(name)}?</h2>
  <p>Share your {e(area["address"].lower())} so the technician can find your address.</p>
  <div class="area-chips">
    <a href="#area-coverage">Coverage details</a>
    <a href="#area-services">Available services</a>
  </div>
</div>'''
    hero = page_hero(name, title, f"Same-day home visits and 24/7 emergency electrical help in {name}.",
                     side=side, actions=actions, extra=quick, parent=("Service Areas", "/areas/"), highlight=name)
    jobs = jobs_section(area_jobs(area), f"Work we’ve done in {name}")
    phases = area.get("phases", ())
    coverage = "".join(f"<li>{e(phase)}</li>" for phase in phases)
    coverage = f'<ul class="more-areas">{coverage}</ul>' if phases else ""
    descriptions = area.get("service_notes", {})
    services = "".join(
        f'<a class="related-card" href="{service_url(BY_KEY[key])}"><span class="tile">{icon(BY_KEY[key]["icon"])}</span>'
        f'<span><strong>{e(BY_KEY[key]["name"])}</strong><span>{e(descriptions.get(key, BY_KEY[key]["short"]))}</span>{card_action("View service")}</span></a>'
        for key in area["services"] if key in BY_KEY
    )
    job_cards = feature_cards(area["common_jobs"]) if area.get("common_jobs") else ""
    main = f"""
{hero}
<section class="block"><div class="wrap"><div class="section-duo"><div><p class="eyebrow">Common jobs in {e(name)}</p><h2>{e(area["local_heading"])}</h2></div><p>{e(area["local_note"])}</p></div>{job_cards}</div></section>
{jobs}
<section class="block coverage-block" id="area-coverage"><div class="wrap coverage-grid"><div><h2>Coverage in <em>{e(name)}</em></h2></div><div><p>We cover all of {e(name)}. For a visit, include your {e(area["address"].lower())}.</p>{coverage}</div></div></section>
<section class="block area-services" id="area-services"><div class="wrap"><h2>Services for {e(name)}</h2><div class="related-grid">{services}</div></div></section>
<section class="block service-faq"><div class="wrap service-faq-grid">
  <div class="faq-intro"><h2>{e(name)} questions</h2><p><a class="inside-link" href="/areas/">All Lahore areas</a></p></div>
  <div class="questions page-questions">{faq(items)}</div>
</div></section>
<section class="book-banner"><div class="wrap"><div><h2>Need an electrician in {e(name)}?</h2><p>Share your {e(area["address"].lower())} for a home visit.</p></div><div class="book-actions">{whatsapp_button(area=area["anchor"], style="blue")}<a class="action border" {request}>{icon("calendar")}Book a Visit</a></div></div></section>"""
    trail = breadcrumb(name, path)
    trail["itemListElement"].insert(1, {"@type": "ListItem", "position": 2, "name": "Service Areas", "item": ORIGIN + "/areas/"})
    trail["itemListElement"][-1]["position"] = 3
    schema = {"@type": "Service", "name": title, "serviceType": "Electrician",
              "provider": {"@id": ORIGIN + "/#business"}, "areaServed": {"@type": "Place", "name": name}}
    return layout(active="area", path=path, title=f"{title} | 24/7 | Miraj",
                  description=f"24/7 electrical repairs and same-day visits in {name}. Call Miraj for wiring, DB boards and backup faults. Rs 500 visit fee.",
                  main=main, preview=preview, graph=[organization(), schema, trail, faq_schema(items)])


def contact_page(preview):
    seo = SEO["contact"]
    side = f'''
<div class="hero-panel booking-entry">
  <div class="panel-heading"><span class="tile">{icon("calendar")}</span><h2>Your visit request</h2></div>
  <ol>
    <li>Select a service</li>
    <li>Choose a preferred date and time</li>
    <li>Enter your contact and address details</li>
  </ol>
  {booking_button("Start booking", style="border")}
  <p>Choose Right now / ASAP for emergencies. We confirm visits on WhatsApp.</p>
  <noscript><a class="inside-link" href="{e(whatsapp())}">Request a visit directly on WhatsApp</a></noscript>
</div>'''
    hero = page_hero(
        "Book a Visit", seo["heading"],
        "Same-day visits and 24/7 emergency service across Lahore. Rs 500 visit fee and a 15-day warranty on our work.",
        category="Same-day visits", side=side, actions=whatsapp_button() + phone_button(),
        highlight="Lahore",
    )
    main = f'''
<div id="appointment">{hero}</div>
<section class="block contact-expectations" aria-labelledby="contact-details">
  <div class="wrap">
    <div class="inside-section-head"><h2 id="contact-details">What to share</h2><a class="inside-link" href="/areas/">Check Lahore service areas</a></div>
    <ul class="contact-guide">
      <li><span class="tile">{icon("pin")}</span><div><h3>Your neighbourhood</h3><p>Include your Lahore area, block or phase and a nearby landmark.</p></div></li>
      <li><span class="tile">{icon("grid")}</span><div><h3>The job you need</h3><p>Describe what stopped working or what you want installed.</p></div></li>
      <li><span class="tile">{icon("receipt")}</span><div><h3>Useful details</h3><p>For appliances, include the model and any error shown. A photo can help if it’s safe to take one.</p></div></li>
    </ul>
  </div>
</section>
<section class="block" aria-label="Visit fees and availability">
  <div class="wrap section-duo">
    <div><p class="eyebrow">Before you confirm</p><h2>When we can visit and what it costs</h2></div>
    <div><p>We confirm the technician, the visit fee and a time before you book. After inspection, review the proposed work, parts and repair estimate before deciding whether to proceed.</p><a class="inside-link" href="/faq/">Read the booking FAQ</a></div>
  </div>
</section>
<section class="book-banner" id="contact-inquiry" aria-labelledby="direct-contact-title">
  <div class="wrap">
    <div><h2 id="direct-contact-title">Have a question before you book?</h2><p>Share the issue and your Lahore area.</p></div>
    <div class="book-actions">{whatsapp_button(style="blue")}{phone_button()}</div>
  </div>
</section>'''
    path = "/book-visit/"
    return layout(active="contact", path=path, title=seo["title"],
                  description=seo["description"],
                  main=main, preview=preview, graph=[organization(), breadcrumb("Book a Visit", path)])


def about_page(preview):
    seo = SEO["about"]
    facts = (
        ("Name", f"{BUSINESS}, the home repair and maintenance branch of {PARENT_NAME}"),
        ("Owner and lead electrician, Miraj Home Services", OWNER),
        ("Experience", "9 years in electrical work"),
        ("Cities worked in", ", ".join(CITIES)),
        ("Specialities", "Complete house wiring, DB boards, emergency repairs, UPS/inverter, AC, geyser and solar maintenance"),
        ("Service area", "All of Lahore"),
        ("Availability", "Same-day visits and 24/7 emergency service"),
        ("Visit fee and warranty", "Rs 500 · 15 days on our work"),
        ("Contact", f"{PHONE} · {EMAIL}"),
    )
    fact_list = "".join(f"<div><dt>{e(label)}</dt><dd>{e(value)}</dd></div>" for label, value in facts)
    cities = "".join(f'<li>{city}<small>{"Now based here" if city == "Lahore" else "Past work"}</small></li>' for city in CITIES)
    hero = page_hero(
        "About Miraj", seo["heading"],
        "Nine years of wiring homes. Now, all of Lahore. Lead electrician Shakeel Sukhera and his team carry out electrical work and home repairs across the city.",
        category="Meet your electrician", side=lead_visual(eager=True),
        actions=visit_actions(),
        highlight=BUSINESS,
    )
    main = f'''
{hero}
<section class="block" id="shakeel"><div class="wrap section-duo about-story">
  <div><h2>From house contracts across Pakistan to his own Lahore company</h2>
  <p>Shakeel Sukhera has spent 9 years wiring and repairing homes across Pakistan, from Karachi and Sukkur to Multan, Faisalabad, Peshawar and Lahore. For years he took complete house wiring contracts for builders and homeowners.</p>
  <p>{BUSINESS} is the home repair and maintenance branch of <a class="inside-link" href="{PARENT}">{PARENT_NAME}</a>. The team provides a clear visit fee and a written estimate before work starts.</p></div>
  <dl class="business-facts">{fact_list}</dl>
</div></section>
<section class="block coverage-block"><div class="wrap"><p class="eyebrow">Where Shakeel has worked</p><h2>Six cities. One standard of work.</h2><ul class="work-cities">{cities}</ul></div></section>
<section class="block about-video-section" aria-labelledby="about-video-title">
  <div class="wrap">
    <div class="intro-split">
      <div><h2 id="about-video-title">How a Miraj home visit works</h2></div>
      <p>See how to request a visit, confirm the fee and review the repair estimate before work starts.</p>
    </div>
    {intro_video()}
  </div>
</section>
<section class="block" aria-labelledby="about-values">
  <div class="wrap">
    <h2 id="about-values">What to expect on every visit</h2>
    <ul class="contact-guide about-guide">
      <li><span class="tile">{icon("clock")}</span><div><h3>Same-day visits</h3><p>Call or WhatsApp for 24/7 emergency service across Lahore.</p></div></li>
      <li><span class="tile">{icon("cash")}</span><div><h3>Rs 500 visit fee</h3><p>We confirm the charge and arrival time before the visit.</p></div></li>
      <li><span class="tile">{icon("receipt")}</span><div><h3>Estimate before work</h3><p>You approve the repair and the price first.</p></div></li>
      <li><span class="tile">{icon("shield")}</span><div><h3>15-day warranty</h3><p>Our work carries a 15-day warranty.</p></div></li>
    </ul>
  </div>
</section>
{booking_band(heading="Talk to Shakeel’s team", lede="Ask about your home’s electrical work or arrange a visit in Lahore.")}'''
    path = "/about/"
    return layout(active="about", path=path, title=seo["title"], description=seo["description"],
                  main=main, preview=preview, graph=[organization(), lead_electrician(), breadcrumb("About Miraj", path),
                  {"@type": "AboutPage", "url": ORIGIN + path, "mainEntity": {"@id": ORIGIN + "/about/#shakeel"}}])


def faq_page(preview):
    groups = (
        ("Booking and availability", SEO["home"]["faq"]),
        ("Visit fees and repair estimates", [
            ("When do you confirm the visit fee?", "The visit fee is Rs 500. We confirm the charge and appointment time before arrival. The repair estimate follows inspection."),
            ("Do you start repairs during the first visit?", "Once we understand the fault, the technician explains the work, parts and price. You can approve the estimate then or discuss when the repair can be completed."),
            ("What does the warranty cover?", "Our work carries a 15-day warranty. Confirm any part-specific terms with us before you approve the estimate."),
        ]),
        ("Choosing the right service", [
            ("Can you look at a water motor that won’t start?", "Choose Wiring & DB board and tell us what happens when you switch the motor on. We can assess its electrical supply, connection or switch and explain any next steps."),
            ("Can I request an electrical safety inspection?", "Choose Wiring & DB board and tell us which circuits or fittings you want assessed. The electrician will confirm what the visit can cover."),
            ("Where can I see all your repair and installation services?", "Use the Services directory to choose the kind of work. Each service page lists the scope and details to share before booking."),
        ]),
    )
    blocks = "".join(f'''
<section class="faq-topic" aria-labelledby="faq-topic-{index}">
  <h2 id="faq-topic-{index}">{e(heading)}</h2>
  <div class="questions page-questions">{faq(items)}</div>
</section>''' for index, (heading, items) in enumerate(groups))
    path = "/faq/"
    description = "Answers about Miraj Home Services in Lahore, including visit fees, availability, WhatsApp booking, repair estimates and choosing a service."
    hero = page_hero(
        "FAQ", "Questions before you book?",
        "Find out how to request a home visit, what we confirm in advance and how to choose the service you need.",
        actions=visit_actions(),
        highlight="before you book",
    )
    main = f'''
{hero}
<div class="block wrap info-layout" id="faq-topics">
  <aside class="info-nav">
    <h2>Quick links</h2>
    <a {booking_attributes()}>Book a visit</a><a href="/services/">All services</a>
    <a href="/wiring-db-board-repair-lahore/">Wiring &amp; DB board</a><a href="/areas/">Check service areas</a><a href="/pricing/">Pricing and warranty</a>
  </aside>
  <div class="faq-topics">{blocks}</div>
</div>
{booking_band(heading="Still have a question?", lede="Ask on WhatsApp about your service, visit fee or booking.")}'''
    return layout(active="faq", path=path, title="Home Service Booking FAQ | Miraj Home Services",
                  description=description, main=main, preview=preview,
                  graph=[organization(), breadcrumb("FAQ", path), faq_schema([item for _, items in groups for item in items])])


def pricing_page(preview):
    path = "/pricing/"
    seo = SEO["pricing"]
    cards = (
        ("cash", "Visit fee", "Rs 500", "Travel to your Lahore address, on-site inspection and diagnosis."),
        ("receipt", "Repair estimate", "You approve", "After inspection we explain the parts, labour and price before work begins."),
        ("shield", "Warranty", "15 days", "Our work is covered for 15 days. Message us with your job date and a photo if the same fault returns."),
    )
    terms = "".join(
        f'<div class="price-term"><span class="tile">{icon(glyph)}</span><div><h2>{label}</h2><strong>{price}</strong><p>{copy}</p></div></div>'
        for glyph, label, price, copy in cards
    )
    side = f'<section class="hero-panel price-panel" aria-label="Visit pricing">{terms}</section>'
    items = (
        ("What does the Rs 500 include?", "The visit fee covers travel, inspection and diagnosis. We quote the repair after seeing the problem."),
        ("Do I approve the price first?", "Yes. The technician shares the work, parts and price after inspection. The repair starts once you approve it."),
        ("How do I claim the 15-day warranty?", "WhatsApp your original job date and describe what happened. Add a photo if you have one so the team can arrange a follow-up."),
        ("Does the warranty include parts?", "The 15-day warranty applies to our work. Ask the technician about the terms for the parts in your repair estimate."),
    )
    hero = page_hero(
        "Pricing", seo["heading"], "A clear visit fee, an estimate you approve and a warranty on our work.",
        side=side, actions=visit_actions(), extra=quick_answer("pricing"),
        highlight="warranty",
    )
    main = f'''
{hero}
<section class="block expectations"><div class="wrap expectations-grid">
  <div><p class="eyebrow">Repair estimate</p><h2>Every job is different, so we quote after seeing it.</h2></div>
  <ul>
    <li><span>{icon("check")}</span>The work needed and the labour involved</li>
    <li><span>{icon("check")}</span>Parts or materials the job requires</li>
    <li><span>{icon("check")}</span>The size and complexity of the job</li>
    <li><span>{icon("check")}</span>For house wiring, the covered area and number of points</li>
  </ul>
</div></section>
<section class="block service-faq"><div class="wrap service-faq-grid">
  <div class="faq-intro"><h2>Pricing questions</h2><a class="action blue" href="{e(whatsapp(message="Hi Miraj Home Services, I have a question about pricing."))}">{icon("whatsapp")}Ask on WhatsApp</a></div>
  <div class="questions page-questions">{faq(items)}</div>
</div></section>
{booking_band(heading="Questions about the Rs 500 visit fee?", lede="Ask what the visit covers and how the repair quote is prepared.")}'''
    return layout(active="pricing", path=path, title=seo["title"], description=seo["description"],
                  main=main, preview=preview, graph=[organization(), breadcrumb("Pricing", path), faq_schema(items)])


def information_page(*, active, path, title, lede, sections, preview):
    links = "".join(f'<a href="#policy-{index}">{e(heading)}</a>' for index, (heading, _) in enumerate(sections))
    items = "".join(f'<section class="info-article" id="policy-{index}"><h2>{e(heading)}</h2>{copy}</section>'
                    for index, (heading, copy) in enumerate(sections))
    side = f'<nav class="hero-panel blue-panel info-hero-nav" aria-label="On this page"><h2>On this page</h2><div>{links}</div></nav>'
    hero = page_hero(title, title, lede, side=side, highlight=title.split()[-1])
    main = f'''
{hero}
<div class="block wrap info-content">{items}</div>'''
    return layout(active=active, path=path, title=f"{title} | {BUSINESS}",
                  description=lede, main=main, preview=preview,
                  graph=[organization(), breadcrumb(title, path)])


def privacy_page(preview):
    return information_page(
        active="privacy",
        path="/privacy/",
        title="Privacy Policy",
        lede="How Miraj Home Services handles service enquiries and what to expect when you contact us.",
        sections=[
            ("Website visits", "<p>The booking and contact steps prepare a WhatsApp message in your browser. The site does not save your answers in a customer account or booking database. Our hosting provider may process basic connection information to deliver and protect the site.</p>"),
            ("Details you choose to share", "<p>If you reach us by phone, WhatsApp or email, you may share your name, contact details, Lahore neighbourhood and information about the repair. We use what you share to respond to your enquiry, discuss availability and arrange the visit if you choose to proceed.</p>"),
            ("External services", '<p>Phone, email and WhatsApp links open your chosen communication service. Those services handle information under their own privacy policies. <a class="inside-link" href="https://www.whatsapp.com/legal/privacy-policy">Read the WhatsApp Privacy Policy</a>.</p>'),
            ("Privacy questions", f'<p>For a question about details you’ve shared with Miraj Home Services, email <a class="inside-link" href="mailto:{EMAIL}">{EMAIL}</a>.</p>'),
        ],
        preview=preview,
    )


def terms_page(preview):
    return information_page(
        active="terms",
        path="/terms/",
        title="Terms of Service",
        lede="What to confirm when you request a Miraj Home Services visit in Lahore.",
        sections=[
            ("Coverage and visits", "<p>Choose a preferred date and time for a scheduled visit or choose Right now / ASAP for 24/7 emergency service. Your appointment is confirmed when the team replies on WhatsApp with the visit fee and arrival time.</p>"),
            ("Visit fee and estimates", '<p>The visit fee is Rs 500. The technician will discuss the work, parts and estimated cost after inspection. Please agree on the work and price before it starts. See <a class="inside-link" href="/pricing/">pricing and warranty</a>.</p>'),
            ("Changes and follow-up", f'<p>To change a visit or ask about completed work, call <a class="inside-link" href="tel:{E164}">{PHONE}</a> or <a class="inside-link" href="{e(whatsapp())}">contact us on WhatsApp</a>. Confirm any service-specific follow-up or warranty terms with the team.</p>'),
        ],
        preview=preview,
    )


def sitemap_page(groups, preview):
    panels = []
    for (heading, _, links), glyph in zip(groups, ("bolt", "grid", "pin"), strict=True):
        items = "".join(f'<li><a href="{e(path)}">{e(label)}<span aria-hidden="true">→</span></a></li>'
                        for label, path in links if path != SITEMAP_PATH)
        panels.append(f'''
<section class="info-nav sitemap-panel">
  <h2><span class="tile">{icon(glyph)}</span>{e(heading)}</h2>
  <ul>{items}</ul>
</section>''')
    description = "Find Miraj’s home services, Lahore coverage, pricing and booking pages."
    main = f'''
{page_hero("Sitemap", "Sitemap", description)}
<div class="block wrap">
  <nav class="sitemap-grid" aria-label="Site directory">{"".join(panels)}</nav>
  <div class="sitemap-files"><a class="inside-link" href="/{SITEMAP_INDEX}">XML sitemap index</a>{'' if preview else '<a class="inside-link" href="/llms.txt">AI reference (llms.txt)</a>'}</div>
</div>'''
    return layout(active="sitemap", path=SITEMAP_PATH, title=f"Sitemap | {BUSINESS}", description=description,
                  main=main, preview=preview, graph=[organization(), breadcrumb("Sitemap", SITEMAP_PATH)])


def write_xml_sitemap(destination, root, entry, paths):
    locations = "".join(f"  <{entry}><loc>{xml(ORIGIN + path)}</loc></{entry}>\n" for path in paths)
    stylesheet = '<?xml-stylesheet type="text/css" href="/assets/sitemap-index.css"?>\n' if root == "sitemapindex" else ""
    destination.write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n'
                           f'{stylesheet}'
                           f'<{root} xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                           f'{locations}</{root}>\n', encoding="utf-8")


def write_discovery_files(output, groups, preview):
    sitemap_urls = []
    for _, filename, links in groups:
        write_xml_sitemap(output / filename, "urlset", "url", (path for _, path in links))
        sitemap_urls.append(f"/{filename}")
    write_xml_sitemap(output / SITEMAP_INDEX, "sitemapindex", "sitemap", sitemap_urls)
    write_xml_sitemap(output / "sitemap.xml", "urlset", "url", (path for _, _, links in groups for _, path in links))
    if preview:
        robots = "User-agent: *\nDisallow: /\n"
    else:
        agents = ("Googlebot", "Bingbot", "OAI-SearchBot", "GPTBot", "ChatGPT-User",
                  "PerplexityBot", "Claude-SearchBot", "ClaudeBot", "*")
        robots = "".join(f"User-agent: {agent}\nAllow: /\n\n" for agent in agents)
        robots += f"Sitemap: {ORIGIN}/{SITEMAP_INDEX}\n"
    (output / "robots.txt").write_text(robots, encoding="utf-8")
    llms = output / "llms.txt"
    if preview:
        llms.unlink(missing_ok=True)
        return
    service_notes = {service_url(service): service["short"] for service in SERVICES}
    sections = []
    for heading, _, links in groups:
        lines = []
        for label, path in links:
            note = f": {service_notes[path]}" if path in service_notes else ""
            lines.append(f"- [{label}]({ORIGIN}{path}){note}")
        sections.append(f"## {heading}\n\n" + "\n".join(lines))
    directory = "\n\n".join(sections)
    llms.write_text(f'''# {BUSINESS}

> {SEO["home"]["description"]}

Miraj Home Services is a division of Miraj Builders. {OWNER} leads the team. Service is available across Lahore, Pakistan. Customers request a visit through WhatsApp and the team confirms the appointment.

## Contact

- [Book a visit]({ORIGIN}/book-visit/): Choose a service and a preferred time or request emergency help.
- [Call {PHONE}](tel:{E164})
- [Message on WhatsApp](https://wa.me/{E164.removeprefix('+')})
- [Email {EMAIL}](mailto:{EMAIL})

{directory}

## Optional

- [XML sitemap index]({ORIGIN}/{SITEMAP_INDEX})
''', encoding="utf-8")


def not_found_page():
    main = page_hero(
        "Page not found", "Page not found",
        "Find the service you need in the directory or return to the Miraj homepage.",
        actions='<a class="action yellow" href="/services/">Browse Services</a><a class="action border" href="/">Go to Homepage</a>',
    )
    return layout(active="404", path="/404.html", title="Page Not Found | Miraj Home Services",
                  description="Find an electrician or repair service on the Miraj Home Services homepage.",
                  main=main, preview=True)


def write_page(output, path, markup):
    destination = output / path.strip("/") / "index.html"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(markup)


def write_alias(output, old_path, new_path):
    write_page(output, old_path, f'''<!doctype html>
<html lang="en-PK"><head><meta charset="utf-8"><meta name="robots" content="noindex, follow">
<link rel="canonical" href="{e(ORIGIN + new_path)}"><meta http-equiv="refresh" content="0; url={e(new_path)}">
<title>Page moved | Miraj Home Services</title></head><body><a href="{e(new_path)}">Continue to the current page</a></body></html>''')


def build(preview, output=None):
    global SERVICES, BY_KEY
    output = output or ROOT / ("dist" if preview else "dist-production")
    SERVICES = [service for service in DATA["services"] if preview or service.get("availability") != "confirm"]
    BY_KEY = {service["key"]: service for service in SERVICES}
    for service in DATA["services"]:
        if service not in SERVICES:
            old_page = output / service["slug"] / "index.html"
            old_page.unlink(missing_ok=True)
    assets = output / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for source in [SRC / "homepage.css", SRC / "inner-pages.css", SRC / "homepage.js", SRC / "booking.css", SRC / "booking.js",
                   SRC / "sitemap-index.css", *(SRC / "fonts").glob("*"), *(SRC / "media").glob("*")]:
        if source.is_file():
            shutil.copyfile(source, assets / source.name)
    shutil.copyfile(SRC / "favicon.ico", output / "favicon.ico")
    details = json.loads((SRC / "service-details.json").read_text())
    for service in SERVICES:
        key = service["key"]
        write_page(output, service_url(service), service_page(service, details[key], preview))
    site_pages = {
        "/": ("Home", home_page),
        "/services/": ("All services", services_page),
        "/areas/": ("All Lahore neighbourhoods", areas_page),
        "/book-visit/": ("Book a visit", contact_page),
        "/about/": ("About Miraj Home Services", about_page),
        "/pricing/": ("Pricing and warranty", pricing_page),
        "/faq/": ("Frequently asked questions", faq_page),
        "/privacy/": ("Privacy Policy", privacy_page),
        "/terms/": ("Terms of Service", terms_page),
    }
    for path, (_, render) in site_pages.items():
        write_page(output, path, render(preview))
    area_links = [(site_pages["/areas/"][0], "/areas/")]
    for area in DATA["area_pages"]:
        path = f'/areas/{area["slug"]}/'
        approved = publish_area(area)
        if preview or approved:
            write_page(output, path, area_page(area, preview))
        else:
            (output / path.strip("/") / "index.html").unlink(missing_ok=True)
        if approved:
            area_links.append((area["name"], path))
    page_links = [(label, path) for path, (label, _) in site_pages.items() if path != "/areas/"]
    page_links.append(("Sitemap", SITEMAP_PATH))
    groups = (
        ("Services", "service-sitemap.xml", [(service["name"], service_url(service)) for service in SERVICES]),
        ("Site pages", "page-sitemap.xml", page_links),
        ("Service areas", "area-sitemap.xml", area_links),
    )
    pages = {path for _, _, links in groups for _, path in links}
    write_page(output, SITEMAP_PATH, sitemap_page(groups, preview))
    for old_path, new_path in DATA["redirects"].items():
        if new_path in pages:
            write_alias(output, old_path, new_path)
        else:
            (output / old_path.strip("/") / "index.html").unlink(missing_ok=True)
    (output / "404.html").write_text(not_found_page())
    write_discovery_files(output, groups, preview)
    if preview:
        (output / ".htaccess").unlink(missing_ok=True)
    else:
        shutil.copyfile(SRC / "hostinger.htaccess", output / ".htaccess")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--production", action="store_true", help="Build files for the public domain.")
    cli.add_argument("--output", type=Path, help="Write to a specific output directory.")
    options = cli.parse_args()
    build(preview=not options.production, output=options.output)
