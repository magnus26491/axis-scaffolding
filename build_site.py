from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont, ImageOps
try:  # pure-python minifiers; CI installs them (see pages.yml). Without them output is just unminified.
    import rcssmin
    import rjsmin
except ImportError:  # pragma: no cover
    rcssmin = rjsmin = None


ROOT = Path(__file__).parent
SITE = "https://www.axisscaffoldingessex.co.uk"
# Bare (non-www) new-domain hostname. GitHub Pages (see CNAME) redirects this
# to SITE automatically at the edge — no application code needed for that
# hop. Kept only for the duplicate-host audit / CI checks below; never used
# to build an outgoing URL.
BARE_SITE = "https://axisscaffoldingessex.co.uk"
OLD_SITE = "https://axisscaffolding.co.uk"
OG_IMAGE_URL = f"{SITE}/public/og-image.jpg"
TODAY = date.today().isoformat()
CONTACT_EMAIL = 'axis-scaffolding@outlook.com'
FORM_ACTION = 'https://formsubmit.co/axis-scaffolding@outlook.com'
# Google Business Profile (supplied by the business). Replaces the old
# maps.google.com/?q=<street address> links, which resolved to the road.
GOOGLE_BUSINESS_URL = "https://share.google/F46FyrQwCSKgjuaC5"
FORM_NEXT = 'https://www.axisscaffoldingessex.co.uk/thank-you'
# Google tag for this site, linked to the Google Ads account (supplied by the
# business). gtag.js loads on every page under Consent Mode v2 with all storage
# denied by default; consent is only upgraded after the visitor accepts via the
# cookie bar — see loadGA4()/applyConsentCategories() in generate_js() below.
GA4_MEASUREMENT_ID: str | None = "G-Y7CLNBBT73"
# Previously confirmed GA4 property (Phase E5A), kept receiving data alongside.
GA4_EXTRA_IDS: list[str] = ["G-J9VHTYEYNW"]


def ga_config_script() -> str:
    return (
        f"<script>window.AXIS_GA4_ID = {json.dumps(GA4_MEASUREMENT_ID)};"
        f"window.AXIS_GA4_EXTRA_IDS = {json.dumps(GA4_EXTRA_IDS)};</script>"
    )

# WhatsApp uses the business mobile shown on the Google Business Profile.
WHATSAPP_E164 = "447895668559"
WHATSAPP_DISPLAY = "07895 668559"
WHATSAPP_URL = f"https://wa.me/{WHATSAPP_E164}?text=Hi%20Axis%20Scaffolding%2C%20I%27d%20like%20a%20scaffolding%20quote."
WHATSAPP_ICON = '<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true" style="vertical-align:-3px;margin-right:0.4rem"><path d="M12.04 2a9.9 9.9 0 0 0-8.5 14.96L2 22l5.19-1.36A9.92 9.92 0 1 0 12.04 2Zm0 18.1a8.2 8.2 0 0 1-4.18-1.14l-.3-.18-3.08.8.82-3-.2-.31a8.2 8.2 0 1 1 6.94 3.83Zm4.5-6.14c-.25-.12-1.46-.72-1.69-.8-.23-.09-.39-.12-.56.12-.16.25-.64.8-.78.97-.14.16-.29.18-.54.06-.25-.12-1.04-.38-1.98-1.22-.73-.65-1.23-1.46-1.37-1.7-.14-.25-.02-.38.1-.5.11-.11.25-.29.37-.43.12-.14.16-.25.25-.41.08-.16.04-.31-.02-.43-.06-.12-.56-1.34-.76-1.84-.2-.48-.4-.42-.56-.42h-.47c-.16 0-.43.06-.65.31-.23.25-.86.84-.86 2.05 0 1.2.88 2.37 1 2.53.12.16 1.73 2.65 4.2 3.72.59.25 1.05.4 1.4.52.59.19 1.13.16 1.55.1.47-.07 1.46-.6 1.66-1.17.2-.58.2-1.07.14-1.17-.06-.1-.23-.16-.48-.29Z"/></svg>'

NAP = {
    "name": "Axis Scaffolding Ltd",
    "address": "Arterial Road, Rayleigh, Essex, SS6 7XT",
    "phone": "01702 820468",
    "phone_e164": "+441702820468",
    "email": CONTACT_EMAIL,
    "company_no": "15050136",
}

# Opening hours: one setting read by the footer and the LocalBusiness structured data.
HOURS = {
    "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    "opens": "07:00",
    "closes": "22:00",
    "label": "Mon–Sun 07:00–22:00",
}

FAQS = [
    (
        "cost",
        "How much does scaffolding cost in Essex?",
        "Residential scaffolding in Essex typically costs £400–£900 for a chimney scaffold, £650–£1,300 for a single-elevation scaffold and £1,350–£2,600 for a full roof scaffold on a standard semi-detached or detached house. The final price depends on scaffold size, height, number of elevations, site access, duration and whether a highway licence is required. We provide clear, itemised quotations — call 01702 820468 or use the quote form for a no-obligation price.",
    ),
    (
        "speed",
        "How quickly can scaffolding be erected?",
        "Most standard South Essex domestic and commercial jobs are scheduled within 2–5 working days once a quote is approved. Emergency scaffolding for urgent structural or storm-damage situations is prioritised — call 01702 820468 directly for urgent access requirements.",
    ),
    (
        "cisrs",
        "Are you CISRS certified scaffolders?",
        "Yes. Axis Scaffolding Ltd is a fully qualified, CISRS-certified scaffolding company. CISRS (Construction Industry Scaffolders Record Scheme) is the industry standard qualification for scaffolders in the UK, demonstrating that our operatives are trained and assessed to national standards.",
    ),
    (
        "licence",
        "Do you need a licence to erect scaffolding on a pavement or road?",
        "Yes. Scaffolding that overhangs or occupies a public highway — including pavements — requires a licence under Section 169 of the Highways Act 1980. Axis Scaffolding can advise on the licence process and coordinate with the local authority on your behalf. Licence fees and timescales vary by area.",
    ),
    (
        "coverage",
        "Do you cover residential and commercial scaffolding in Essex?",
        "Yes. We provide domestic and residential scaffolding for homeowners, roof scaffolding for roofers and contractors, and commercial scaffolding for builders, developers and property managers. We also provide temporary roofing and emergency access across South Essex.",
    ),
    (
        "difference-residential-domestic",
        "What is the difference between residential and domestic scaffolding?",
        "There is no difference in the service: both mean scaffolding for homes, and they share one page and one team. We use \"residential\" for larger projects such as extensions and full re-roofs, and \"domestic\" for shorter-term access for repairs, painting, guttering or chimney work. Describe your job and we will tell you what it needs.",
    ),
    (
        "driveway",
        "Will scaffolding damage my driveway or garden?",
        "We take care to protect driveways, gardens and render when erecting scaffold. Base plates and boards are used to spread load and minimise ground contact. If you have a particular concern about your driveway surface or a specific access constraint, mention it when you request your quote so we can plan accordingly.",
    ),
    (
        "areas",
        "What areas do you cover in Essex?",
        "We are based in Rayleigh and regularly provide scaffolding in Benfleet, Canvey Island, Southend-on-Sea, Basildon, Chelmsford, Wickford, Hadleigh, Leigh-on-Sea, Thundersley, Hockley and Rochford. Contact us to confirm coverage for your specific location.",
    ),
]

FAQS_BY_SLUG = {slug: (q, a) for slug, q, a in FAQS}

SERVICES = [
    {
        "slug": "residential-scaffolding",
        "name": "Residential & Domestic Scaffolding",
        "title": "Residential & Domestic Scaffolding Essex | Axis Scaffolding",
        "desc": "Residential and domestic scaffolding in Essex: extensions, re-roofs, repairs, painting and chimney work. CISRS-qualified, Rayleigh-based. Free quotes — 01702 820468.",
        "summary": "Safe, tidy scaffold for homes across South Essex, from extensions and full re-roofs to short-term access for repairs, painting and chimney work.",
        "who_for": "Homeowners needing scaffold for extensions, roof replacements, repairs, painting, chimney work, rendering and other exterior works.",
        "audience": "Homeowners",
        "card_blurb": "Scaffold for any job on your home, big or small.",
    },
    {
        "slug": "commercial-scaffolding",
        "name": "Commercial Scaffolding",
        "title": "Commercial Scaffolding Essex | Axis Scaffolding Ltd",
        "desc": "Commercial scaffolding in Essex for builders, developers and contractors. RAMS available. CISRS-qualified team in Rayleigh. Call 01702 820468 for a fast quote.",
        "summary": "Planned scaffold packages for builders, contractors, offices, retail units, schools and commercial developments across Essex.",
        "who_for": "Builders, developers, principal contractors, property managers and commercial premises requiring planned scaffold access.",
        "audience": "Builders & Developers",
        "card_blurb": "Planned scaffold packages for sites, offices, retail and schools.",
    },
    {
        "slug": "roof-scaffolding",
        "name": "Roof Scaffolding",
        "title": "Roof Scaffolding Essex | Axis Scaffolding Ltd",
        "desc": "Roof scaffolding in Essex for roofers, chimney repairs and roofline works. CISRS-qualified. Based in Rayleigh. Free quote — call 01702 820468.",
        "summary": "Specialist roof-level scaffold systems for chimney repairs, guttering, fascias and full roof replacements across South Essex.",
        "who_for": "Homeowners and roofing contractors needing safe, compliant roof access for repairs, replacement, chimneys or guttering.",
        "audience": "Homeowners & Roofers",
        "card_blurb": "Roof-level access for replacement, repairs, chimneys and guttering.",
    },
    {
        "slug": "temporary-roofing",
        "name": "Temporary Roofing",
        "title": "Temporary Roofing Essex | Axis Scaffolding Ltd",
        "desc": "Temporary roofing in Essex to protect live projects from weather. Scaffold-supported structures for ongoing roof works. Rayleigh team — call 01702 820468.",
        "summary": "Weather-protected temporary roof structures that keep projects moving year-round, protecting exposed structures during active roof works.",
        "who_for": "Builders, roofers and homeowners needing weather protection over an exposed structure during roof replacement or significant repair work.",
        "audience": "Builders & Roofers",
        "card_blurb": "Weather protection over an exposed roof during works.",
    },
    {
        "slug": "emergency-scaffolding",
        "name": "Emergency Scaffolding",
        "title": "Emergency Scaffolding Essex | Axis Scaffolding Ltd",
        "desc": "Emergency scaffolding in Essex for storm damage, urgent access and safety works. Axis Scaffolding prioritises urgent enquiries — call 01702 820468 now.",
        "summary": "Rapid-response scaffold support for urgent structural issues, storm damage and emergency safety access across South Essex.",
        "who_for": "Anyone facing urgent structural access needs — storm-damaged roofs, emergency repairs, temporary protection after an incident.",
        "audience": "Urgent — Anyone",
        "card_blurb": "Rapid-response access for storm damage or urgent repairs.",
    },
    {
        "slug": "dismantling-scaffolding",
        "name": "Scaffold Dismantling",
        "title": "Scaffold Dismantling Essex | Axis Scaffolding Ltd",
        "desc": "Professional scaffold dismantling in Essex. Safe, efficient removal and tidy handover once your project is complete. Rayleigh team — call 01702 820468.",
        "summary": "Safe, efficient scaffold removal and tidy site handover once works are complete — completing the full scaffold lifecycle.",
        "who_for": "Anyone who needs an existing scaffold removed safely, including scaffolds erected by other companies.",
        "audience": "Anyone",
        "card_blurb": "Safe removal of any scaffold, including ones we didn't erect.",
    },
    {
        "slug": "loading-bay-scaffolding",
        "name": "Loading Bay Scaffolding",
        "title": "Loading Bay Scaffolding Essex | Axis Scaffolding Ltd",
        "desc": "Loading bay scaffolding in Essex for commercial sites and contractors. Structured material access solutions. Rayleigh team — call 01702 820468.",
        "summary": "Scaffold-integrated loading bays for safe materials delivery and handling on commercial and residential construction sites.",
        "who_for": "Builders and contractors on sites requiring safe access for materials delivery, loading and unloading at height.",
        "audience": "Builders & Contractors",
        "card_blurb": "Structured access for safe materials handling at height.",
    },
    {
        "slug": "scaffold-supply-erection",
        "name": "Scaffold Supply & Erection",
        "title": "Scaffold Supply and Erection Essex | Axis Scaffolding Ltd",
        "desc": "Scaffold supply and erection in Essex. Materials and installation from a single CISRS-qualified team in Rayleigh. Free quote — call 01702 820468.",
        "summary": "Complete scaffold supply and erection from a single contractor — materials, qualified labour and site coordination in one package.",
        "who_for": "Contractors and homeowners who need a complete, managed scaffold solution from a single point of contact.",
        "audience": "Contractors",
        "card_blurb": "Materials and erection from a single point of contact.",
    },
    {
        "slug": "roof-replacement-scaffolding",
        "name": "Roof Replacement Scaffolding",
        "title": "Roof Replacement Scaffolding Essex | Axis Scaffolding Ltd",
        "desc": "Scaffolding for roof replacement in Essex: full-perimeter access, edge protection and a safe platform for materials. Rayleigh team — call 01702 820468.",
        "summary": "Full-perimeter or single-elevation scaffold with edge protection and a safe platform for stripping, re-tiling and landing materials.",
        "who_for": "Homeowners and roofers re-roofing houses, bungalows and flats across South Essex.",
        "audience": "Homeowners & Roofers",
        "card_blurb": "Edge protection and a safe platform for a full re-roof.",
    },
    {
        "slug": "solar-panel-scaffolding",
        "name": "Solar Panel Scaffolding",
        "title": "Solar Panel Scaffolding Essex | Axis Scaffolding Ltd",
        "desc": "Solar panel scaffolding in Essex for installers and homeowners: compliant roof-edge access, timed to your install date. Rayleigh team — call 01702 820468.",
        "summary": "Compliant roof-edge access for solar panel installation, inspection and repair, timed to your installer's date.",
        "who_for": "Homeowners and solar installers who need safe roof access for panel installation or repair.",
        "audience": "Homeowners & Installers",
        "card_blurb": "Roof-edge access for solar installs, timed to your date.",
    },
    {
        "slug": "chimney-scaffolding",
        "name": "Chimney Scaffolding",
        "title": "Chimney Scaffolding Essex | Axis Scaffolding Ltd",
        "desc": "Chimney scaffolding in Essex for repointing, rebuilds and removal: a stable platform around the stack. Rayleigh team — call 01702 820468 for a quote.",
        "summary": "A stable, boarded platform around the stack for chimney repointing, flaunching, rebuilds and removal.",
        "who_for": "Homeowners, roofers and builders needing safe access to a chimney stack.",
        "audience": "Homeowners & Roofers",
        "card_blurb": "A stable platform for repointing, rebuilds and repairs.",
    },
    {
        "slug": "render-scaffolding",
        "name": "Render and Painting Scaffolding",
        "title": "Render and Painting Scaffolding Essex | Axis Scaffolding Ltd",
        "desc": "Scaffolding for rendering and exterior painting in Essex: full-width working platforms for a clean finish. Rayleigh team — call 01702 820468.",
        "summary": "Full-width working platforms so renderers and decorators can work both-handed across the whole elevation.",
        "who_for": "Homeowners, renderers and decorators working on external walls.",
        "audience": "Homeowners & Trades",
        "card_blurb": "Full-width platforms for rendering and exterior painting.",
    },
    {
        "slug": "extension-loft-scaffolding",
        "name": "Extension and Loft Scaffolding",
        "title": "Extension and Loft Scaffolding Essex | Axis Scaffolding Ltd",
        "desc": "Scaffolding for house extensions and loft conversions in Essex: edge protection and loading platforms for the whole build. Call 01702 820468.",
        "summary": "Scaffold for the full build of an extension or loft conversion, with edge protection and a loading platform.",
        "who_for": "Homeowners and builders running extension and loft conversion projects.",
        "audience": "Homeowners & Builders",
        "card_blurb": "Scaffold for the whole build, from walls to roof.",
    },
    {
        "slug": "industrial-scaffolding",
        "name": "Industrial Scaffolding",
        "title": "Industrial Scaffolding Essex | Axis Scaffolding",
        "desc": "Industrial scaffolding in Essex for units, warehouses and workshops: survey, RAMS, inspections and loading bays from CISRS-qualified scaffolders. Call 01702 820468.",
        "summary": "Planned scaffold access for industrial buildings: survey, RAMS, inspections, loading bays and programme-led erection and strike.",
        "who_for": "Builders, contractors, property managers and business owners needing scaffold on industrial units, warehouses and workshops.",
        "audience": "Industrial & Trade",
        "card_blurb": "Planned access for industrial units, warehouses and workshops.",
    },
    {
        "slug": "access-specialist-scaffolding",
        "name": "Access and Specialist Scaffolding",
        "title": "Access and Specialist Scaffolding Essex | Axis Scaffolding",
        "desc": "Access and specialist scaffolding in Essex for awkward, one-off and specialised jobs, with bespoke design where needed. CISRS-qualified. Call 01702 820468.",
        "summary": "Scaffold access for awkward, restricted and one-off jobs, with a bespoke design where a standard scaffold will not do.",
        "who_for": "Homeowners, trades and businesses whose job has restricted access, a shopfront or pavement, a specialist structure or an unusual brief.",
        "audience": "Specialist Jobs",
        "card_blurb": "Awkward, restricted or one-off access, designed to fit.",
    },
]

# Phase 6 — customer-facing service groups. This is a navigation/UX
# layer only: it does not rename services, change URLs, or alter
# SERVICES/SERVICE_DETAIL. It groups the same 9 pages so a visitor can
# recognise which third is theirs before reading a single card.
#
# Tested against the actual data above, not assumed:
# - Residential, Domestic and Roof are all who_for'd primarily at
#   homeowners (Roof also serves roofing contractors, but its who_for
#   leads with "Homeowners and roofing contractors" — homeowner-first).
# - Commercial and Loading Bay are who_for'd at builders/contractors/
#   developers outright. Scaffold Supply & Erection's who_for spans
#   "Contractors and homeowners" — genuinely mixed — but its own
#   description ("complete, managed scaffold solution from a single
#   point of contact") is a trade/programme concern more than a
#   typical single-homeowner ask, so it sits in Commercial & Trade;
#   flagged here rather than silently forced.
# - Temporary Roofing, Emergency and Dismantling are each services used
#   *alongside* another scaffold job (weather protection during a roof
#   job, urgent access, end-of-job removal) rather than a standalone
#   primary search — Specialist groups them as "the add-on/urgent
#   layer", not a dumping ground for what's left over.
SERVICE_GROUPS = [
    {
        "key": "home-property",
        "name": "Home & Property",
        "intro": "Scaffolding for your home — from larger improvement projects to shorter repair work.",
        "slugs": ["residential-scaffolding", "roof-scaffolding"],
    },
    {
        "key": "jobs",
        "name": "Jobs We Scaffold",
        "intro": "Scaffolding for the specific job you are planning — what it needs, how long it takes and what it costs.",
        "slugs": ["roof-replacement-scaffolding", "solar-panel-scaffolding", "chimney-scaffolding", "render-scaffolding", "extension-loft-scaffolding"],
    },
    {
        "key": "commercial-trade",
        "name": "Commercial & Trade",
        "intro": "Scaffolding for builders, roofers and commercial projects.",
        "slugs": ["commercial-scaffolding", "industrial-scaffolding", "loading-bay-scaffolding", "scaffold-supply-erection"],
    },
    {
        "key": "specialist",
        "name": "Specialist",
        "intro": "For temporary protection, urgent access and scaffold removal.",
        "slugs": ["access-specialist-scaffolding", "temporary-roofing", "emergency-scaffolding", "dismantling-scaffolding"],
    },
]

# The three genuine, differentiated guide pages — a real pre-purchase
# customer journey (need? -> cost? -> licence?), not an arbitrary set.
# Drives the /guides hub and each guide's "Related Guides" cross-links;
# each guide's own write() call still owns its full body content.
GUIDES = [
    {
        "slug": "do-i-need-scaffolding",
        "title": "Do I Need Scaffolding for My Project?",
        "summary": "Practical guidance on when scaffold access is required and when a ladder may be sufficient.",
    },
    {
        "slug": "scaffolding-cost-essex",
        "title": "How Much Does Scaffolding Cost in Essex?",
        "summary": "Typical price ranges for domestic, roof, chimney and extension scaffolding across Essex, and what affects the price.",
    },
    {
        "slug": "highway-licence-scaffolding",
        "title": "Does Scaffolding on a Pavement Need a Licence?",
        "summary": "A plain-English guide to Section 169 highway licences — when required, how to apply, typical costs.",
    },
    {
        "slug": "scaffold-inspection-requirements",
        "title": "Scaffold Inspections: What the Law Requires",
        "summary": "When a scaffold must be inspected, who does it, what the report is for, and what to ask your scaffolder for.",
    },
    {
        "slug": "scaffolding-for-roof-and-solar-work",
        "title": "Scaffolding for Roof and Solar Panel Work",
        "summary": "What HSE guidance says about edge protection, fragile roofs and ladders, and what that means for a re-roof or solar install.",
    },
    {
        "slug": "scaffolding-hire-essex",
        "title": "Scaffolding Hire in Essex: How It Works",
        "summary": "What a scaffold hire includes, how long a hire period lasts, extra-week costs and why scaffold is erected for you.",
    },
    {
        "slug": "choose-a-scaffolding-company",
        "title": "How to Choose a Scaffolding Company: 8 Questions to Ask",
        "summary": "Qualifications, insurance, inspections, licences, quotes and reviews: what to ask before you book.",
    },
    {
        "slug": "how-long-does-scaffolding-stay-up",
        "title": "How Long Does Scaffolding Stay Up?",
        "summary": "Typical erection and hire times for a re-roof, solar install, chimney, render and extension.",
    },
    {
        "slug": "commercial-industrial-scaffolding-essex",
        "title": "Commercial and Industrial Scaffolding in Essex",
        "summary": "Surveys, RAMS, inspections, loading bays and programme planning for builders, developers and property managers.",
    },
    {
        "slug": "emergency-scaffolding-storm-damage",
        "title": "Storm Damage and Emergency Scaffolding: What to Do",
        "summary": "What to do first when a roof or building needs urgent access, and what to tell a scaffolder.",
    },
    {
        "slug": "types-of-scaffolding",
        "title": "Types of Scaffolding: Which One Does Your Job Need?",
        "summary": "Independent, chimney, loading bay, birdcage, tower and temporary roof scaffolds explained, with what each is used for.",
    },
    {
        "slug": "safe-scaffold-homeowner-checklist",
        "title": "What a Safe Scaffold Looks Like: A Homeowner's Checklist",
        "summary": "The basics you can check yourself, what the law says about inspection, and what to do if something looks wrong.",
    },
]

# Curated, per-service selection from the general FAQs (see FAQS below)
# — a service page should answer questions relevant to that service,
# not the entire FAQ database. Every question referenced here already
# exists verbatim in FAQS; nothing new is written for this.
SERVICE_GENERAL_FAQ_SLUGS = {
    "residential-scaffolding": ["difference-residential-domestic", "cost", "licence"],
    "roof-scaffolding": ["cost", "speed"],
    "commercial-scaffolding": ["cisrs", "coverage"],
    "temporary-roofing": ["speed"],
    "emergency-scaffolding": ["speed"],
    "dismantling-scaffolding": ["coverage"],
    "loading-bay-scaffolding": ["cisrs"],
    "scaffold-supply-erection": ["cisrs"],
    "roof-replacement-scaffolding": ["cost", "speed"],
    "solar-panel-scaffolding": ["speed"],
    "chimney-scaffolding": ["cost"],
    "render-scaffolding": ["cost"],
    "extension-loft-scaffolding": ["cost", "speed"],
    "industrial-scaffolding": ["cisrs", "coverage"],
    "access-specialist-scaffolding": ["cisrs", "speed"],
}


def _build_service_guide_map() -> dict[str, str]:
    """Phase H PR H2 — deterministic one-guide-per-service-page mapping.
    No invented relationships: built entirely from data that already
    exists. Precedence: a service already tagged with the "licence"
    general FAQ (its own content already raises the highway-licence
    question) points to that guide; everything else falls back to its
    SERVICE_GROUPS category. Services in neither bucket (the Specialist
    group — temporary roofing, emergency, dismantling) get no guide
    link, because no real content relationship was found for them."""
    group_guide = {"home-property": "scaffolding-cost-essex", "jobs": "scaffolding-cost-essex", "commercial-trade": "do-i-need-scaffolding"}
    mapping = {
        slug: group_guide[group["key"]]
        for group in SERVICE_GROUPS if group["key"] in group_guide
        for slug in group["slugs"]
    }
    for slug, faq_slugs in SERVICE_GENERAL_FAQ_SLUGS.items():
        if "licence" in faq_slugs:
            mapping[slug] = "highway-licence-scaffolding"
    for slug in ("roof-replacement-scaffolding", "solar-panel-scaffolding", "chimney-scaffolding"):
        mapping[slug] = "scaffolding-for-roof-and-solar-work"
    mapping["industrial-scaffolding"] = "commercial-industrial-scaffolding-essex"
    mapping["access-specialist-scaffolding"] = "types-of-scaffolding"
    return mapping


SERVICE_GROUPS_BY_KEY = {g["key"]: g for g in SERVICE_GROUPS}
SERVICE_TO_GUIDE_SLUG: dict[str, str] = _build_service_guide_map()
GUIDES_BY_SLUG = {g["slug"]: g for g in GUIDES}

AREAS = [
    "Benfleet",
    "Canvey Island",
    "Rayleigh",
    "Southend-on-Sea",
    "Basildon",
    "Chelmsford",
    "Wickford",
    "Hadleigh",
    "Leigh-on-Sea",
    "Thundersley",
    "Hockley",
    "Rochford",
]


def ensure_dirs() -> None:
    for rel in [
        "assets/css",
        "assets/js",
        "images",
        "public",
        "services",
        "gallery",
        "about",
        "contact",
        "quote",
        "privacy-policy",
        "terms-and-conditions",
        "cookie-policy",
        "guides",
        "contractors",
    ]:
        (ROOT / rel).mkdir(parents=True, exist_ok=True)


def write(path: str, content: str) -> None:
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content.strip() + "\n", encoding="utf-8")


def local_business_schema() -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "@id": f"{SITE}/#business",
        "name": "Axis Scaffolding Ltd",
        "legalName": "AXIS SCAFFOLDING LTD",
        "url": SITE,
        "telephone": NAP["phone"],
        "email": NAP["email"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Arterial Road",
            "addressLocality": "Rayleigh",
            "addressRegion": "Essex",
            "postalCode": "SS6 7XT",
            "addressCountry": "GB",
        },
        "geo": {"@type": "GeoCoordinates", "latitude": 51.5868, "longitude": 0.6044},
        "areaServed": _area_served(),
        "priceRange": "££",
        "openingHoursSpecification": [
            {
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": HOURS["days"],
                "opens": HOURS["opens"],
                "closes": HOURS["closes"],
            }
        ],
        "sameAs": [
            "https://www.facebook.com/Axisscaffoldingltd/",
            "https://www.instagram.com/axis_scaffoldingessex/",
            GOOGLE_BUSINESS_URL,
        ],
        "description": (
            "Founder-led, CISRS-qualified, fully insured scaffolding company based in Rayleigh, Essex, "
            "providing domestic, residential, roof, commercial and emergency scaffolding across South Essex."
        ),
        "logo": f"{SITE}/images/logo.webp",
        "image": OG_IMAGE_URL,
        "identifier": {
            "@type": "PropertyValue",
            "propertyID": "Companies House company number",
            "value": NAP["company_no"],
        },
        "knowsAbout": [
            "Scaffolding", "Domestic scaffolding", "Residential scaffolding", "Roof scaffolding",
            "Commercial scaffolding", "Temporary roofing", "Emergency scaffolding",
            "Scaffold dismantling", "Highway licences for scaffolding", "CISRS scaffolding qualifications",
        ],
        "contactPoint": [
            {"@type": "ContactPoint", "telephone": f"+{NAP['phone_e164'].lstrip('+')}", "contactType": "customer service",
             "areaServed": "GB", "availableLanguage": "en-GB"},
            {"@type": "ContactPoint", "telephone": f"+{WHATSAPP_E164}", "contactType": "customer service",
             "areaServed": "GB", "availableLanguage": "en-GB"},
        ],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Scaffolding services",
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": svc["name"], "url": f"{SITE}/services/{svc['slug']}"}}
                for svc in SERVICES
            ],
        },
    }


def _area_served() -> list[dict]:
    places = [{"@type": "City", "name": name} for name in AREA_DATA]
    places += [{"@type": "City", "name": n} for n in ("Brentwood", "Loughton", *MORE_ESSEX_TOWNS)]
    places += [
        {"@type": "AdministrativeArea", "name": "London"},
        {"@type": "AdministrativeArea", "name": "Essex"},
    ]
    return places


def website_schema() -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": f"{SITE}/#website",
        "url": SITE,
        "name": "Axis Scaffolding Ltd",
        "inLanguage": "en-GB",
        "publisher": {"@id": f"{SITE}/#business"},
    }


_PAGE_TYPES = {"/about": "AboutPage", "/contact": "ContactPage", "/quote": "ContactPage", "/gallery": "CollectionPage"}


def webpage_schema(title: str, desc: str, path: str) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": _PAGE_TYPES.get(path, "WebPage"),
        "@id": f"{SITE}{path}#webpage",
        "url": f"{SITE}{path}",
        "name": title,
        "description": desc,
        "inLanguage": "en-GB",
        "isPartOf": {"@id": f"{SITE}/#website"},
        "about": {"@id": f"{SITE}/#business"},
    }


def breadcrumb_schema(items: Iterable[tuple[str, str]]) -> dict:
    # An empty path (no real hub page for this crumb level yet) omits
    # "item" entirely rather than pointing the schema at the wrong URL —
    # matches breadcrumb_nav()'s plain-text rendering for the same case.
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, **({"item": SITE + path} if path else {})}
            for i, (name, path) in enumerate(items)
        ],
    }


def faq_schema() -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for _slug, q, a in FAQS
        ],
    }


def service_faqs(slug: str) -> list[tuple[str, str]]:
    """The (question, answer) pairs shown on a service page — also the source
    of its FAQPage markup, so markup always matches what is visible."""
    detail = SERVICE_DETAIL.get(slug, {})
    return list(detail.get("faqs", [])) + [FAQS_BY_SLUG[x] for x in SERVICE_GENERAL_FAQ_SLUGS.get(slug, [])]


def _area_licence_answer(area_name: str) -> str:
    authority = AREA_AUTHORITY.get(area_name, "essex")
    if authority == "southend":
        who = "Southend-on-Sea City Council, which asks for at least 28 days' notice"
    elif authority == "thurrock":
        who = "Thurrock Council, which is the highway authority there rather than Essex County Council"
    else:
        who = "Essex Highways (Essex County Council), which states 15 working days to process an application"
    return (f"Yes, if any scaffold stands on or projects over a public pavement or road. In {area_name} the licence comes from {who}. "
            "It is applied for by the scaffolding contractor, and Axis Scaffolding will tell you at quotation stage whether your job needs one.")


def area_faqs(area_name: str) -> list[tuple[str, str]]:
    """Four local questions per core area page. Every answer reuses wording the
    site already publishes sitewide (cost / speed / licence), localised only in
    the question — no new claims."""
    return [
        (
            f"Do you provide scaffolding in {area_name}?",
            f"Yes. Axis Scaffolding Ltd is based in Rayleigh, Essex, and provides domestic, residential, roof and commercial "
            f"scaffolding in {area_name} and across Essex. Call {NAP['phone']} or request a quote online to confirm your exact location.",
        ),
        (f"How much does scaffolding cost in {area_name}?", FAQS_BY_SLUG["cost"][1]),
        (f"How quickly can scaffolding be erected in {area_name}?", FAQS_BY_SLUG["speed"][1]),
        (f"Do I need a licence for scaffolding on the pavement in {area_name}?", _area_licence_answer(area_name)),
    ]


def faq_page_schema(entries: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in entries
        ],
    }


def _auto_page_schemas(title: str, desc: str, path: str) -> list[dict]:
    """Page-type schema derived from the URL, so every page of a kind gets it
    automatically and the markup can never drift from the visible content."""
    out: list[dict] = []
    parts = [p for p in path.strip("/").split("/") if p]
    if len(parts) == 2 and parts[0] == "services" and parts[1] in SERVICES_BY_SLUG:
        svc = SERVICES_BY_SLUG[parts[1]]
        out.append({
            "@context": "https://schema.org", "@type": "Service", "@id": f"{SITE}{path}#service",
            "name": svc["name"], "serviceType": svc["name"], "url": f"{SITE}{path}",
            "description": svc.get("summary") or desc,
            "provider": {"@id": f"{SITE}/#business"}, "areaServed": _area_served(),
        })
        faqs = service_faqs(parts[1])
        if faqs:
            out.append(faq_page_schema(faqs))
    elif len(parts) == 2 and parts[0] == "areas":
        name = next((n for n, d in {**AREA_DATA, **MORE_ESSEX_TOWNS}.items() if d["slug"] == parts[1]), None)
        if name:
            out.append(faq_page_schema(area_faqs(name)))
    elif len(parts) == 2 and parts[0] == "guides":
        out.append({
            "@context": "https://schema.org", "@type": "Article", "@id": f"{SITE}{path}#article",
            "headline": title.split(" | ")[0], "description": desc, "inLanguage": "en-GB",
            "mainEntityOfPage": {"@id": f"{SITE}{path}#webpage"}, "image": OG_IMAGE_URL,
            "author": {"@id": f"{SITE}/#business"}, "publisher": {"@id": f"{SITE}/#business"},
        })
        if GUIDE_FAQS.get(parts[1]):
            out.append(faq_page_schema(GUIDE_FAQS[parts[1]]))
    return out


def head_tags(
    *,
    title: str,
    desc: str,
    path: str,
    breadcrumb_items: list[tuple[str, str]] | None = None,
    include_faq_schema: bool = False,
    preload_hero: bool = False,
    extra_schemas: list[dict] | None = None,
    robots: str = "index, follow",
) -> str:
    canonical = SITE + path
    schemas = [local_business_schema(), website_schema(), webpage_schema(title, desc, path)]
    schemas.extend(_auto_page_schemas(title, desc, path))
    if breadcrumb_items:
        schemas.append(breadcrumb_schema(breadcrumb_items))
    if include_faq_schema:
        schemas.append(faq_schema())
    if extra_schemas:
        schemas.extend(extra_schemas)
    schema_tags = "\n".join(
        f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>'
        for s in schemas
    )
    # Mirror the hero <img>'s srcset/sizes exactly: a bare href preload makes every
    # device (phones included) fetch the full 1920px file on top of the right-sized one.
    preload = (
        '<link rel="preload" as="image" href="/images/hero-bg-1024w.webp" fetchpriority="high" '
        'imagesrcset="/images/hero-bg-480w.webp 480w, /images/hero-bg-768w.webp 768w, '
        '/images/hero-bg-1024w.webp 1024w, /images/hero-bg-1440w.webp 1440w, /images/hero-bg.webp 1920w" '
        'imagesizes="100vw">'
    ) if preload_hero else ""
    return f"""
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="author" content="Axis Scaffolding Ltd">
  <meta name="robots" content="{robots}, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en-gb" href="{canonical}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{OG_IMAGE_URL}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:type" content="website">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{OG_IMAGE_URL}">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@500;600;700;800&display=swap" onload="this.onload=null;this.rel='stylesheet'">
  <noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@500;600;700;800&display=swap"></noscript>
  {preload}
  <link rel="stylesheet" href="/assets/css/style.css">
  {schema_tags}
</head>
"""


def breadcrumb_nav(items: list[tuple[str, str]]) -> str:
    parts = []
    for idx, (name, path) in enumerate(items):
        # An empty path means there's no real hub page for this crumb level
        # yet (e.g. no standalone /guides index) — render as plain text
        # rather than link to a URL that doesn't exist.
        if idx < len(items) - 1 and path:
            parts.append(f'<a href="{path}">{name}</a>')
        else:
            parts.append(f"<span>{name}</span>")
    return '<nav class="breadcrumbs" aria-label="Breadcrumb">' + ' <span aria-hidden="true">&gt;</span> '.join(parts) + "</nav>"


_CHEVRON = (
    '<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true" focusable="false">'
    '<path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" '
    'stroke-linecap="round" stroke-linejoin="round"/></svg>'
)


def _nav_dropdown(key: str, label: str, href: str, panel_class: str, panel_html: str) -> str:
    """One top-level menu entry: the label stays a real link to its hub page (so it
    works with no JavaScript and is crawlable); the chevron button opens the panel."""
    return f"""
      <div class="nav-item has-sub" data-nav="{key}">
        <a class="nav-parent" href="{href}">{label}</a>
        <button type="button" class="nav-sub-toggle" aria-expanded="false" aria-controls="sub-{key}" aria-label="Show {label.lower()} menu">{_CHEVRON}</button>
        <div class="nav-sub {panel_class}" id="sub-{key}">{panel_html}</div>
      </div>"""


def nav() -> str:
    services_panel = "".join(
        f"""
          <div class="nav-sub-group">
            <p class="nav-sub-heading"><button type="button" class="nav-group-toggle" aria-controls="grp-{group['key']}">{group['name']}{_CHEVRON}</button></p>
            <ul id="grp-{group['key']}">{"".join(f'<li><a href="/services/{slug}">{SERVICES_BY_SLUG[slug]["name"]}</a></li>' for slug in group['slugs'])}</ul>
          </div>"""
        for group in SERVICE_GROUPS
    ) + """
          <div class="nav-sub-foot">
            <a href="/services">All services</a>
          </div>"""
    area_links = "".join(f'<li><a href="/areas/{d["slug"]}">{name}</a></li>' for name, d in AREA_DATA.items())
    area_links += f'<li><a href="/areas/{EXPANSION_AREA_DATA["London"]["slug"]}">London</a></li>'
    areas_panel = f"""
          <ul class="nav-sub-cols">{area_links}</ul>
          <div class="nav-sub-foot"><a href="/areas">All areas we cover</a></div>"""
    about_panel = """
          <ul>
            <li><a href="/about">About Axis Scaffolding</a></li>
            <li><a href="/gallery">Our projects</a></li>
            <li><a href="/guides">Scaffolding guides</a></li>
            <li><a href="/contractors">For builders &amp; contractors</a></li>
          </ul>"""
    return f"""
<header class="site-header" id="site-header">
  <div class="container nav-wrap">
    <a class="logo-wrap" href="/" aria-label="Axis Scaffolding Ltd homepage">
      <span class="logo-circle logo-circle-nav">
        <img src="/images/logo-160w.webp" alt="Axis Scaffolding Ltd logo" width="64" height="64" loading="lazy" decoding="async">
      </span>
    </a>
    <a class="nav-phone-mobile" href="tel:{NAP['phone_e164']}" aria-label="Call Axis Scaffolding">{NAP['phone']}</a>
    <button class="menu-toggle" id="menu-toggle" aria-label="Toggle mobile menu" aria-controls="site-menu" aria-expanded="false">
      <span></span><span></span><span></span>
    </button>
    <nav class="site-nav" id="site-menu" aria-label="Primary navigation">
      <a class="nav-home-mobile" href="/">Home</a>{_nav_dropdown("services", "Services", "/services", "nav-sub-services", services_panel)}{_nav_dropdown("areas", "Areas", "/areas", "nav-sub-areas", areas_panel)}{_nav_dropdown("about", "About", "/about", "nav-sub-about", about_panel)}
      <a href="/contact">Contact</a>
      <a class="cta-pill" href="/quote">Get a Free Quote</a>
    </nav>
  </div>
</header>
"""


def footer() -> str:
    svc = "".join(f'<li><a href="/services/{s["slug"]}">{s["name"]}</a></li>' for s in SERVICES)
    # Real links to every area page, not a truncated, unlinked name list —
    # the footer appears on every page, so this was previously providing
    # zero navigational value to any of the 12 real area pages.
    area = "".join(f'<li><a href="/areas/{slug}">{name}</a></li>' for name, slug in all_area_entries())
    # Phase H PR H1: London gets the same sitewide structural link the core
    # 12 towns get here (previously reachable from one place only, the
    # /areas hub) — structural discoverability parity, not a copy of the
    # core-town page architecture. Brentwood/Loughton are deliberately not
    # added: their individual paid performance is still unconfirmed, unlike
    # London's (top-spending location, 12 conversions, PR#43 §A.8/§G).
    return f"""
<footer class="site-footer">
  <div class="container footer-grid">
    <section>
      <p class="footer-heading">Brand</p>
      <span class="logo-circle logo-circle-footer">
        <img src="/images/logo-160w.webp" alt="Axis Scaffolding Ltd logo" width="80" height="80" loading="lazy" decoding="async">
      </span>
      <p>Reliable scaffolding across Essex.</p>
      <div class="footer-social-links">
        <a href="https://www.facebook.com/Axisscaffoldingltd/" target="_blank" rel="noopener noreferrer" class="footer-social-link" aria-label="Follow Axis Scaffolding on Facebook">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22 12.06C22 6.5 17.52 2 12 2S2 6.5 2 12.06c0 5.02 3.66 9.18 8.44 9.94v-7.03H7.9v-2.9h2.54V9.84c0-2.52 1.49-3.92 3.77-3.92 1.09 0 2.23.2 2.23.2v2.47h-1.25c-1.24 0-1.62.77-1.62 1.56v1.87h2.75l-.44 2.9h-2.31V22c4.78-.76 8.44-4.92 8.44-9.94Z"/></svg>
        </a>
        <a href="https://www.instagram.com/axis_scaffoldingessex/" target="_blank" rel="noopener noreferrer" class="footer-social-link" aria-label="Follow Axis Scaffolding on Instagram">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.75 2h8.5A5.76 5.76 0 0 1 22 7.75v8.5A5.76 5.76 0 0 1 16.25 22h-8.5A5.76 5.76 0 0 1 2 16.25v-8.5A5.76 5.76 0 0 1 7.75 2Zm0 1.8A3.95 3.95 0 0 0 3.8 7.75v8.5a3.95 3.95 0 0 0 3.95 3.95h8.5a3.95 3.95 0 0 0 3.95-3.95v-8.5a3.95 3.95 0 0 0-3.95-3.95h-8.5Zm8.9 1.35a1.2 1.2 0 1 1 0 2.4 1.2 1.2 0 0 1 0-2.4ZM12 7a5 5 0 1 1 0 10 5 5 0 0 1 0-10Zm0 1.8A3.2 3.2 0 1 0 12 15.2 3.2 3.2 0 0 0 12 8.8Z"/></svg>
        </a>
        <a href="https://share.google/F46FyrQwCSKgjuaC5" target="_blank" rel="noopener noreferrer" class="footer-social-link" aria-label="Find Axis Scaffolding on Google">
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 1 7 7c0 5.03-7 13-7 13S5 14.03 5 9a7 7 0 0 1 7-7Zm0 3.1A3.9 3.9 0 1 0 12 12.9 3.9 3.9 0 0 0 12 5.1Z"/></svg>
        </a>
      </div>
    </section>
    <section><p class="footer-heading">Our Services</p><nav aria-label="Our services"><ul>{svc}</ul></nav><p><a href="/guides">Scaffolding guides</a></p></section>
    <section><p class="footer-heading">Areas We Cover</p><nav aria-label="Areas we cover"><ul>{area}</ul></nav></section>
    <section>
      <p class="footer-heading">Contact Us</p>
      <p>{NAP["name"]}</p>
      <p><a href="tel:{NAP["phone_e164"]}">{NAP["phone"]}</a></p>
      <p><a href="mailto:{NAP["email"]}">{NAP["email"]}</a></p>
      <p>{NAP["address"]}</p>
      <p>Company No: {NAP["company_no"]}</p>
      <p style="margin-top:0.5rem; font-size:0.85rem;">{HOURS["label"]}</p>
    </section>
  </div>
  <div class="container footer-bottom">
    <hr>
    <p>AXIS SCAFFOLDING LTD is registered as a limited company in England and Wales under Company Number: 15050136.</p>
    <p>Registered Company Address: Arterial Road, Rayleigh, England, SS6 7XT</p>
    <p>© 2026. The content on this website is owned by us and our licensors. Do not copy any content (including images) without our consent.</p>
    <div class="footer-legal-links">
      <button id="axis-footer-cookie-btn" style="background:none; border:none; color:#9ca3af; font-size:0.8rem; cursor:pointer; text-decoration:underline; padding:0;">Cookie Settings</button>
      <a href="/cookie-policy">Cookie Policy</a>
      <a href="/privacy-policy">Privacy Policy</a>
      <a href="/terms-and-conditions">Terms &amp; Conditions</a>
    </div>
    <div class="agency-credit">
      <a href="https://mjadsystems.com" target="_blank" rel="noopener noreferrer" class="agency-credit-link" aria-label="Website by MJ AdSystems Ltd">
        <span class="agency-logo-box">
          <img src="https://mjadsystems.com/mj-adsystems-logo.jpg" alt="MJ AdSystems logo" width="20" height="20" loading="lazy" decoding="async" style="border-radius:3px; object-fit:contain;" onerror="this.src='https://mjadsystems.com/logo.jpg'; this.onerror=function(){{this.style.display='none'}};">
        </span>
        Website by MJ AdSystems Ltd
      </a>
    </div>
  </div>
</footer>
"""


def cookie_ui() -> str:
    return """
<div id="axis-cookie-bar" class="cookie-bar">
  <p>
    We use cookies to improve your experience and analyse site traffic.
    By clicking <strong>Accept All</strong> you consent
    to our use of cookies.
    <a href="/privacy-policy">Read our Privacy Policy</a>
  </p>
  <div class="cookie-bar-actions">
    <button id="axis-cookie-accept" class="btn btn-primary">Accept All</button>
    <button id="axis-cookie-reject" class="btn btn-outline">Reject Non-Essential</button>
    <button id="axis-cookie-manage" class="btn-manage">Manage Preferences</button>
  </div>
</div>
"""


def project_lightbox() -> str:
    # Populated entirely by JS from the clicked .project-item's data-*
    # attributes — see generate_js(). One instance per page, hidden by
    # default, works for any project grid (gallery, homepage, related
    # projects on a service page) without page-specific wiring.
    return """
<div id="project-lightbox" class="project-lightbox" hidden role="dialog" aria-modal="true" aria-label="Project photo viewer">
  <button type="button" class="project-lightbox-prev" aria-label="Previous project">&larr;</button>
  <button type="button" class="project-lightbox-next" aria-label="Next project">&rarr;</button>
  <button type="button" class="project-lightbox-close" aria-label="Close">&times;</button>
  <figure class="project-lightbox-figure">
    <img class="project-lightbox-img" alt="">
    <figcaption>
      <span class="project-lightbox-label"></span>
      <span class="project-lightbox-meta"></span>
      <p class="project-lightbox-desc"></p>
    </figcaption>
  </figure>
</div>
"""


def moved_site_banner() -> str:
    return """
<div id="domain-move-banner" class="domain-move-banner" hidden>
  We've moved! Visit us at
  <a href="https://www.axisscaffoldingessex.co.uk/">www.axisscaffoldingessex.co.uk</a>
</div>
"""


def faq_accordion(entries: list[tuple[str, str]] | None = None, id_prefix: str = "faq") -> str:
    """Renders an accordion for the given (question, answer) pairs.
    Defaults to the full sitewide FAQS list; pass a curated subset
    (e.g. via FAQS_BY_SLUG) for a page that should only answer the
    questions relevant to it, not the entire FAQ database."""
    if entries is None:
        entries = [(q, a) for _slug, q, a in FAQS]
    parts = []
    for idx, (q, a) in enumerate(entries):
        parts.append(
            f"""
<div class="faq-item">
  <button class="faq-question" id="{id_prefix}-button-{idx}" aria-expanded="{'true' if idx == 0 else 'false'}" aria-controls="{id_prefix}-panel-{idx}">{q}</button>
  <div class="faq-answer" id="{id_prefix}-panel-{idx}" role="region" aria-labelledby="{id_prefix}-button-{idx}" {'style="display:block;"' if idx == 0 else ''}>
    <p>{a}</p>
  </div>
</div>
"""
        )
    return "".join(parts)


def quote_form(prefix: str, title: str) -> str:
    return f"""
<section class="quote-form-card">
  <h3>{title}</h3>
  <form class="axis-quote-form" data-form-name="{prefix}" action="{FORM_ACTION}" method="POST">
    <input type="hidden" name="_subject" value="New Scaffolding Quote Request — Axis Scaffolding Ltd">
    <input type="hidden" name="_next" value="{FORM_NEXT}">
    <input type="hidden" name="_captcha" value="false">
    <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">
    <p><label for="{prefix}-name">Full Name *</label><input id="{prefix}-name" name="fullName" autocomplete="name" required></p>
    <p><label for="{prefix}-phone">Phone Number *</label><input id="{prefix}-phone" name="phone" type="tel" autocomplete="tel" required></p>
    <p><label for="{prefix}-email">Email Address *</label><input id="{prefix}-email" name="email" type="email" autocomplete="email" required></p>
    <p><label for="{prefix}-postcode">Postcode *</label><input id="{prefix}-postcode" name="postcode" autocomplete="postal-code" required></p>
    <p><label for="{prefix}-type">Type of Scaffolding *</label>
      <select id="{prefix}-type" name="scaffoldingType" required>
        <option value="">Please select</option>
        <option>Residential — home extension, roof, rendering</option>
        <option>Commercial — site, office, retail, development</option>
        <option>Roof scaffolding — roofer access</option>
        <option>Temporary roofing</option>
        <option>Emergency</option>
        <option>Not sure — describe below</option>
      </select>
    </p>
    <p><label for="{prefix}-brief">Brief Description of Work *</label><textarea id="{prefix}-brief" name="briefDescription" required placeholder="e.g. Full roof replacement on a 3-bed semi in Rayleigh. Need scaffold for 2 weeks."></textarea></p>
    <p><label for="{prefix}-source">How did you hear about us?</label>
      <select id="{prefix}-source" name="source">
        <option value="">Please select</option><option>Google Search</option><option>Google Maps</option><option>Facebook</option><option>Instagram</option><option>Word of Mouth</option><option>Bark.com</option><option>Other</option>
      </select>
    </p>
    <button type="submit" class="btn btn-primary btn-full">Get My Free Quote</button>
    <p class="form-note" style="font-size:0.82rem; color:#9ca3af; margin-top:0.5rem;">We aim to respond within one working day. For urgent enquiries call <a href="tel:{NAP['phone_e164']}">{NAP['phone']}</a>.</p>
    <p class="form-message" aria-live="polite"></p>
  </form>
</section>
"""


# (value, visible label, audience). audience drives which conditional fields
# show in step 4 ("Tell us about the job") and whether the emergency banner
# appears. Every option here is a genuine existing Axis service/use case —
# nothing invented.
QUOTE_PROJECT_TYPES = [
    ("roof-replacement", "Roof replacement", "homeowner"),
    ("roof-repairs", "Roof repairs", "homeowner"),
    ("chimney-work", "Chimney work", "homeowner"),
    ("extension", "Extension", "homeowner"),
    ("rendering", "Rendering / external works", "homeowner"),
    ("guttering", "Guttering / fascia / soffit", "homeowner"),
    ("commercial", "Commercial project", "commercial"),
    ("temporary-roofing", "Temporary roofing", "homeowner"),
    ("emergency", "Emergency access", "emergency"),
    ("not-sure", "Not sure", "homeowner"),
    ("other", "Other", "homeowner"),
]

QUOTE_TIMING_OPTIONS = ["ASAP", "1–2 weeks", "2–4 weeks", "Planning ahead", "Not sure"]

UTM_FIELDS = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"]


def quote_wizard() -> str:
    project_type_choices = "".join(
        f"""
        <label class="quote-choice">
          <input type="radio" name="projectType" value="{label}" data-audience="{audience}" required>
          <span>{label}</span>
        </label>"""
        for _key, label, audience in QUOTE_PROJECT_TYPES
    )
    timing_choices = "".join(
        f"""
        <label class="quote-choice">
          <input type="radio" name="timing" value="{opt}" required>
          <span>{opt}</span>
        </label>"""
        for opt in QUOTE_TIMING_OPTIONS
    )
    attribution_fields = "".join(
        f'<input type="hidden" name="{f}" class="quote-attr-field" data-attr="{f}">\n    '
        for f in UTM_FIELDS
    )
    steps = ["Project", "Location", "Timing", "Details", "Photos", "Contact"]
    progress_items = "".join(
        f"""<li class="quote-progress-step{' is-active' if i == 0 else ''}" data-step-indicator="{i + 1}">
      <span class="quote-progress-num">{i + 1}</span><span class="quote-progress-label">{label}</span>
    </li>"""
        for i, label in enumerate(steps)
    )
    return f"""
<section class="quote-wizard-card">
  <div class="quote-progress" hidden role="list" aria-label="Quote form progress">
    <ol>{progress_items}</ol>
  </div>

  <form class="axis-quote-form quote-wizard-form" data-form-name="quote-wizard"
        action="{FORM_ACTION}" method="POST" enctype="multipart/form-data" novalidate>
    <input type="hidden" name="_subject" value="New Scaffolding Quote Request — Axis Scaffolding Ltd">
    <input type="hidden" name="_next" value="{FORM_NEXT}">
    <input type="hidden" name="_captcha" value="false">
    <input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">
    {attribution_fields}
    <input type="hidden" name="referrer" class="quote-attr-field" data-attr="referrer">
    <input type="hidden" name="landingPage" class="quote-attr-field" data-attr="landingPage">

    <fieldset class="quote-step" data-step="1">
      <legend>What are you working on?</legend>
      <div class="quote-choice-grid" role="radiogroup" aria-label="Project type">{project_type_choices}
      </div>
      <p class="quote-emergency-banner" data-emergency-banner hidden>
        For urgent access issues, calling is fastest.
        <a class="btn btn-primary" href="tel:{NAP['phone_e164']}">Call {NAP['phone']}</a>
      </p>
    </fieldset>

    <fieldset class="quote-step" data-step="2">
      <legend>Where is the project?</legend>
      <p><label for="qw-postcode">Postcode *</label><input id="qw-postcode" name="postcode" autocomplete="postal-code" required></p>
      <p><label for="qw-address">Town / address <span class="quote-optional">(optional)</span></label><input id="qw-address" name="addressLine" autocomplete="address-line1"></p>
    </fieldset>

    <fieldset class="quote-step" data-step="3">
      <legend>When do you need access?</legend>
      <div class="quote-choice-grid" role="radiogroup" aria-label="Timing">{timing_choices}
      </div>
    </fieldset>

    <fieldset class="quote-step" data-step="4">
      <legend>Tell us about the job</legend>
      <div data-audience-fields="homeowner">
        <p><label for="qw-property-type">Property type</label>
          <select id="qw-property-type" name="propertyType">
            <option value="">Please select</option>
            <option>Detached</option><option>Semi-detached</option><option>Terraced</option>
            <option>Bungalow</option><option>Flat</option><option>Other</option>
          </select>
        </p>
        <p><label for="qw-storeys">Approximate storeys</label>
          <select id="qw-storeys" name="storeys">
            <option value="">Please select</option><option>1</option><option>2</option><option>3+</option>
          </select>
        </p>
      </div>
      <div data-audience-fields="commercial" hidden>
        <p><label for="qw-site-type">Site / project type</label><input id="qw-site-type" name="siteType" placeholder="e.g. retail unit, office refurbishment, new build"></p>
        <p><label for="qw-duration">Expected duration</label>
          <select id="qw-duration" name="expectedDuration">
            <option value="">Please select</option>
            <option>Under 1 week</option><option>1–4 weeks</option><option>1–3 months</option><option>3+ months</option><option>Not sure</option>
          </select>
        </p>
      </div>
      <p><label for="qw-desc">Description *</label><textarea id="qw-desc" name="briefDescription" required placeholder="Tell us what work is being done and anything about access we should know."></textarea></p>
    </fieldset>

    <fieldset class="quote-step" data-step="5">
      <legend>Photos <span class="quote-optional">(optional)</span></legend>
      <p class="quote-help-text">Photos of the property, roof and access can help us understand the job before we contact you.</p>
      <label for="qw-photos">Upload photos</label>
      <input type="file" id="qw-photos" name="photos" multiple accept="image/*">
      <ul class="quote-photo-list" aria-live="polite"></ul>
      <p class="quote-photo-status" aria-live="polite"></p>
    </fieldset>

    <fieldset class="quote-step" data-step="6">
      <legend>Your details</legend>
      <p><label for="qw-name">Full Name *</label><input id="qw-name" name="fullName" autocomplete="name" required></p>
      <p><label for="qw-phone">Phone Number *</label><input id="qw-phone" name="phone" type="tel" autocomplete="tel" required></p>
      <p><label for="qw-email">Email Address *</label><input id="qw-email" name="email" type="email" autocomplete="email" required></p>
    </fieldset>

    <div class="quote-wizard-nav">
      <button type="button" class="btn btn-outline quote-back" hidden>Back</button>
      <button type="button" class="btn btn-primary quote-next" hidden>Continue</button>
      <button type="submit" class="btn btn-primary quote-submit">Get My Free Quote</button>
    </div>
    <p class="form-note">We aim to respond within one working day. For urgent enquiries call <a href="tel:{NAP['phone_e164']}">{NAP['phone']}</a>.</p>
    <p class="form-message" aria-live="polite"></p>
  </form>
</section>
"""


def mobile_cta_bar(path: str) -> str:
    """Sticky bottom bar on phones: the three ways to enquire, one tap away on
    every page (the /quote wizard and thank-you page already are the action)."""
    if path in ("/quote", "/thank-you"):
        return ""
    return f"""
<div class="site-cta-bar" role="region" aria-label="Contact Axis Scaffolding">
  <a class="site-cta-call" href="tel:{NAP['phone_e164']}">Call</a>
  <a class="site-cta-wa" href="{WHATSAPP_URL}" target="_blank" rel="noopener noreferrer">{WHATSAPP_ICON}WhatsApp</a>
  <a class="site-cta-quote" href="/quote">Free Quote</a>
</div>
"""


def render_page(
    *,
    title: str,
    desc: str,
    path: str,
    body: str,
    breadcrumb_items: list[tuple[str, str]] | None = None,
    include_faq_schema: bool = False,
    preload_hero: bool = False,
    extra_schemas: list[dict] | None = None,
    robots: str = "index, follow",
) -> str:
    return f"""<!doctype html>
<html lang="en-GB">
{head_tags(title=title, desc=desc, path=path, breadcrumb_items=breadcrumb_items, include_faq_schema=include_faq_schema, preload_hero=preload_hero, extra_schemas=extra_schemas, robots=robots)}
<body>
  <div id="mouse-glow" aria-hidden="true"></div>
  <a href="#main-content" class="sr-only focus:not-sr-only">Skip to main content</a>
  {nav()}
  {moved_site_banner()}
  <main id="main-content">{body}</main>
  {footer()}
  {mobile_cta_bar(path)}
  {cookie_ui()}
  {project_lightbox()}
  {ga_config_script()}
  <script src="/assets/js/main.js" defer></script>
</body>
</html>
"""


def generate_media_assets() -> None:
    src_logo = ROOT / "assets/images/logo.png"
    if not src_logo.exists():
        raise FileNotFoundError("Missing assets/images/logo.png")

    with Image.open(src_logo) as logo_img:
        logo_rgb = logo_img.convert("RGB")
        logo_rgb.save(ROOT / "images/logo.webp", format="WEBP", quality=90)
        lw, lh = logo_rgb.size
        logo_rgb.resize((160, round(lh * 160 / lw)), Image.LANCZOS).save(
            ROOT / "images/logo-160w.webp", format="WEBP", quality=88
        )
        logo_rgb.save(ROOT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
        logo_rgb.resize((32, 32)).save(ROOT / "favicon-32x32.png", format="PNG")
        logo_rgb.resize((180, 180)).save(ROOT / "apple-touch-icon.png", format="PNG")

    for idx in range(1, 8):
        src = ROOT / f"assets/images/job{idx}.jpg"
        if src.exists():
            with Image.open(src) as im:
                im.convert("RGB").save(ROOT / f"images/project-{idx}.webp", format="WEBP", quality=66)

    # Newer project photos: the founder's original is archived in images/originals/
    # and turned into {slug}.webp plus 480/768 variants (never wider than the source).
    for slug in NEW_PROJECT_PHOTOS:
        src = ROOT / f"images/originals/{slug}.jpg"
        if not src.exists():
            continue
        with Image.open(src) as im:
            rgb = ImageOps.exif_transpose(im).convert("RGB")
            w0, h0 = rgb.size
            rgb.save(ROOT / f"images/{slug}.webp", format="WEBP", quality=85)
            for w in (480, 768):
                if w0 > w:
                    rgb.resize((w, round(h0 * w / w0)), Image.LANCZOS).save(
                        ROOT / f"images/{slug}-{w}w.webp", format="WEBP", quality=72
                    )

    hero_src = ROOT / "assets/images/job1.jpg"
    if hero_src.exists():
        with Image.open(hero_src) as im:
            rgb = im.convert("RGB")
            orig_w, orig_h = rgb.size
            # Cap the largest variant at 1920w — the widest size any srcset entry
            # below claims. Previously hero-bg.webp was saved at the source image's
            # full native resolution (several thousand px, ~3.8MB) but declared as
            # "1920w" in the srcset, so a matching browser downloaded the full
            # multi-megabyte original believing it was ~1920px wide.
            HERO_MAX_W = 1920
            if orig_w > HERO_MAX_W:
                base_h = round(orig_h * HERO_MAX_W / orig_w)
                rgb = rgb.resize((HERO_MAX_W, base_h), Image.LANCZOS)
                orig_w, orig_h = rgb.size
            rgb.save(ROOT / "images/hero-bg.webp", format="WEBP", quality=74)
            for w in (480, 768, 1024, 1440):
                if orig_w >= w:
                    h = round(orig_h * w / orig_w)
                    rgb.resize((w, h), Image.LANCZOS).save(
                        ROOT / f"images/hero-bg-{w}w.webp", format="WEBP", quality=(64 if w <= 768 else 74)
                    )

    og = Image.new("RGB", (1200, 630), "#0d0d0d")
    draw = ImageDraw.Draw(og)
    with Image.open(src_logo) as logo:
        logo = logo.convert("RGB").resize((220, 220))
        mask = Image.new("L", (220, 220), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.ellipse((0, 0, 219, 219), fill=255)
        og.paste(logo, (490, 120), mask)
        draw.ellipse((488, 118, 712, 342), outline="#c8cdd4", width=4)
    try:
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 58)
        subtitle_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 36)
    except OSError:
        title_font = ImageFont.load_default()
        subtitle_font = ImageFont.load_default()
    draw.text((278, 388), "Axis Scaffolding Essex", fill="white", font=title_font)
    draw.text((282, 468), "Reliable Scaffolding Across Essex", fill="white", font=subtitle_font)
    og.save(ROOT / "public/og-image.jpg", format="JPEG", quality=92)


def generate_css() -> None:
    css = """
:root {
  --bg-base:          #000000;
  --bg-depth:         #0a0a0a;
  --glass-bg:         rgba(255, 255, 255, 0.05);
  --glass-border:     rgba(255, 255, 255, 0.12);
  --accent:           #c8cdd4;
  --accent-light:     #e8eaed;
  --accent-dark:      #8e949c;
  --accent-hover:     #b0b7bf;
  --accent-glow:      rgba(200, 205, 212, 0.12);
  --highlight:        #ff8a1f;  /* service-card icon watermark colour */
  --accent-gradient:  linear-gradient(135deg,
                        #e8eaed 0%,
                        #9ba3ab 40%,
                        #c8cdd4 60%,
                        #e2e5e8 100%);
  --text-primary:     #ffffff;
  --text-body:        #e5e7eb;
  --text-muted:       #9ca3af;
  --border-subtle:    rgba(255, 255, 255, 0.08);
  --border-glass:     rgba(255, 255, 255, 0.14);

  /* V2 semantic tokens — additive aliases over the palette above.
     Existing component CSS keeps using the names above unchanged;
     new V2 components (hex system, parallax hero) use these. */
  --bg:            var(--bg-base);
  --surface:       var(--bg-depth);
  --surface-2:     #151515;
  --surface-3:     #1c1c1c;
  --text:          var(--text-primary);
  --text-secondary: var(--text-body);
  --silver:        var(--accent);
  --silver-dark:   var(--accent-dark);
  --silver-light:  var(--accent-light);
  --border:        var(--border-subtle);
  --border-strong: var(--border-glass);

  /* V2.1 spacing scale — the deliberate rhythm tokens the layout/
     alignment audit introduces. Mapped onto values already in use
     across the stylesheet (not invented numbers), so applying them
     doesn't shift anything visually — it just gives the repeated,
     structural values (section rhythm, grid gaps) a shared name
     instead of being restated as literals everywhere. */
  --space-3xs: 0.25rem;
  --space-2xs: 0.5rem;
  --space-xs:  0.75rem;
  --space-sm:  1rem;
  --space-md:  1.5rem;
  --space-lg:  2rem;
  --space-xl:  3rem;
  --space-2xl: 4.5rem;
  --space-3xl: 6rem;

  /* V2 Phase 2 — spacing and type scale. Used by the refined nav, card,
     trust-rail and cookie-banner components below; existing components
     keep their original hand-tuned values untouched. Independent, named
     differently, from the --space-3xs..3xl scale above — both are kept,
     each still has real consumers. */
  --space-1: 0.25rem; --space-2: 0.5rem;  --space-3: 0.75rem;
  --space-4: 1rem;    --space-5: 1.25rem; --space-6: 1.5rem;
  --space-8: 2rem;    --space-10: 2.5rem; --space-12: 3rem;
  --text-xs: 0.8125rem; --text-sm: 0.875rem; --text-base: 1rem;
  --text-lg: 1.125rem;  --text-xl: 1.25rem; --text-2xl: 1.5rem;
}

*, *::before, *::after { box-sizing: border-box; }

/* Metric-matched fallbacks: the system font is scaled to Poppins/Inter's width and
   line metrics so the web-font swap does not move text (fixes the h1 layout shift). */
@font-face { font-family:'Poppins Fallback'; font-weight:400 900;
  src:local('Arial Bold'),local('Arial-BoldMT'),local('Liberation Sans Bold'),local('Arimo Bold'),local('Helvetica Bold');
  size-adjust:104.5%; ascent-override:100.5%; descent-override:33.5%; line-gap-override:9.6%; }
@font-face { font-family:'Inter Fallback'; font-weight:400 500;
  src:local('Arial'),local('ArialMT'),local('Liberation Sans'),local('Arimo'),local('Helvetica');
  size-adjust:106%; ascent-override:86%; descent-override:21.5%; line-gap-override:0%; }
@font-face { font-family:'Inter Fallback'; font-weight:600 900;
  src:local('Arial Bold'),local('Arial-BoldMT'),local('Liberation Sans Bold'),local('Arimo Bold'),local('Helvetica Bold');
  size-adjust:106%; ascent-override:86%; descent-override:21.5%; line-gap-override:0%; }

html, body {
  margin: 0; padding: 0;
  background-color: #000000 !important;
  color: #d1d5db;
  font-family: 'Inter','Inter Fallback',system-ui,sans-serif;
  line-height: 1.6;
  overflow-x: hidden;
}

.skip-link {
  position: absolute; top: auto; left: -9999px; z-index: 9999;
  padding: 0.75rem 1.25rem; background: #000; color: #fff;
  font-size: 1rem; font-weight: 600; text-decoration: none;
  border-radius: 0 0 4px 0; transition: left 0s;
}
.skip-link:focus { left: 0; top: 0; }

h1,h2,h3,h4,h5,h6 {
  font-family: 'Poppins','Poppins Fallback',sans-serif;
  color: #ffffff; margin: 0 0 1rem; line-height: 1.2;
  letter-spacing: -0.01em;
}
/* Deliberate type scale — previously every heading below h1 fell back to
   the browser's UA default size, so hierarchy was accidental rather than
   designed. */
h1 { font-size: clamp(2.25rem, 4.5vw, 3.25rem); font-weight: 700; }
h2 { font-size: clamp(1.65rem, 3vw, 2.15rem); font-weight: 700; }
h3 { font-size: 1.2rem; font-weight: 600; letter-spacing: -0.005em; }
h4 { font-size: 1.05rem; font-weight: 600; letter-spacing: 0; }
p { margin: 0 0 1rem; color: #e5e7eb; }
li, td { color: #e5e7eb; }
small, .muted { color: #9ca3af; }
a { color: inherit; }
img { max-width: 100%; display: block; }
.container { width: min(1160px, calc(100% - 2rem)); margin: 0 auto; }

/* ── MOUSE GLOW ── */
#mouse-glow {
  position: fixed; top: 0; left: 0;
  width: 240px; height: 240px; border-radius: 50%;
  background: radial-gradient(circle,
    rgba(255,255,255,0.09) 0%,
    rgba(255,255,255,0.04) 35%,
    rgba(255,255,255,0.01) 60%,
    transparent 75%);
  pointer-events: none; z-index: 9998;
  transform: translate(-50%, -50%);
  transition: opacity 0.3s ease; will-change: left, top;
}
@media (hover: none), (max-width: 768px) {
  #mouse-glow { display: none !important; }
}

/* ── ACCESSIBILITY ── */
.sr-only {
  position:absolute; width:1px; height:1px;
  padding:0; margin:-1px; overflow:hidden;
  clip:rect(0,0,0,0); border:0;
}
.focus\\:not-sr-only:focus {
  position:fixed; left:1rem; top:1rem;
  width:auto; height:auto; clip:auto; margin:0;
  padding:0.6rem 1rem; background:#fff; color:#000;
  z-index:3000; border-radius:0.5rem;
}
a:focus-visible,button:focus-visible,
input:focus-visible,select:focus-visible,
textarea:focus-visible {
  outline:3px solid var(--accent); outline-offset:2px;
}

/* ── NAVBAR ── */
.site-header {
  position: sticky; top: 0; z-index: 1000;
  background: rgba(0,0,0,0.5) !important;
  backdrop-filter: blur(20px) saturate(180%);
  -webkit-backdrop-filter: blur(20px) saturate(180%);
  border-bottom: 1px solid rgba(255,255,255,0.07);
  transition: background 0.3s ease, box-shadow 0.3s ease;
}
.site-header.scrolled {
  background: rgba(0,0,0,0.92) !important;
  box-shadow: 0 4px 24px rgba(0,0,0,0.6);
}
.nav-wrap {
  display: grid; grid-template-columns: auto 1fr auto;
  align-items: center; gap: 1rem; min-height: 88px;
}
.logo-circle {
  border-radius: 50%; overflow: hidden;
  display: inline-flex; align-items: center;
  justify-content: center; background: #ffffff;
}
.logo-circle-nav {
  width:64px; height:64px;
  border: 2px solid rgba(255,255,255,0.25); padding: 6px;
}
.logo-circle-footer {
  width:80px; height:80px;
  border: 2px solid rgba(255,255,255,0.2); padding: 8px;
}
.logo-circle img {
  width:100%; height:100%;
  object-fit: contain !important; object-position: center;
}
.site-nav {
  display:flex; justify-content:center;
  align-items:center; gap:1.2rem;
}
.site-nav a:not(.cta-pill) {
  position:relative; text-decoration:none; color:#ffffff;
  font-weight:600; font-size:var(--text-sm); transition:color 0.2s;
  padding-bottom:2px;
}
.site-nav a:not(.cta-pill)::after {
  content:''; position:absolute; left:0; right:100%; bottom:0;
  height:1px; background:var(--silver);
  transition:right 0.2s ease;
}
.site-nav a:not(.cta-pill):hover { color: #c8cdd4; }
.site-nav a:not(.cta-pill):hover::after,
.site-nav a:not(.cta-pill):focus-visible::after { right:0; }
/* ── DROPDOWN MENUS ──
   Each top-level label is a real link to its hub page; the chevron button opens a
   panel of deeper links. Desktop: opens on hover / keyboard focus / click.
   Phones: panels are accordions inside the slide-out drawer. */
.nav-item { position:relative; display:flex; align-items:center; gap:0.1rem; }
.nav-home-mobile { display:none !important; }
.nav-sub-toggle {
  display:inline-flex; align-items:center; justify-content:center; width:26px; height:26px;
  background:none; border:0; padding:0; color:#fff; cursor:pointer; border-radius:6px;
}
.nav-sub-toggle:hover { color:var(--silver); }
.nav-sub-toggle svg { transition:transform 0.2s ease; }
.nav-item.open > .nav-sub-toggle svg { transform:rotate(180deg); }
.nav-sub {
  position:absolute; top:calc(100% + 14px); left:0; z-index:1100; min-width:230px;
  background:var(--surface); border:1px solid var(--border-strong); border-top:2px solid var(--silver);
  border-radius:12px; box-shadow:0 18px 44px rgba(0,0,0,0.65); padding:1.1rem 1.25rem;
  opacity:0; visibility:hidden; transform:translateY(6px);
  transition:opacity 0.18s ease, transform 0.18s ease, visibility 0.18s;
}
.nav-sub::before { content:""; position:absolute; left:0; right:0; top:-16px; height:16px; }
.nav-sub-services { width:max-content; max-width:calc(100vw - 2rem); display:grid; grid-template-columns:repeat(4,auto); gap:0.5rem 1.5rem; }
.nav-sub-areas { width:430px; }
.nav-sub-about { right:0; left:auto; }
.nav-sub ul { list-style:none; margin:0; padding:0; }
.nav-sub li { margin:0; }
.nav-sub a:not(.cta-pill) {
  display:block; padding:0.38rem 0; font-size:0.92rem; font-weight:500; color:#e5e7eb;
  text-decoration:none; white-space:nowrap;
}
.nav-sub a:not(.cta-pill)::after { display:none; }
.nav-sub a:not(.cta-pill):hover, .nav-sub a:not(.cta-pill):focus-visible { color:var(--silver); text-decoration:underline; }
.nav-sub-heading {
  margin:0 0 0.55rem; padding-bottom:0.5rem; border-bottom:1px solid var(--border-strong);
  color:var(--silver); font-size:0.72rem; font-weight:700;
  letter-spacing:0.08em; text-transform:uppercase;
}
.nav-group-toggle {
  display:block; width:100%; background:none; border:0; padding:0; margin:0; color:inherit; font:inherit;
  letter-spacing:inherit; text-transform:inherit; text-align:left; cursor:default; pointer-events:none;
}
.nav-group-toggle svg { display:none; }
.nav-sub-group + .nav-sub-group { border-left:1px solid var(--border-strong); padding-left:1.5rem; }
@media (min-width:769px) and (max-width:1139px) {
  .nav-sub-services { width:max-content; max-width:calc(100vw - 2rem); grid-template-columns:repeat(2,auto); }
  .nav-sub-group:nth-child(3) { border-left:0; padding-left:0; }
  .nav-sub-group:nth-child(n+3) { border-top:1px solid var(--border-strong); padding-top:1rem; margin-top:0.4rem; }
}
.nav-sub-cols { columns:2; column-gap:1.75rem; }
.nav-sub-foot {
  grid-column:1 / -1; display:flex; gap:1.5rem; flex-wrap:wrap; margin-top:0.6rem; padding-top:0.7rem;
  border-top:1px solid var(--border);
}
.nav-sub-areas .nav-sub-foot { display:block; }
.nav-sub-foot a:not(.cta-pill) { font-weight:700 !important; color:#fff !important; }
@media (min-width:769px) {
  /* The wide Services panel centres on the header, not on its own link, so it
     can never run off the right-hand edge of the screen. */
  .nav-item[data-nav="services"] { position:static; }
  .nav-sub-services { top:72px; left:0; right:0; margin-inline:auto; }
  .nav-item:hover > .nav-sub, .nav-item:focus-within > .nav-sub, .nav-item.open > .nav-sub {
    opacity:1; visibility:visible; transform:translateY(0);
  }  /* Escape closes a panel even while focus is still inside it. */
  .nav-item.nav-suppress > .nav-sub { opacity:0; visibility:hidden; transform:translateY(6px); }
}
.menu-toggle {
  display:none; width:48px; height:48px;
  border:1px solid rgba(255,255,255,0.4);
  background:rgba(255,255,255,0.1);
  border-radius:0.6rem;
  align-items:center; justify-content:center;
  gap:0.25rem; flex-direction:column; cursor: pointer;
}
.menu-toggle span { width:22px; height:2px; background:#fff; }


/* ── JOB PAGES: at-a-glance strip, sources ── */
.glance-strip { background:#0b0b0b; border-top:1px solid var(--border); border-bottom:1px solid var(--border); padding:1.5rem 0 1.1rem; }
.glance-grid { list-style:none; margin:0; padding:0; display:grid; grid-template-columns:repeat(4,1fr); gap:1rem; }
.glance-card { background:var(--surface); border:1px solid var(--border-strong); border-top:2px solid var(--silver); border-radius:12px; padding:1rem 1.1rem; display:flex; flex-direction:column; gap:0.35rem; }
.glance-label { color:var(--silver); font-size:0.72rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; }
.glance-value { color:#fff; font-size:1.2rem; line-height:1.25; font-family:'Poppins','Poppins Fallback',sans-serif; }
.glance-note { margin:0.9rem 0 0; color:#9ca3af; font-size:0.85rem; text-align:center; }
.proof-photo { width:100%; max-height:520px; object-fit:cover; object-position:center 35%; }
.source-note { margin-top:1.5rem; font-size:0.85rem; color:#9ca3af; }
.source-note a { color:#c8cdd4; text-decoration:underline; }
@media (max-width:900px) { .glance-grid { grid-template-columns:repeat(2,1fr); } }
@media (max-width:420px) { .glance-value { font-size:1.05rem; } }
.area-service-list { list-style:none; margin:0 0 2rem; padding:0; display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:0.6rem 2rem; }
.area-service-list li { border-bottom:1px solid var(--border); padding:0.5rem 0; }
.area-service-list a { font-weight:600; }
@media (max-width:640px) { .area-service-list { grid-template-columns:1fr; } }
/* Nav phone links */
.nav-phone-desktop { font-weight:600; color:#c8cdd4 !important; font-size:0.95rem; }
.nav-phone-mobile { display:none; font-weight:700; color:#c8cdd4; font-size:0.85rem; text-decoration:none; }

/* ── BUTTONS ── */
.btn {
  text-decoration:none; border-radius:9999px;
  padding:0.75rem 1.25rem; font-weight:600;
  display:inline-flex; align-items:center;
  justify-content:center; border:2px solid transparent;
  cursor:pointer; transition: all 0.2s ease;
}
/* A class-selector display rule beats the UA stylesheet's [hidden]
   selector on specificity, so any element styled with display here
   would otherwise stay visibly rendered even with the hidden attribute
   set — exactly the bug this line exists to prevent. */
.btn[hidden] { display:none !important; }
.btn-primary,
.cta-pill {
  position:relative; overflow:hidden;
  background: linear-gradient(135deg, #e8eaed 0%, #9ba3ab 40%, #c8cdd4 60%, #e2e5e8 100%) !important;
  color: #000000 !important; font-weight: 700 !important; border: none !important;
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.4), 0 4px 15px rgba(200,205,212,0.15) !important;
}
.btn-primary::before,
.cta-pill::before {
  content:''; position:absolute; top:0; bottom:0; left:-60%; width:40%;
  background:linear-gradient(115deg, transparent, rgba(255,255,255,0.55), transparent);
  transform:skewX(-20deg) translateX(-20%);
  transition:transform 0.5s ease; pointer-events:none;
}
.btn-primary:hover,
.cta-pill:hover {
  background: linear-gradient(135deg, #ffffff 0%, #c8cdd4 40%, #e2e5e8 100%) !important;
  transform: translateY(-1px) !important;
}
.btn-primary:hover::before,
.cta-pill:hover::before { transform:skewX(-20deg) translateX(340%); }
@media (prefers-reduced-motion:reduce) {
  .btn-primary::before, .cta-pill::before { display:none; }
}
.btn-outline { border-color:#fff; color:#fff; background:transparent; }
.btn-outline:hover { background:rgba(255,255,255,0.1); }
.btn-outline-orange { border-color:var(--accent); color:var(--accent); background:transparent; }
.btn-dark { background:rgba(255,255,255,0.08); color:#fff; }
.btn-light { background:#fff; color:#000; }
.btn-full { width:100%; }
.hero-cta-row { display:flex; flex-wrap:wrap; gap:0.75rem; justify-content:center; }

.cta-pill {
  /* Colour/hover/sweep are on the shared .btn-primary,.cta-pill rules
     above — this just supplies the pill-specific box model, since
     .cta-pill is used standalone (not combined with .btn) in the nav. */
  padding: 0 1.5rem !important; border-radius: 9999px !important; height:44px; line-height:1;
  text-decoration: none !important; display: inline-flex !important; align-items:center; justify-content:center;
}

/* ── HERO ── */
.hero {
  position:relative; min-height:100vh;
  display:flex; align-items:center;
  justify-content:center; color:#fff;
  overflow:hidden; background:#000000 !important;
}
.hero-media {
  position:absolute; top:-20%; left:0;
  width:100%; height:140%;
  object-fit:cover; object-position:center;
  will-change:transform; z-index:0;
}
.hero-overlay {
  position:absolute; inset:0;
  background:rgba(0,0,0,0.62) !important; z-index:1;
}
.hero-content { position:relative; z-index:3; text-align:center; }
.hero h1 {
  color:#fff; font-size:clamp(2.5rem,6vw,4rem);
  max-width:980px; margin-inline:auto;
}
.hero p { color:#fff; font-size:1.1rem; }
.hero-phone a { color:#fff; text-decoration:underline; font-weight:600; }

/* Hero trust rail — small structural "spec plate" tags rather than soft
   pills: flat corners, a thin silver top edge, hairline dividers between
   them, closer to an engineering nameplate than a marketing badge.
   (Design merged from Phase 2's premium redesign of this component.)

   display:inline-flex, not flex: a plain `flex` block still stretches
   to the full width of .hero-content and, with no justify-content, its
   flush-together spans sit left-aligned inside that oversized box — the
   exact "badges don't read as one balanced, centred group" bug the
   alignment audit fixed, just reintroduced by a different visual
   treatment of the same element. inline-flex sizes the whole plate to
   its content and lets it centre as a unit via the parent's
   text-align:center, the same way the plate's own bordered edge should
   only wrap its content, not the full hero width. */
.hero-trust-badges {
  display:inline-flex; flex-wrap:wrap; margin-top:1.75rem;
  border:1px solid rgba(255,255,255,0.18); border-radius:2px;
  overflow:hidden; backdrop-filter:blur(6px); -webkit-backdrop-filter:blur(6px);
}
.hero-trust-badges span {
  position:relative; background:rgba(0,0,0,0.35);
  border-top:2px solid var(--silver);
  border-left:1px solid rgba(255,255,255,0.14);
  color:#fff; font-size:var(--text-xs); font-weight:600;
  letter-spacing:0.03em; text-transform:uppercase;
  padding:0.5rem 0.9rem;
}
.hero-trust-badges span:first-child { border-left:none; }
/* Phones: a tidy centred 2x2 grid instead of a ragged wrapped row (the third
   badge used to sit alone, left-aligned, under the first two). */
@media (max-width:640px) {
  .hero-trust-badges { display:grid; grid-template-columns:1fr 1fr; width:100%; max-width:340px; margin-left:auto; margin-right:auto; }
  .hero-trust-badges span { text-align:center; display:flex; align-items:center; justify-content:center; padding:0.6rem 0.4rem; font-size:0.7rem; line-height:1.25; }
  .hero-trust-badges span:nth-child(odd) { border-left:none; }
  .hero-trust-badges span:nth-child(n+3) { border-top:2px solid var(--silver); }
}

/* ── HERO PARALLAX ──
   Photo-only. An earlier version also carried a hex mesh layer directly
   over the hero photograph — visually wrong (photography must stay
   clean; see .hex-texture below for where the structural signature
   actually belongs). Motion is transform-only (driven by JS setting a
   CSS custom property), so it never triggers layout/paint of anything
   else. Desktop pointer devices only — see generate_js(); everywhere
   else the layer is simply static. */
.hero-media { transform:translateY(var(--hero-parallax-y, 0px)); }
@media (prefers-reduced-motion:reduce) {
  .hero-media { transform:none !important; }
}

/* ── WHAT WE DO (homepage, immediately after hero) ──
   A short, concrete "here is what we do" statement plus three plain
   text links into the real service-group anchors below — deliberately
   NOT another card grid; the decision-grid further down the page is
   the card-based routing mechanism, this is just a pointer. */
.what-we-do-routes {
  display:flex; flex-wrap:wrap; gap:0.5rem 1.5rem; margin-top:1.25rem;
  list-style:none; padding:0;
}
.what-we-do-routes a {
  color:var(--silver); font-weight:600; font-size:var(--text-sm);
  text-decoration:underline; text-underline-offset:3px;
}

/* ── SELECTIVE SPLIT-IMAGE PARALLAX ──
   Applied to exactly one homepage section (For Builders & Roofers) per
   explicit direction: hero gets the strong parallax, project imagery
   stays static, and at most one other "major split-image section" gets
   very subtle movement. Same desktop-pointer/reduced-motion/mobile
   guards as the hero (see generate_js()), a smaller ratio (0.06) so it
   reads as barely-there depth, not a second hero effect. */
.parallax-split .parallax-image { transform:translateY(var(--split-parallax-y, 0px)); will-change:transform; }
@media (prefers-reduced-motion:reduce) {
  .parallax-split .parallax-image { transform:none !important; }
}

/* ── SECTIONS ── */
.section { padding:var(--space-2xl) 0; }
.section-light { background:#0a0a0a !important; }
.section-dark  { background:#000000 !important; }
.section-dark h2,.section-dark h3,.section-dark p { color:#ffffff; }
.section-intro { color:#9ca3af; margin-bottom:1.5rem; }

/* ── PAPER (genuinely light) SECTIONS ──
   .section-light is actually #0a0a0a — near-black, barely distinguishable
   from .section-dark's #000000. Used everywhere on the site, so it isn't
   touched here (redefining it would ripple through every page's child
   text colours, which assume a dark backdrop). This is a separate,
   self-contained light surface — genuine white/black editorial contrast,
   not another shade of near-black — used deliberately on a few homepage
   sections to break up what would otherwise be dark-on-dark-on-dark for
   the entire page. */
.section-paper { background:#f2f1ee !important; }
.section-paper h2, .section-paper h3, .section-paper h4 { color:#0a0a0a; }
.section-paper p, .section-paper li, .section-paper td { color:#2b2b2b; }
.section-paper .section-intro { color:#5a5a58; }
.section-paper a:not(.btn) { color:#000; text-decoration-color:#8e949c; }
.section-paper .process-num {
  background:linear-gradient(135deg,#1c1c1c,#3a3a3a); color:#fff;
}
.section-paper .process-step h3 { color:#0a0a0a; }
.section-paper .process-step p { color:#4a4a48; }
.section-paper .direct-answer {
  color:#0a0a0a; background:#fff; border-left-color:#8e949c;
  box-shadow:0 1px 2px rgba(0,0,0,0.08);
}
.section-paper .pricing-factors { color:#2b2b2b; }
.section-paper .pricing-factors li::marker { color:#8e949c; }

/* ── TRUST RAIL ── */
.trust-bar {
  background:var(--surface) !important;
  border-top:1px solid var(--border-strong);
  border-bottom:1px solid var(--border-strong);
  padding:var(--space-8) 0; overflow-x:auto;
}
.trust-items { display:flex; gap:0; justify-content:center; flex-wrap:wrap; }
.trust-item {
  display:flex; flex-direction:column; align-items:center; gap:var(--space-1);
  padding:0 var(--space-8); border-left:1px solid var(--border);
}
.trust-item:first-child { border-left:none; }
.trust-number,.trust-static { font-family:'Poppins','Poppins Fallback',sans-serif; font-size:1.9rem; font-weight:700; color:#ffffff; letter-spacing:-0.02em; }
.trust-label { color:#9ca3af; font-size:var(--text-xs); text-align:center; text-transform:uppercase; letter-spacing:0.04em; }
@media (max-width:768px) {
  .trust-item { padding:0 var(--space-4); }
}

/* ── CARD SYSTEM ──
   Default surface is solid and architectural — a deliberate steel panel
   with a bright top edge, not glass. Heavy blur/saturate/brightness glass
   used to be applied to every card on the site; that's now reserved for
   .quote-form-card alone (the one genuine floating/input panel). Solid
   cards read as material, not as a translucent overlay effect. */
.service-card,
.testimonial-card,
.contact-card,
.social-card,
.decision-card {
  position: relative;
  background: var(--surface-2) !important;
  border: 1px solid var(--border) !important;
  border-top: 2px solid var(--border-strong) !important;
  border-radius: 10px !important;
  box-shadow: 0 1px 2px rgba(0,0,0,0.4), 0 8px 24px rgba(0,0,0,0.35) !important;
  transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease !important;
}
.service-card:hover,
.testimonial-card:hover,
.social-card:hover,
.decision-card:hover {
  transform: translateY(-3px) !important;
  border-color: var(--silver) !important;
  box-shadow: 0 4px 8px rgba(0,0,0,0.45), 0 16px 36px rgba(0,0,0,0.4) !important;
}

/* Reserved glass — the quote form and quote wizard only (the genuine
   floating/input panels on the site). */
.glass-card,
.quote-form-card,
.quote-wizard-card {
  position: relative; overflow: hidden;
  background: rgba(255,255,255,0.045) !important;
  border: 1px solid var(--border-strong) !important;
  backdrop-filter: blur(16px) saturate(160%) !important;
  -webkit-backdrop-filter: blur(16px) saturate(160%) !important;
  border-radius: 14px !important;
  box-shadow:
    0 4px 6px rgba(0,0,0,0.4),
    0 10px 40px rgba(0,0,0,0.5),
    inset 0 1px 0 rgba(255,255,255,0.10) !important;
}
.quote-form-card:hover,
.quote-wizard-card:hover { transform: none !important; }

/* ── SERVICES GRID ──
   Both .services-grid and .service-listing always render the same 9
   SERVICES entries, so — unlike .decision-grid, which is reused with
   varying counts — this can be a fully deliberate, zero-ambiguity
   composition rather than a general-purpose fallback:
     mobile           (≤768px):     1 column
     tablet + desktop (≥769px):     3 columns → 9 = 3 + 3 + 3, always
   A 2-column tablet tier was deliberately rejected: 9 services in 2
   columns is 4 + 4 + 1, the exact orphan-row problem this system
   exists to avoid. Percentage-based flex-basis (not a fixed px
   value) means a full row always sums to exactly 100% and sits flush
   with the container edges, matching every other section. */
.services-grid, .service-listing {
  display:flex; flex-wrap:wrap; justify-content:center; gap:1rem;
}
.services-grid .service-card, .service-listing .service-card {
  flex:0 0 100%;
}
@media (min-width:769px) {
  .services-grid .service-card, .service-listing .service-card {
    flex-basis:calc(33.333% - 0.667rem);
  }
}
.service-card { padding:1.5rem; }
/* Photo strip on the right of each card, fading into the dark card so the
   text stays on solid dark. Silver top edge keeps the existing theme. */
.services-grid .service-card {
  overflow:hidden; border-top:2px solid var(--silver) !important; min-height:270px;
  display:flex; flex-direction:column; align-items:flex-start;
}
.service-card-photo { position:absolute; inset:0; z-index:0; }
.service-card-photo img {
  width:100%; height:100%; object-fit:cover; object-position:center; display:block;
  transition:transform 0.5s ease;
}
.service-card-photo::after {
  content:""; position:absolute; inset:0;
  background:linear-gradient(90deg, rgba(14,14,14,0.98) 0%, rgba(14,14,14,0.95) 55%, rgba(14,14,14,0.45) 78%, rgba(14,14,14,0.08) 100%);
}
.service-card:hover .service-card-photo img { transform:scale(1.05); }
.service-card > *:not(.service-card-photo) { position:relative; z-index:1; }
.service-card > p { max-width:66%; }
.services-grid .service-card > a {
  margin-top:auto; display:inline-block; padding:0.55rem 1.15rem;
  border:1px solid var(--silver); border-radius:9999px; font-size:0.9rem;
}
.services-grid .service-card > a:hover { background:var(--silver); color:#000 !important; }
.service-card-urgent .service-card-photo::after {
  background:linear-gradient(90deg, rgba(30,10,10,0.98) 0%, rgba(30,10,10,0.95) 55%, rgba(30,10,10,0.5) 78%, rgba(30,10,10,0.1) 100%);
}
.services-grid .service-card-urgent { border-top-color:rgba(255,120,120,0.6) !important; }
@media (prefers-reduced-motion: reduce) { .service-card-photo img { transition:none; } }

/* "Why choose us" — three tick-badge points. */
.why-axis { padding-top:var(--space-8, 2rem); padding-bottom:var(--space-8, 2rem); }
.why-axis .why-panel {
  background:#ffffff; color:#111827; border-radius:14px; padding:2.25rem 2.5rem 2.5rem;
  box-shadow:0 8px 30px rgba(0,0,0,0.45);
}
.why-axis .why-panel h2 { color:#0a0a0a; margin-top:0; }
.why-axis .why-panel .why-item h3 { color:#0a0a0a; }
.why-axis .why-panel .why-item p { color:#374151; }
.why-axis .why-panel .why-item svg { color:#f07800; }
@media (max-width:768px) { .why-axis .why-panel { padding:1.75rem 1.4rem 2rem; } }
.why-axis .why-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:var(--space-8, 2rem); margin-top:var(--space-6, 1.5rem); }
.why-item svg { width:52px; height:52px; color:var(--highlight); margin-bottom:0.9rem; display:block; }
.why-item h3 { font-size:1.2rem; margin:0 0 0.5rem; color:#fff; }
.why-item p { margin:0; color:var(--text-secondary); line-height:1.65; max-width:34ch; }
@media (max-width:768px) { .why-axis .why-grid { grid-template-columns:1fr; gap:1.75rem; } }
.service-icon {
  width:40px; height:40px; border-radius:50%;
  background: linear-gradient(135deg, #c8cdd4, #8e949c) !important;
  margin-bottom:0.75rem;
}
.service-card h2, .service-card h3, .service-card h4 { margin-bottom:0.5rem; font-size:1.1rem; }
.service-card p { margin-bottom:0.75rem; }
.service-card a { color:#e5e7eb; font-weight:600; text-decoration:none; }
.service-card a:hover { color:#ffffff; }
/* "Who is this for?" as a quick visual cue, not a sentence to read —
   a restrained outlined pill directly under the name, so a visitor
   can tell who a card is for before reading anything else. Outlined,
   not filled: a badge should be a cue, not compete with the heading. */
.service-card-audience {
  display:inline-block; color:var(--silver, #c8cdd4);
  border:1px solid rgba(200,205,212,0.4); border-radius:9999px;
  font-size:0.72rem; font-weight:700; letter-spacing:0.03em;
  text-transform:uppercase; padding:0.2rem 0.65rem; margin-bottom:0.75rem;
}
/* Same accent Emergency already uses on the homepage decision grid —
   reused here so the one genuinely time-critical service reads as
   different wherever it appears, not just on that one card. */
.service-card-urgent {
  border-color:rgba(255,100,100,0.35) !important;
  border-top-color:rgba(255,120,120,0.6) !important;
  background:rgba(255,50,50,0.06) !important;
}
.service-card-urgent:hover { border-color:rgba(255,120,120,0.55) !important; }

/* ── SERVICE GROUPS ──
   Three functional groups instead of nine equally-weighted cards —
   the product-design fix, not just a visual one: a visitor should
   recognise which third of the page is theirs before reading a single
   card. Each group is a self-contained services-grid with exactly 3
   cards, so the flex composition system above always renders one full,
   flush row per group — never an orphan. */
.services-group + .services-group { margin-top:2.5rem; }
.services-group-heading { margin-bottom:0.35rem; }
.services-group-intro { color:#9ca3af; font-size:0.95rem; margin:0 0 1.25rem; }

/* ── SPLIT GRID ── */
.split-grid { display:grid; grid-template-columns:1fr 1fr; gap:2rem; align-items:center; }
.rounded-image { border-radius:1rem; }

/* ── USP LIST ── */
.usp-list { list-style:none; padding:0; margin:0 0 1.25rem; }
.usp-list li { margin-bottom:0.7rem; padding-left:1.5rem; position:relative; color:#d1d5db; }
.usp-list li::before {
  content:'✔'; position:absolute; left:0;
  background: linear-gradient(135deg, #e8eaed, #9ba3ab);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  background-clip: text;
}
@supports not (-webkit-background-clip: text) {
  .usp-list li::before { color:#c8cdd4 !important; -webkit-text-fill-color:unset !important; }
}
.about-blurb {
  background:rgba(255,255,255,0.04);
  border-left:4px solid rgba(255,255,255,0.18);
  padding:0.9rem; border-radius:0.75rem; color:#d1d5db;
}

/* ── PROJECTS — EDITORIAL CARDS ──
   Photography does the work here, not card chrome: flat corners, no
   glass, no gradient overlay, no icons. Metadata (label + location) is
   always visible below the photo — it used to live in a figcaption that
   only appeared on :hover, which meant it was permanently invisible on
   touch devices (no hover state). "View project" is the one genuinely
   supplementary hover affordance; everything a customer actually needs
   to evaluate the project is visible without interaction. */
.projects-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:var(--space-8) var(--space-6); }
/* /gallery's full portfolio: uniform 4:5 tiles so rows line up. Only a
   genuinely landscape photo spans two columns (33:20 ≈ the height of a 4:5
   tile), so nothing portrait is cropped to a wide strip and
   rows stay level. grid-auto-flow:dense repacks cleanly when filtered. */
.projects-grid-portfolio { grid-auto-flow: dense; gap:var(--space-10) var(--space-6); }
.projects-grid-portfolio .project-item-landscape { grid-column: span 2; }
.projects-grid-portfolio .project-item-landscape .project-item-media { aspect-ratio: 33/20; }
@media (max-width:900px) {
  .projects-grid-portfolio .project-item-landscape { grid-column: span 1; }
  .projects-grid-portfolio .project-item-landscape .project-item-media { aspect-ratio: 4/5; }
}
/* Homepage: three equal tiles, same 4:3 crop, so the row reads as one set. */
.projects-grid-home .project-item-media { aspect-ratio: 4/3; }
.projects-grid-home .project-item-media img { object-position: center 40%; }
@media (min-width:1025px) { .projects-grid-home-4 { grid-template-columns:repeat(4,minmax(0,1fr)); } }
@media (max-width:1024px) { .projects-grid-home { grid-template-columns:repeat(2,minmax(0,1fr)); } }
@media (max-width:640px) { .projects-grid-home { grid-template-columns:1fr; } }
/* "Recently Added" on /gallery only — genuine, founder-confirmed photos
   not yet matched to a town/service, so no lightbox, no area/service link,
   no category filter: just the photo (opens full-size in a new tab) and an
   honest caption. Same flat, photography-first treatment as .project-item. */
.untagged-photo-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:var(--space-8) var(--space-6); }
.untagged-photo a { display:block; overflow:hidden; aspect-ratio:4/5; background:var(--surface-2); border-top:2px solid var(--border-strong); }
.untagged-photo img { width:100%; height:100%; object-fit:cover; display:block; transition:transform 0.5s ease; }
.untagged-photo a:hover img, .untagged-photo a:focus-visible img { transform:scale(1.04); }
.untagged-photo figcaption { padding:var(--space-3) 0 0; color:var(--text-muted); font-size:var(--text-sm); }
@media (max-width:640px) { .untagged-photo-grid { grid-template-columns:1fr; } }
.project-item { position:relative; margin:0; }
.project-item-media {
  position:relative; display:block; overflow:hidden; width:100%;
  aspect-ratio:4/5; background:var(--surface-2);
  border-top:2px solid var(--border-strong);
  border-left:none; border-right:none; border-bottom:none;
  padding:0; margin:0; font:inherit; text-align:inherit; cursor:pointer;
}
.project-item-media img {
  width:100%; height:100%; object-fit:cover; display:block;
  transition:transform 0.5s ease;
}
.project-item-media:hover img,
.project-item-media:focus-visible img { transform:scale(1.04); }
.project-item-media::after {
  content:'View project \2192'; position:absolute; right:var(--space-3); bottom:var(--space-3);
  background:rgba(0,0,0,0.55); border:1px solid var(--silver); color:#fff;
  font-size:var(--text-xs); font-weight:600; letter-spacing:0.02em;
  padding:0.35rem 0.7rem; opacity:0; transform:translateY(6px);
  transition:opacity 0.2s ease, transform 0.2s ease; pointer-events:none;
}
.project-item-media:hover::after,
.project-item-media:focus-visible::after { opacity:1; transform:translateY(0); }
.project-item figcaption { padding:var(--space-3) 0 0; }
.project-item-label { display:block; color:#fff; font-weight:600; font-size:var(--text-base); }
.project-item-meta { display:block; color:var(--text-muted); font-size:var(--text-sm); margin-top:0.2rem; }
.project-item-meta a { color:var(--text-muted); text-decoration:underline; text-underline-offset:2px; }
.project-item-meta a:hover { color:var(--silver); }
.project-item-desc { color:var(--text-secondary); font-size:var(--text-sm); margin:var(--space-2) 0 0; }
.project-item-service-link {
  display:inline-block; color:var(--silver); font-size:var(--text-xs); font-weight:600;
  text-decoration:none; margin-top:var(--space-2);
}
.project-item-service-link:hover { text-decoration:underline; }

/* Homepage: one large featured project + secondaries, not a wall of
   identical tiles. */
.projects-feature-grid {
  display:grid; grid-template-columns:1.4fr 1fr; gap:var(--space-8) var(--space-6);
  align-items:start;
}
.projects-feature-grid .project-item-featured .project-item-media { aspect-ratio:4/3; }
.projects-feature-grid .project-item-featured .project-item-label { font-size:var(--text-2xl); }
.projects-feature-grid .project-item-featured .project-item-desc {
  font-size:var(--text-lg); line-height:1.55; color:var(--text-secondary);
  border-left:2px solid var(--border-strong); padding-left:var(--space-4); margin-top:var(--space-3);
}
.projects-feature-secondary { display:flex; flex-direction:column; gap:var(--space-8); }
/* Desktop only: secondary projects read as a short editorial list (photo
   beside caption) rather than two more stacked cards identical to the
   featured one above. Collapses back to the normal stacked project-item at
   1024px and below, where the existing responsive rules already apply. */
@media (min-width:1025px) {
  .projects-feature-secondary .project-item { display:flex; gap:var(--space-4); align-items:flex-start; }
  .projects-feature-secondary .project-item-media { width:120px; flex:none; }
  .projects-feature-secondary .project-item-media::after { display:none; }
  .projects-feature-secondary .project-item figcaption { padding-top:0; }
}

/* /gallery: one large featured project ahead of the filterable grid —
   same "photography first, cards second" principle as the homepage,
   applied to the full portfolio page. */
.section-eyebrow {
  color:var(--silver); font-size:var(--text-xs); font-weight:700;
  text-transform:uppercase; letter-spacing:0.08em; margin:0 0 var(--space-3);
}
.projects-grid-heading { margin-top:0; }
.projects-feature-single { margin-bottom:var(--space-12); max-width:900px; }
.projects-feature-single .project-item-media { aspect-ratio:16/10; }
@media (max-width:640px) {
  .projects-feature-single .project-item-media { aspect-ratio:4/3; }
}

@media (prefers-reduced-motion:reduce) {
  .project-item-media img { transition:none; }
  .project-item-media::after { transition:none; }
}
.centered { text-align:center; }

/* ── PROJECT FILTERS ── */
.project-filters { display:flex; flex-wrap:wrap; gap:0.6rem; margin:var(--space-6) 0 var(--space-8); }
.project-filter-btn {
  background:transparent; border:1px solid var(--border-strong); color:var(--text-secondary);
  border-radius:9999px; padding:0.45rem 1.1rem; font-size:var(--text-sm); font-weight:600;
  cursor:pointer; transition:border-color 0.2s ease, color 0.2s ease, background 0.2s ease;
}
.project-filter-btn:hover { border-color:var(--silver); color:#fff; }
.project-filter-btn[aria-pressed="true"] {
  background:var(--silver); border-color:var(--silver); color:#000;
}
.project-item[hidden] { display:none; }

/* ── PROJECT LIGHTBOX ──
   Full-size view of the real photograph. Every control is always
   rendered (no hover-only affordances) — close/prev/next are plain
   buttons, always visible and keyboard-reachable while open. */
.project-lightbox {
  position:fixed; inset:0; z-index:100000;
  background:rgba(0,0,0,0.94);
  display:flex; align-items:center; justify-content:center;
  padding:var(--space-6);
}
.project-lightbox[hidden] { display:none; }
body.lightbox-open { overflow:hidden; }
.project-lightbox-figure {
  max-width:min(1100px, 92vw); max-height:92vh; margin:0;
  display:flex; flex-direction:column; align-items:center; gap:var(--space-4);
}
.project-lightbox-img {
  max-width:100%; max-height:72vh; width:auto; height:auto;
  object-fit:contain; border-top:2px solid var(--silver); display:block;
}
.project-lightbox-figure figcaption { text-align:center; max-width:640px; }
.project-lightbox-label { display:block; color:#fff; font-weight:600; font-size:var(--text-lg); }
.project-lightbox-meta { display:block; color:var(--text-muted); font-size:var(--text-sm); margin-top:0.2rem; }
.project-lightbox-desc { color:var(--text-secondary); font-size:var(--text-sm); margin:var(--space-2) 0 0; }
.project-lightbox-close,
.project-lightbox-prev,
.project-lightbox-next {
  position:fixed; background:rgba(10,10,10,0.7); border:1px solid var(--border-strong);
  color:#fff; border-radius:50%; width:48px; height:48px; font-size:1.4rem;
  display:flex; align-items:center; justify-content:center; cursor:pointer;
  transition:border-color 0.2s ease, background 0.2s ease;
}
.project-lightbox-close:hover,
.project-lightbox-prev:hover,
.project-lightbox-next:hover { border-color:var(--silver); background:rgba(10,10,10,0.9); }
.project-lightbox-close { top:var(--space-6); right:var(--space-6); }
.project-lightbox-prev { left:var(--space-4); top:50%; transform:translateY(-50%); }
.project-lightbox-next { right:var(--space-4); top:50%; transform:translateY(-50%); }
.project-lightbox-prev:disabled,
.project-lightbox-next:disabled { opacity:0.3; cursor:default; }
@media (max-width:640px) {
  .project-lightbox { padding:var(--space-4); }
  .project-lightbox-prev,.project-lightbox-next { width:40px; height:40px; font-size:1.1rem; }
  .project-lightbox-close { width:40px; height:40px; top:var(--space-3); right:var(--space-3); }
  .project-lightbox-prev { left:var(--space-2); }
  .project-lightbox-next { right:var(--space-2); }
}

/* ── TESTIMONIALS ── */
.testimonial-carousel { overflow:hidden; }
.testimonial-track { display:flex; transition:transform 0.5s ease; }
.testimonial-card { min-width:100%; padding:1.75rem; }
.review-stars {
  color:#f5c518; font-size:1.3rem; letter-spacing:2px;
  margin-bottom:0.75rem; display:block;
}
.review-stars span { color:#f5c518 !important; display:inline-block; line-height:1; }
.review-text {
  color:#d1d5db; font-size:0.95rem; line-height:1.7;
  font-style:italic; margin:0 0 1.25rem; padding:0; border:none;
}
.reviewer-info { display:flex; align-items:center; justify-content:space-between; gap:0.5rem; flex-wrap:wrap; }
.reviewer-name { color:#ffffff; font-family:'Poppins','Poppins Fallback',sans-serif; font-weight:600; font-size:0.9rem; }
.review-source { display:flex; align-items:center; gap:0.35rem; color:#9ca3af; font-size:0.78rem; }
.review-source img { width:16px; height:16px; display:inline-block; }
.review-summary { margin:0.25rem 0 1.5rem; color:#d1d5db; font-size:1rem; }
.review-summary strong { color:#ffffff; }
.review-summary-stars { color:#f5c518; letter-spacing:2px; }
.review-summary a { color:#c8cdd4; text-decoration:underline; }
.testimonial-wrap { position:relative; display:flex; align-items:center; gap:0.5rem; }
.testimonial-wrap .testimonial-carousel { flex:1; min-width:0; }
.testimonial-nav {
  flex:none; width:44px; height:44px; border-radius:50%; cursor:pointer;
  background:#151515; color:#fff; border:1px solid var(--border-strong); font-size:1.6rem; line-height:1;
}
.testimonial-nav:hover { background:#222; border-color:var(--silver); }
.review-strip-grid { display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:1rem; }
.review-strip-grid .testimonial-card { min-width:0; }
@media (max-width:900px) { .review-strip-grid { grid-template-columns:1fr; } }
@media (max-width:640px) {
  .testimonial-nav { width:40px; height:40px; font-size:1.4rem; }
  /* full-width card, arrows centred underneath instead of squeezing it */
  .testimonial-wrap { flex-wrap:wrap; justify-content:center; gap:0.75rem 1rem; }
  .testimonial-wrap .testimonial-carousel { order:1; flex:1 1 100%; }
  .testimonial-prev { order:2; }
  .testimonial-next { order:3; }
}

/* ── AREA PILLS ── */
.area-detail-list { list-style:none; padding:0; margin:0 0 1rem; display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:0.9rem 2rem; }
.area-detail-list li { color:#d1d5db; line-height:1.5; }
.area-detail-link { font-weight:600; color:#fff; text-decoration:underline; text-underline-offset:3px; margin-right:0.25rem; }
.area-detail-link:hover { color:var(--accent); }
.area-pills { list-style:none; padding:0; margin:0; display:flex; flex-wrap:wrap; gap:0.6rem; }
.area-pills li { display:inline-flex; }
.area-pill-link {
  display:inline-block; padding:0.45rem 0.9rem;
  border:1px solid #c8cdd4 !important; color:#c8cdd4 !important;
  border-radius:9999px; text-decoration:none; font-weight:500;
}
.area-pill-link:hover {
  background: linear-gradient(135deg, #e8eaed, #c8cdd4) !important;
  color: #000000 !important; border-color:transparent !important;
}

/* ── FAQ ── */
.faq-wrap { max-width:900px; }
.faq-item {
  background:rgba(255,255,255,0.03) !important;
  border:1px solid rgba(255,255,255,0.08) !important;
  border-radius:12px; margin-bottom:0.75rem;
  overflow:hidden; transition:all 0.3s ease;
}
.faq-item.open {
  border-left:3px solid #c8cdd4 !important;
  background:rgba(200,205,212,0.04) !important;
}
.faq-question {
  width:100%; text-align:left; background:transparent; border:none;
  padding:1rem; font-size:1rem; font-weight:600; cursor:pointer;
  color:#ffffff !important;
}
.faq-answer { display:none; padding:0 1rem 1rem; color:#d1d5db !important; }

/* ── QUOTE FORM ── */
.quote-form-card { padding:1.5rem; }
.quote-form-card form p { margin-bottom:0.9rem; }
.quote-form-card label { display:block; margin-bottom:0.35rem; font-weight:600; color:#ffffff !important; }
.quote-form-card input,
.quote-form-card select,
.quote-form-card textarea {
  width:100%; background:rgba(255,255,255,0.06) !important;
  border:1px solid rgba(255,255,255,0.14) !important;
  border-radius:10px !important; color:#ffffff !important;
  padding:0.7rem 0.9rem !important; font:inherit !important;
  transition:border-color 0.2s ease !important;
}
.quote-form-card input:focus,
.quote-form-card select:focus,
.quote-form-card textarea:focus {
  border-color:rgba(255,255,255,0.45) !important; outline:none !important;
  background:rgba(255,255,255,0.09) !important;
}
.quote-form-card select option { background:#0a0a0a; color:#ffffff; }
.quote-form-card textarea { min-height:120px; }
.form-message { min-height:1.2rem; font-weight:600; color:#34d399; }

/* ── QUOTE WIZARD ──
   A premium multi-step project-intake tool, built as ONE real <form>
   (same FormSubmit action, same .axis-quote-form submit/consent/analytics
   handling already used everywhere else on the site) with a client-side
   JS layer on top that shows one fieldset at a time. Without JS every
   fieldset is visible and the real submit button is already showing —
   it degrades to one long working form, not a broken one. */
.quote-wizard-card { padding:1.75rem; }
.quote-wizard-card form p { margin-bottom:0.9rem; }
.quote-wizard-card label { display:block; margin-bottom:0.35rem; font-weight:600; color:#ffffff !important; }
.quote-wizard-card .quote-optional { font-weight:400; color:#9ca3af; }
.quote-wizard-card input[type="text"],
.quote-wizard-card input[type="tel"],
.quote-wizard-card input[type="email"],
.quote-wizard-card input:not([type]),
.quote-wizard-card select,
.quote-wizard-card textarea {
  width:100%; background:rgba(255,255,255,0.06) !important;
  border:1px solid rgba(255,255,255,0.14) !important;
  border-radius:10px !important; color:#ffffff !important;
  padding:0.7rem 0.9rem !important; font:inherit !important;
  transition:border-color 0.2s ease !important;
}
.quote-wizard-card input:focus,
.quote-wizard-card select:focus,
.quote-wizard-card textarea:focus {
  border-color:rgba(255,255,255,0.45) !important; outline:none !important;
  background:rgba(255,255,255,0.09) !important;
}
.quote-wizard-card select option { background:#0a0a0a; color:#ffffff; }
.quote-wizard-card textarea { min-height:110px; }
.quote-wizard-card fieldset { border:none; padding:0; margin:0 0 1.5rem; }
.quote-wizard-card legend { font-family:'Poppins','Poppins Fallback',sans-serif; font-size:1.2rem; font-weight:600; color:#fff; padding:0; margin:0 0 1rem; }
.quote-wizard-card input[type="file"] { color:var(--text-secondary); }
.quote-help-text { color:var(--text-muted); font-size:0.9rem; margin:0 0 0.75rem; }

.quote-progress ol { list-style:none; display:flex; flex-wrap:wrap; gap:0.5rem 0; padding:0; margin:0 0 1.75rem; }
.quote-progress-step {
  display:flex; align-items:center; gap:0.4rem; flex:1; min-width:0;
  color:var(--text-muted); font-size:0.78rem; font-weight:600;
}
.quote-progress-num {
  flex-shrink:0; width:1.6rem; height:1.6rem; border-radius:50%;
  border:1px solid var(--border-strong); display:flex; align-items:center; justify-content:center;
  font-size:0.8rem;
}
.quote-progress-step.is-active { color:#fff; }
.quote-progress-step.is-active .quote-progress-num { background:var(--silver); color:#000; border-color:var(--silver); }
.quote-progress-step.is-done .quote-progress-num { background:rgba(200,205,212,0.25); border-color:var(--silver); }
.quote-progress-label { white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
@media (max-width:560px) {
  .quote-progress-label { display:none; }
}

.quote-choice-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(180px,1fr)); gap:0.6rem; }
.quote-choice {
  position:relative; display:flex; align-items:center;
  border:1px solid var(--border-strong); border-radius:10px;
  padding:0.75rem 1rem; cursor:pointer; color:var(--text-secondary);
  font-weight:600; font-size:0.92rem; transition:border-color 0.2s ease, background 0.2s ease, color 0.2s ease;
}
.quote-choice input { position:absolute; opacity:0; width:1px; height:1px; }
.quote-choice:hover { border-color:var(--silver); color:#fff; }
.quote-choice:has(input:checked),
.quote-choice.is-checked { background:var(--silver); border-color:var(--silver); color:#000; }
.quote-choice:has(input:focus-visible),
.quote-choice.is-focused { outline:3px solid var(--silver); outline-offset:2px; }
.quote-choice input:focus-visible { outline:none; } /* outline lives on the label above instead */

.quote-emergency-banner {
  margin-top:1.25rem; padding:1rem 1.25rem; border-radius:10px;
  background:rgba(220,60,60,0.1); border:1px solid rgba(220,90,90,0.4);
  color:#fff; display:flex; flex-wrap:wrap; align-items:center; gap:0.9rem;
}
.quote-emergency-banner[hidden] { display:none !important; }
.quote-emergency-banner .btn { flex-shrink:0; }

.quote-photo-list { list-style:none; padding:0; margin:0.75rem 0 0; display:flex; flex-wrap:wrap; gap:0.6rem; }
.quote-photo-list li {
  display:flex; align-items:center; gap:0.5rem; background:rgba(255,255,255,0.06);
  border:1px solid var(--border-strong); border-radius:8px; padding:0.4rem 0.6rem; font-size:0.82rem; color:var(--text-secondary);
}
.quote-photo-list button {
  background:none; border:none; color:#f87171; cursor:pointer; font-weight:700; font-size:1rem; line-height:1; padding:0;
}
.quote-photo-status { font-size:0.82rem; color:var(--text-muted); margin:0.5rem 0 0; min-height:1.1rem; }

.quote-wizard-nav { display:flex; justify-content:space-between; gap:0.75rem; margin-top:0.5rem; }
.quote-wizard-nav .quote-next,
.quote-wizard-nav .quote-submit { margin-left:auto; }
.quote-wizard-card .form-note { font-size:0.82rem; color:#9ca3af; margin-top:0.75rem; }

/* ── CTA BANNER ── */
.cta-banner {
  position:relative; overflow:hidden;
  background:linear-gradient(135deg, #111314 0%, #1e2124 50%, #111314 100%) !important;
  border-top:1px solid rgba(200,205,212,0.2) !important;
  border-bottom:1px solid rgba(200,205,212,0.2) !important;
  padding:2.4rem 0;
}
.cta-banner h2, .cta-banner p { color:#ffffff !important; }
.cta-banner-inner { position:relative; z-index:1; display:flex; align-items:center; justify-content:space-between; gap:1rem; flex-wrap:wrap; }

/* ── STRUCTURAL HEX TEXTURE (explicit opt-in) ──
   Axis's structural signature: a fine aluminium mesh — the hex-grid.svg
   tile at its own native ~52x90px scale (no upscaling), so it reads as
   architectural mesh rather than honeycomb. Deliberately explicit
   opt-in, not a default-on-black-background behaviour: .hex-texture is
   hand-applied, one section at a time, to markup that has been
   individually judged to be an intentional dark structural surface —
   never inferred from "this element happens to have a black
   background." A generic .section-dark/.section-light/.section
   element carries NO hex unless it also carries .hex-texture; a new
   section added later gets hex only if someone deliberately decides
   it should, which is the point — it removes the failure mode where a
   section is one missed exclusion away from getting the texture by
   accident (a real bug this replaced: the homepage's own quote form
   briefly inherited hex under an earlier "default on, opt out" version
   of this rule). Applied to: CTA banners, inner-hero identity bands,
   and the specific content sections in build_site.py individually
   marked hex-texture (decision grids, service/area/guide content
   blocks, testimonials, area-pill lists) — never to photography, forms
   (quote wizard, contact, all lead-gen sections), or dense/busy content
   (FAQ accordions) — those simply never receive the class. NEVER
   placed over photography — see .hero for why the hero's own hex layer
   was retired instead of being tucked behind the photo. At most one
   hex layer per section; never stacked, never full-viewport. Opacity
   stays low enough that the breathing should barely register as
   motion, not a visible pulse. See PHASE_E4 doc for why this replaces
   the old full-viewport canvas animation from PR #8. */
.hex-texture {
  position:relative; overflow:hidden;
}
.hex-texture::before {
  content:''; position:absolute; inset:0; z-index:0; pointer-events:none;
  background-image:url('/assets/images/hex-grid.svg');
  background-repeat:repeat; background-size:52px 90px;
  opacity:0.02;
  animation:hex-breathe 20s ease-in-out infinite;
}
.hex-texture > * {
  position:relative; z-index:1;
}
@keyframes hex-breathe {
  0%, 100% { opacity:0.02; }
  50% { opacity:0.05; }
}
@media (max-width:768px) {
  .hex-texture::before {
    animation:none; opacity:0.02;
  }
}
@media (prefers-reduced-motion:reduce) {
  .hex-texture::before {
    animation:none !important; opacity:0.02;
  }
}

/* ── INNER PAGES ── */
.inner-hero { background:#0a0a0a !important; padding:8rem 0 3rem; }
.inner-hero h1 { margin-bottom:0.6rem; color:#ffffff; }
.breadcrumbs { font-size:0.92rem; color:#9ca3af; margin-bottom:1rem; }
.breadcrumbs a { color:#d1d5db; text-decoration:none; }
.two-col { display:grid; grid-template-columns:1fr 1fr; gap:1.5rem; }
.contact-card { padding:1.1rem; }

/* ── FOOTER ── */
.site-footer {
  background:rgba(255,255,255,0.03) !important;
  border-top:1px solid rgba(255,255,255,0.08) !important;
  color:#9ca3af; padding-top:3rem;
}
.map-embed { position:relative; width:100%; max-width:900px; aspect-ratio:16/9; border:1px solid rgba(255,255,255,0.12); border-radius:8px; overflow:hidden; background:#111; }
.map-placeholder { position:absolute; inset:0; margin:0; display:flex; align-items:center; justify-content:center; text-align:center; padding:1rem; color:#d1d5db; }
.map-embed iframe { position:absolute; inset:0; width:100%; height:100%; border:0; }
.map-link { margin-top:0.6rem; }
.guide-more-heading { font-size:1.1rem; margin:2rem 0 0.8rem; }
.guide-more-list { list-style:none; padding:0; margin:0 0 1.5rem; display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:0.5rem 1.5rem; }
.guide-more-list a { color:#d1d5db; text-decoration:underline; text-underline-offset:3px; }
.guide-more-list a:hover { color:var(--accent); }
.site-footer .footer-heading { color:#fff; font-family:'Poppins','Poppins Fallback',sans-serif; font-weight:700; font-size:1.1rem; line-height:1.2; letter-spacing:-0.01em; margin:0 0 0.8rem; }
.footer-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:1.2rem; }
.site-footer ul { list-style:none; padding:0; margin:0; }
.site-footer li { margin-bottom:0.35rem; }
.site-footer a { color:#d1d5db; text-decoration:none; transition:color 0.2s; }
.site-footer a:hover { color:var(--accent); }
.footer-social-links { display:flex; gap:0.5rem; }
.footer-social-link {
  width:36px; height:36px; background:rgba(255,255,255,0.07);
  border:1px solid rgba(255,255,255,0.12); border-radius:50%;
  display:flex; align-items:center; justify-content:center;
  transition:background 0.2s, border-color 0.2s;
}
.footer-social-link:hover {
  background:rgba(200,205,212,0.15); border-color:rgba(255,255,255,0.28);
}
.footer-social-link svg {
  width:18px; height:18px; fill:#d1d5db; transition:fill 0.2s ease;
}
.footer-social-link:hover svg { fill:#c8cdd4; }
.footer-bottom {
  text-align:center; padding:1.2rem 0 2rem;
  border-top:1px solid rgba(255,255,255,0.06); margin-top:2rem;
}
.footer-bottom p { color:#9ca3af; margin-bottom:0.65rem; }
.footer-legal-links { display:flex; justify-content:center; gap:1rem; flex-wrap:wrap; }
.agency-credit { margin-top:1rem; }
.agency-credit-link {
  display:inline-flex; align-items:center; gap:0.5rem;
  color:#9ca3af; font-size:0.8rem; text-decoration:none;
}
.agency-credit-link:hover { color:#9ca3af; }
.agency-logo-box { display:inline-flex; width:20px; height:20px; flex-shrink:0; }
.text-button {
  border:none; background:none; color:#d1d5db;
  text-decoration:underline; cursor:pointer; font:inherit;
}

/* ── DOMAIN MOVE BANNER ── */
.domain-move-banner {
  background:rgba(255,255,255,0.05);
  border-bottom:1px solid rgba(255,255,255,0.1);
  color:#d1d5db; text-align:center;
  padding:0.75rem 1rem; font-weight:600;
}
.domain-move-banner a { color:#c8cdd4; text-decoration:underline; }

/* ── 404 ── */
.not-found-wrap {
  min-height:100vh; display:grid; place-content:center;
  gap:0.8rem; text-align:center; padding:2rem;
  background:#000000;
}

/* ── CONNECT / SOCIAL SECTION ── */
.connect-section {
  background:#000000; padding:5rem 2rem; text-align:center;
  border-top:1px solid rgba(255,255,255,0.07);
}
.connect-inner { max-width:800px; margin:0 auto; }
.connect-section h2 {
  font-family:'Poppins','Poppins Fallback',sans-serif;
  font-size:clamp(1.8rem,3vw,2.4rem);
  font-weight:700; color:#ffffff; margin:0 0 1rem;
}
.connect-section p { color:#9ca3af; font-size:1rem; margin:0 0 2.5rem; }
.social-links { display:flex; justify-content:center; gap:1.5rem; flex-wrap:wrap; }
.social-card {
  display:flex; flex-direction:column; align-items:center; gap:0.5rem;
  padding:2rem 2.5rem; min-width:160px; text-decoration:none;
}
.social-card svg { width:36px; height:36px; fill:#ffffff; transition:transform 0.2s ease; }
.social-card:hover svg { transform: scale(1.1); }
.social-card span { color:#ffffff; font-family:'Poppins','Poppins Fallback',sans-serif; font-weight:600; font-size:1rem; }
.social-card small { color:#9ca3af; font-size:0.78rem; }

/* ── COOKIE BAR ──
   Kept deliberately compact — this is a legal/consent control, not a
   promotional banner, so it should read and be dismissed quickly rather
   than occupying a large band of the viewport. All three controls (accept,
   reject, manage) and their accessible sizing are preserved unchanged;
   only the bar's own padding/gaps and button density were tightened. */
.cookie-bar {
  display:none; position:fixed; bottom:0; left:0; right:0; z-index:99999;
  background:var(--surface); border-top:2px solid var(--border-strong);
  padding:var(--space-3) var(--space-6); flex-wrap:wrap;
  align-items:center; justify-content:space-between; gap:var(--space-3);
}
.cookie-bar p { color:var(--text-secondary); font-size:var(--text-sm); max-width:600px; margin:0; line-height:1.4; }
.cookie-bar p strong { color:#fff; }
.cookie-bar p a { color:var(--silver); text-decoration:underline; }
.cookie-bar-actions { display:flex; flex-wrap:wrap; gap:var(--space-2); align-items:center; }
.cookie-bar-actions .btn { padding:0.5rem 1rem; font-size:var(--text-sm); }
.cookie-bar-actions .btn-manage {
  background:none; border:none; color:var(--text-muted);
  font-size:var(--text-sm); cursor:pointer; text-decoration:underline; padding:0.5rem 0;
}
.cookie-prefs-panel {
  position:fixed; bottom:80px; left:0; right:0; z-index:99998;
  background:var(--surface); border-top:1px solid var(--border-strong);
  padding:var(--space-6) var(--space-8); font-size:var(--text-sm); color:var(--text-secondary);
}
.cookie-prefs-panel .cookie-prefs-title { color:#fff; font-weight:600; margin:0 0 var(--space-4); }
.cookie-prefs-panel .cookie-prefs-row {
  display:flex; justify-content:space-between; align-items:center;
  padding:var(--space-2) 0; border-bottom:1px solid var(--border);
}
.cookie-prefs-panel .cookie-prefs-row:last-of-type { border-bottom:none; }
.cookie-prefs-panel .btn-save-prefs {
  margin-top:var(--space-4); background:linear-gradient(135deg,#e8eaed,#c8cdd4);
  color:#000; border:none; border-radius:9999px; padding:0.5rem 1.5rem;
  font-weight:700; cursor:pointer;
}
@media (max-width:768px) {
  .cookie-bar { padding:var(--space-3); gap:var(--space-2); }
  .cookie-bar p { font-size:var(--text-xs); line-height:1.35; }
  .cookie-bar-actions { display:grid; grid-template-columns:1fr 1fr; gap:var(--space-2); width:100%; }
  .cookie-bar-actions .btn { padding:0.5rem 0.5rem; text-align:center; justify-content:center; }
  .cookie-bar-actions .btn-manage { grid-column:1 / -1; padding:0; font-size:var(--text-xs); text-align:center; }
}

/* ── DECISION CARDS ──
   Explicit per-breakpoint composition, not organic reflow — a card's
   width is a defined FRACTION of the row (100%, 33.333%, 20%), so a
   full row always sums to exactly 100% and sits flush with the
   container edges (matching every other section on the page), and
   only a genuinely incomplete trailing row is narrower than 100% and
   gets centred by justify-content:center. This is deliberately
   designed for the 5-card homepage instance:
     mobile  (≤768px):        1 column
     tablet  (769–1024px):    3 columns  → 5 cards = 3 + 2, centred
     desktop (≥1025px):       5 columns  → 5 cards = one full row
   Other pages reuse .decision-grid with 3/4/6 cards; the same
   percentage system still applies (a full row always reaches the
   container edges; a short last row centres instead of sticking
   left) even though the exact column counts above were tuned for 5. */
.decision-section { padding-bottom:3rem; }
.decision-grid {
  display:flex; flex-wrap:wrap; justify-content:center;
  gap:1.25rem; margin-top:1.5rem;
}
.decision-card {
  /* Background/border/hover come from the shared card system above —
     this supplies layout (and, below, this component's explicit
     per-breakpoint composition) only. */
  flex:0 0 100%;
  padding:1.75rem 1.25rem 1.5rem;
  text-decoration:none; color:#ffffff;
  display:flex; flex-direction:column; gap:0.5rem;
}
@media (min-width:769px) {
  .decision-card { flex-basis:calc(33.333% - 0.834rem); }
}
@media (min-width:1025px) {
  .decision-card { flex-basis:calc(20% - 1rem); }
}
.decision-card-urgent {
  border-color:rgba(255,100,100,0.35) !important;
  border-top-color:rgba(255,120,120,0.6) !important;
  background:rgba(255,50,50,0.06) !important;
}
.decision-card-urgent:hover { border-color:rgba(255,120,120,0.55) !important; }
/* "Not Sure" is a deliberately different job (an open catch-all, not
   a category) — a subtly distinct treatment so its position in the
   layout (whatever row it lands on) reads as intentional rather than
   "the leftover card". Styling only; copy is unchanged in this PR. */
.decision-card-open {
  border-style:dashed !important;
  border-color:rgba(255,255,255,0.24) !important;
  background:rgba(255,255,255,0.02) !important;
}
.decision-card-open:hover { border-color:rgba(255,255,255,0.4) !important; }
.decision-icon { width:44px; height:44px; color:#c8cdd4; margin-bottom:0.25rem; }
.decision-icon svg { width:100%; height:100%; }
.decision-card h3 { font-size:1.1rem; margin:0; color:#ffffff; }
.decision-card p { font-size:0.9rem; color:#9ca3af; margin:0; }
.decision-link { font-size:0.85rem; font-weight:600; color:#c8cdd4; margin-top:auto; padding-top:0.5rem; }

/* ── PROCESS STEPS ── */
.process-steps {
  list-style:none; padding:0; margin:0;
  display:flex; flex-direction:column; gap:1.5rem;
}
.process-step { display:flex; gap:1.25rem; align-items:flex-start; }
.process-num {
  flex-shrink:0; width:2.5rem; height:2.5rem;
  background:linear-gradient(135deg,#e8eaed,#9ba3ab);
  color:#000; font-family:'Poppins','Poppins Fallback',sans-serif;
  font-weight:700; font-size:1rem; border-radius:50%;
  display:flex; align-items:center; justify-content:center;
}
.process-step h3 { font-size:1.05rem; margin-bottom:0.25rem; color:#ffffff; }
.process-step p { color:#9ca3af; font-size:0.95rem; margin:0; }

/* ── USP EVIDENCE LIST ── */
.usp-evidence { list-style:none; padding:0; }
.usp-evidence li { margin-bottom:1rem; }
.usp-evidence strong { display:block; font-weight:700; margin-bottom:0.15rem; color:#ffffff; }
.usp-evidence span { font-size:0.92rem; color:#9ca3af; }

/* ── PRICING / DIRECT ANSWER ── */
.pricing-factors { color:#d1d5db; }
.pricing-factors li { margin-bottom:0.35rem; }
.direct-answer {
  font-size:1.05rem; font-weight:600; color:#ffffff;
  background:rgba(255,255,255,0.05);
  border-left:4px solid #c8cdd4;
  padding:0.75rem 1rem; border-radius:0 0.5rem 0.5rem 0;
  margin-bottom:1.25rem;
}

/* ── SCROLL REVEAL ── */
.reveal-up,.reveal-left,.reveal-right {
  opacity:0; transition:opacity 0.6s ease, transform 0.6s ease;
}
.reveal-up    { transform:translateY(30px); }
.reveal-left  { transform:translateX(-40px); }
.reveal-right { transform:translateX(40px); }
.reveal-up.is-visible,
.reveal-left.is-visible,
.reveal-right.is-visible { opacity:1; transform:none; }

/* ── MOBILE STICKY CTA BAR ── */
.site-cta-bar { display:none; }
@media (max-width:768px) {
  .site-cta-bar {
    display:flex; position:fixed; bottom:0; left:0; right:0; z-index:9999; height:56px;
    padding-bottom:env(safe-area-inset-bottom); box-sizing:content-box;
    background:var(--surface-3); border-top:2px solid var(--border-strong);
    box-shadow:0 -2px 10px rgba(0,0,0,0.4);
  }
  .site-cta-bar a {
    flex:1; display:flex; align-items:center; justify-content:center; gap:0.35rem;
    font-weight:700; font-size:0.95rem; text-decoration:none; color:#fff;
    border-right:1px solid var(--border);
  }
  .site-cta-bar a:last-child { border-right:none; }
  .site-cta-bar .site-cta-call { background:linear-gradient(135deg,#e8eaed,#c8cdd4); color:#000; }
  .site-cta-bar .site-cta-quote { background:#151515; color:#fff; }
  .site-cta-bar svg { margin:0; }
  body:has(.site-cta-bar) { padding-bottom:calc(56px + env(safe-area-inset-bottom)); }
  /* Cookie banner sits above the sticky Call/WhatsApp/Quote bar, not over it. */
  body:has(.site-cta-bar) .cookie-bar { bottom:calc(56px + env(safe-area-inset-bottom) + 2px); }
}
.mobile-cta-bar {
  display:none; position:fixed; bottom:0; left:0; right:0;
  z-index:9999; background:var(--surface-3); padding:0;
  padding-bottom:env(safe-area-inset-bottom);
  border-top:2px solid var(--border-strong);
  height:56px; box-shadow:0 -2px 10px rgba(0,0,0,0.4);
}
.mobile-cta-bar .cta-buttons { display:flex; height:100%; }
.mobile-cta-bar .btn-call,
.mobile-cta-bar .btn-quote {
  flex:1; display:flex; align-items:center; justify-content:center;
  gap:0.5rem; font-size:16px; font-weight:700;
  text-decoration:none; transition:background 0.2s ease;
}
/* Call keeps a distinct (desaturated, on-brand-darkened) green — a
   deliberate functional exception, not a decorative one: call vs. quote
   need to read as two different actions at a glance on the one sticky
   bar every mobile visitor sees on every page. */
.mobile-cta-bar .btn-call { background:#2f6b46; color:#ffffff; border-right:1px solid var(--border); }
.mobile-cta-bar .btn-quote { background:var(--silver); color:#000000; }
.mobile-cta-bar svg { width:18px; height:18px; }
@media (max-width:768px) { .mobile-cta-bar { display:flex; } }

/* ── RESPONSIVE ── */
@media (max-width:1024px) {
  .split-grid,.two-col { grid-template-columns:1fr; }
  /* .decision-grid is not a CSS Grid any more (see the deliberate
     flex-based composition system above, with its own min-width media
     queries) — no grid-template-columns override belongs here. */
  .projects-feature-grid { grid-template-columns:1fr; }
  .projects-feature-secondary { flex-direction:row; }
  .projects-feature-secondary .project-item { flex:1; }
}
@media (max-width:640px) {
  .projects-grid { grid-template-columns:1fr; }
  .projects-feature-secondary { flex-direction:column; }
}
/* Tablet / small laptop: keep the phone number and quote button on one line. */
.nav-phone-desktop, .site-nav .cta-pill { white-space:nowrap; }
@media (min-width:769px) and (max-width:1100px) {
  .site-nav { gap:0.85rem; }
  .site-nav .cta-pill { padding:0.6rem 1rem; font-size:0.9rem; }
  .nav-phone-desktop { font-size:0.88rem; }
  .nav-wrap { gap:0.6rem; }
}
@media (max-width:768px) {
  .menu-toggle { display:inline-flex; }
  .nav-phone-mobile { display:inline-flex; align-items:center; }
  .nav-phone-desktop { display:none; }
  .site-nav {
    /* Deliberately not "inset:0 0 0 30%": .site-header has a
       backdrop-filter, which creates a new containing block for
       position:fixed descendants — bottom:0 would then resolve against
       the ~90px header instead of the viewport, leaving the drawer only
       as tall as the header. Explicit vh sizing sidesteps that (vh units
       are always viewport-relative regardless of containing block). */
    position:fixed; top:0; right:0; left:30%;
    height:100vh; height:100dvh; overflow-y:auto;
    background:var(--surface); border-left:1px solid var(--border-strong);
    padding:6rem var(--space-6) var(--space-6); display:flex;
    flex-direction:column; align-items:stretch; gap:0;
    transform:translateX(100%); transition:transform 0.3s ease;
  }
  .site-nav.open { transform:translateX(0); }
  .site-nav a:not(.cta-pill) {
    width:100%; padding:var(--space-4) 0;
    border-bottom:1px solid var(--border); font-size:var(--text-lg);
  }
  .site-nav a:not(.cta-pill)::after { display:none; }
  .site-nav .cta-pill, .site-nav .nav-phone-desktop { margin-top:var(--space-6); }
  /* Dropdowns become accordions inside the drawer. */
  .nav-home-mobile { display:block !important; }
  .nav-item { flex-wrap:wrap; justify-content:space-between; border-bottom:1px solid var(--border); }
  .site-nav .nav-item > a.nav-parent { width:auto; flex:1; border-bottom:0; }
  .nav-sub-toggle { width:44px; height:44px; }
  .nav-sub, .nav-sub-services, .nav-sub-areas, .nav-sub-about {
    position:static; display:none; width:100%; min-width:0; opacity:1; visibility:visible; transform:none;
    background:transparent; border:0; box-shadow:none; padding:0 0 0.75rem 0.75rem;
  }
  .nav-sub::before { display:none; }
  .nav-item.open > .nav-sub { display:block; }
  .nav-sub-services.nav-sub { grid-template-columns:1fr; }
  .nav-sub-group + .nav-sub-group { border-left:0; padding-left:0; }
  .nav-sub a:not(.cta-pill) { width:100%; font-size:var(--text-base); padding:0.55rem 0; border-bottom:0; white-space:normal; }
  .nav-sub-cols { columns:1; }
  .nav-sub-heading { margin:0; padding:0; border-bottom:1px solid var(--border); font-size:0.8rem; }
  .nav-sub-group:first-child .nav-sub-heading { margin-top:0.2rem; }
  .nav-group-toggle { display:flex; align-items:center; justify-content:space-between; min-height:44px; pointer-events:auto; cursor:pointer; }
  .nav-group-toggle svg { display:block; transition:transform 0.2s ease; }
  .nav-sub-group.open .nav-group-toggle svg { transform:rotate(180deg); }
  .nav-groups-js .nav-sub-group > ul { display:none; padding:0.2rem 0 0.5rem 0.5rem; }
  .nav-groups-js .nav-sub-group.open > ul { display:block; }
  /* leave room under the drawer content for the sticky Call/WhatsApp/Quote bar */
  .site-nav { padding-bottom:calc(var(--space-6) + 84px); }
  /* Three in-flow children (logo, phone, toggle) — .site-nav is fixed and
     out of flow — so three columns; with only two the toggle wrapped onto
     a second row and nearly doubled the header height. */
  .nav-wrap { grid-template-columns:auto 1fr auto; min-height:72px; gap:0.75rem; }
  .nav-phone-mobile { justify-self:end; font-size:0.95rem; }
  .logo-circle-nav { width:52px; height:52px; }
  .logo-circle-nav img { width:52px; height:52px; }
  .footer-grid { grid-template-columns:1fr; }
  .hero-media { top:0 !important; height:100% !important; transform:none !important; }
}
@media (max-width:480px) {
  .social-card { width:100%; min-width:unset; }
}
@media (max-width:375px) {
  .container { width:calc(100% - 1rem); }
  .hero h1 { font-size:2.2rem; }
}
@media (max-width:320px) { .hero h1 { font-size:2rem; } }
@media (min-width:1440px) { .container { width:min(1280px,calc(100% - 3rem)); } }
@media (prefers-reduced-motion:reduce) {
  .reveal-up,.reveal-left,.reveal-right {
    opacity:1 !important; transform:none !important; transition:none !important;
  }
  *, *::before, *::after { animation:none !important; transition-duration:0.01ms !important; }
  #mouse-glow { display:none !important; }
}
"""
    write("assets/css/style.css", rcssmin.cssmin(css) if rcssmin else css)


def generate_js() -> None:
    js = """
(() => {
  const CONTACT_EMAIL = 'axis-scaffolding@outlook.com';
  const header = document.getElementById('site-header');
  const menuToggle = document.getElementById('menu-toggle');
  const siteMenu = document.getElementById('site-menu');
  const setHeaderState = () => {
    if (!header) return;
    header.classList.toggle('scrolled', window.scrollY > 12);
  };
  const currentHost = window.location.hostname.toLowerCase();
  if (currentHost === 'axisscaffolding.co.uk' || currentHost === 'www.axisscaffolding.co.uk') {
    const nextUrl = `https://www.axisscaffoldingessex.co.uk${window.location.pathname}${window.location.search}${window.location.hash}`;
    const moveBanner = document.getElementById('domain-move-banner');
    const canonicalTag = document.querySelector('link[rel="canonical"]');
    if (canonicalTag) canonicalTag.setAttribute('href', nextUrl);
    if (moveBanner) moveBanner.hidden = false;
    window.setTimeout(() => {
      window.location.replace(nextUrl);
    }, 2200);
  }
  window.requestAnimationFrame(setHeaderState);
  window.addEventListener('scroll', setHeaderState, { passive: true });

  // ── HERO PARALLAX ──
  // Cinematic and restrained by design: over a 500px scroll the hero photo
  // lags the page by ~100px (0.2 of the scroll delta). Transform-only,
  // rAF-batched, desktop-pointer-only. Photo-only — no hex layer here,
  // see .hex-texture in generate_css() for the structural signature.
  (function heroParallax() {
    const hero = document.querySelector('.hero');
    const heroMedia = hero && hero.querySelector('.hero-media');
    if (!hero || !heroMedia) return;

    const HERO_RATIO = 0.2;
    const canAnimate = () =>
      window.matchMedia('(min-width: 769px)').matches &&
      window.matchMedia('(hover: hover)').matches &&
      !window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    let active = false;
    let ticking = false;

    function reset() {
      heroMedia.style.removeProperty('--hero-parallax-y');
    }

    function update() {
      ticking = false;
      const rect = hero.getBoundingClientRect();
      if (rect.bottom < 0 || rect.top > window.innerHeight) return;
      const scrolled = Math.max(0, -rect.top);
      heroMedia.style.setProperty('--hero-parallax-y', (scrolled * HERO_RATIO) + 'px');
    }

    function onScroll() {
      if (!active || ticking) return;
      ticking = true;
      requestAnimationFrame(update);
    }

    function sync() {
      const should = canAnimate();
      if (should === active) return;
      active = should;
      if (active) {
        update();
      } else {
        reset();
      }
    }

    sync();
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', sync, { passive: true });
  })();

  // ── SPLIT-IMAGE PARALLAX ──
  // Same guarded pattern as the hero, applied to the one other homepage
  // section that pairs large text with a single photo. Ratio is
  // deliberately much smaller than the hero's (0.06 vs 0.2) so it reads as
  // barely-there depth, not a second hero effect.
  (function splitParallax() {
    const images = document.querySelectorAll('.parallax-split .parallax-image');
    if (!images.length) return;

    const RATIO = 0.06;
    const canAnimate = () =>
      window.matchMedia('(min-width: 769px)').matches &&
      window.matchMedia('(hover: hover)').matches &&
      !window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    let active = false;
    let ticking = false;

    function reset() {
      images.forEach((img) => img.style.removeProperty('--split-parallax-y'));
    }

    function update() {
      ticking = false;
      images.forEach((img) => {
        const section = img.closest('.parallax-split');
        const rect = section.getBoundingClientRect();
        if (rect.bottom < 0 || rect.top > window.innerHeight) return;
        const scrolled = -rect.top;
        img.style.setProperty('--split-parallax-y', (scrolled * RATIO) + 'px');
      });
    }

    function onScroll() {
      if (!active || ticking) return;
      ticking = true;
      requestAnimationFrame(update);
    }

    function sync() {
      const should = canAnimate();
      if (should === active) return;
      active = should;
      if (active) {
        update();
      } else {
        reset();
      }
    }

    sync();
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', sync, { passive: true });
  })();
  // Dropdown menus: chevron buttons toggle their panel; Escape and outside clicks close.
  const navItems = Array.from(document.querySelectorAll('.nav-item.has-sub'));
  const closeNavItems = (except) => {
    navItems.forEach((item) => {
      if (item === except) return;
      item.classList.remove('open');
      const t = item.querySelector('.nav-sub-toggle');
      if (t) t.setAttribute('aria-expanded', 'false');
    });
  };
  navItems.forEach((item) => {
    const toggle = item.querySelector('.nav-sub-toggle');
    if (!toggle) return;
    toggle.addEventListener('click', (event) => {
      event.stopPropagation();
      const open = item.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (open) closeNavItems(item);
    });
  });
  document.addEventListener('click', (event) => {
    if (!event.target.closest('.nav-item.has-sub')) closeNavItems(null);
  });
  document.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape') return;
    const openItem = navItems.find((item) => item.classList.contains('open') || item.matches(':hover, :focus-within'));
    closeNavItems(null);
    if (openItem) {
      openItem.classList.add('nav-suppress');
      const t = openItem.querySelector('.nav-sub-toggle');
      if (t) { t.setAttribute('aria-expanded', 'false'); t.focus(); }
    }
  });
  navItems.forEach((item) => {
    ['pointerenter', 'focusin'].forEach((evt) => item.addEventListener(evt, (e) => {
      // Re-arm hover/focus opening once the visitor moves in again (but not for the
      // focus that Escape itself returns to the chevron).
      if (evt === 'focusin' && e.target.classList.contains('nav-sub-toggle')) return;
      item.classList.remove('nav-suppress');
    }));
    const toggle = item.querySelector('.nav-sub-toggle');
    if (toggle) toggle.addEventListener('click', () => item.classList.remove('nav-suppress'));
  });
  // Mobile drawer: each Services group becomes its own collapsible sub-section.
  const groupToggles = Array.from(document.querySelectorAll('.nav-group-toggle'));
  if (groupToggles.length) {
    const mqMobile = window.matchMedia('(max-width:768px)');
    const syncGroups = () => {
      groupToggles.forEach((b) => {
        const g = b.closest('.nav-sub-group');
        if (mqMobile.matches) {
          b.removeAttribute('tabindex');
          b.setAttribute('aria-expanded', g.classList.contains('open') ? 'true' : 'false');
        } else {
          b.setAttribute('tabindex', '-1');
          b.removeAttribute('aria-expanded');
          g.classList.remove('open');
        }
      });
    };
    const menuEl = document.getElementById('site-menu');
    if (menuEl) menuEl.classList.add('nav-groups-js');
    groupToggles.forEach((b) => b.addEventListener('click', () => {
      if (!mqMobile.matches) return;
      const g = b.closest('.nav-sub-group');
      const open = g.classList.toggle('open');
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
    }));
    mqMobile.addEventListener('change', syncGroups);
    syncGroups();
  }
  if (menuToggle && siteMenu) {
    menuToggle.addEventListener('click', () => {
      const open = siteMenu.classList.toggle('open');
      menuToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  document.querySelectorAll('.faq-question').forEach((button) => {
    button.addEventListener('click', () => {
      document.querySelectorAll('.faq-question').forEach((item) => {
        const panel = document.getElementById(item.getAttribute('aria-controls'));
        const open = item === button && item.getAttribute('aria-expanded') !== 'true';
        item.setAttribute('aria-expanded', open ? 'true' : 'false');
        if (panel) panel.style.display = open ? 'block' : 'none';
      });
    });
  });

  const projectFilters = document.querySelector('.project-filters');
  if (projectFilters) {
    // Scoped to the grid, not project-item-featured — a page's single
    // editorial "featured" card (outside .projects-grid) stays visible
    // regardless of the active filter; it's a fixed editorial choice,
    // not part of the filterable set.
    const items = document.querySelectorAll('.projects-grid .project-item');
    projectFilters.addEventListener('click', (event) => {
      const btn = event.target.closest('.project-filter-btn');
      if (!btn) return;
      projectFilters.querySelectorAll('.project-filter-btn').forEach((b) => {
        b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
      });
      const filter = btn.dataset.filter;
      items.forEach((item) => {
        item.hidden = filter !== 'all' && item.dataset.category !== filter;
      });
    });
  }

  (function projectLightbox() {
    const lightbox = document.getElementById('project-lightbox');
    if (!lightbox) return;
    const imgEl = lightbox.querySelector('.project-lightbox-img');
    const labelEl = lightbox.querySelector('.project-lightbox-label');
    const metaEl = lightbox.querySelector('.project-lightbox-meta');
    const descEl = lightbox.querySelector('.project-lightbox-desc');
    const prevBtn = lightbox.querySelector('.project-lightbox-prev');
    const nextBtn = lightbox.querySelector('.project-lightbox-next');
    const closeBtn = lightbox.querySelector('.project-lightbox-close');
    const triggers = document.querySelectorAll('.project-item-media');
    if (!triggers.length) return;

    let items = [];
    let idx = 0;
    let lastFocused = null;

    function visibleItems() {
      return Array.from(document.querySelectorAll('.project-item')).filter((el) => !el.hidden);
    }

    function preload(item) {
      if (!item) return;
      const srcImg = item.querySelector('img');
      if (!srcImg) return;
      const pre = new Image();
      pre.src = srcImg.currentSrc || srcImg.src;
    }

    function render() {
      const item = items[idx];
      if (!item) return;
      const srcImg = item.querySelector('img');
      imgEl.src = srcImg.currentSrc || srcImg.src;
      imgEl.alt = srcImg.alt;
      labelEl.textContent = item.dataset.label || '';
      metaEl.textContent = item.dataset.location ? (item.dataset.location + ' · Essex') : '';
      descEl.textContent = item.dataset.desc || '';
      const multiple = items.length > 1;
      prevBtn.hidden = !multiple;
      nextBtn.hidden = !multiple;
      // Lazy-load neighbours only — not all 14 photos up front.
      preload(items[(idx - 1 + items.length) % items.length]);
      preload(items[(idx + 1) % items.length]);
    }

    function open(item) {
      items = visibleItems();
      idx = items.indexOf(item);
      if (idx === -1) idx = 0;
      lastFocused = document.activeElement;
      lightbox.hidden = false;
      document.body.classList.add('lightbox-open');
      render();
      closeBtn.focus();
      document.addEventListener('keydown', onKeydown);
    }

    function close() {
      lightbox.hidden = true;
      document.body.classList.remove('lightbox-open');
      document.removeEventListener('keydown', onKeydown);
      if (lastFocused && typeof lastFocused.focus === 'function') lastFocused.focus();
    }

    function show(delta) {
      if (items.length < 2) return;
      idx = (idx + delta + items.length) % items.length;
      render();
    }

    function onKeydown(event) {
      if (event.key === 'Escape') {
        close();
      } else if (event.key === 'ArrowRight') {
        show(1);
      } else if (event.key === 'ArrowLeft') {
        show(-1);
      } else if (event.key === 'Tab') {
        const focusable = Array.from(lightbox.querySelectorAll('button')).filter((b) => !b.hidden);
        const first = focusable[0];
        const last = focusable[focusable.length - 1];
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first.focus();
        }
      }
    }

    triggers.forEach((btn) => {
      btn.addEventListener('click', () => open(btn.closest('.project-item')));
    });
    closeBtn.addEventListener('click', close);
    prevBtn.addEventListener('click', () => show(-1));
    nextBtn.addEventListener('click', () => show(1));
    lightbox.addEventListener('click', (event) => {
      if (event.target === lightbox) close();
    });

    let touchStartX = null;
    lightbox.addEventListener('touchstart', (event) => {
      touchStartX = event.changedTouches[0].clientX;
    }, { passive: true });
    lightbox.addEventListener('touchend', (event) => {
      if (touchStartX === null) return;
      const dx = event.changedTouches[0].clientX - touchStartX;
      if (Math.abs(dx) > 40) show(dx > 0 ? -1 : 1);
      touchStartX = null;
    }, { passive: true });
  })();

  const track = document.getElementById('testimonial-track');
  const carousel = document.getElementById('testimonial-carousel');
  let idx = 0;
  let timer = null;
  const slideCount = () => (track ? track.children.length : 0);
  const goTo = (i) => {
    const n = slideCount();
    if (!n) return;
    idx = (i + n) % n;
    track.style.transform = `translateX(-${idx * 100}%)`;
  };
  const start = () => {
    if (!track || slideCount() <= 1 || timer) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    timer = window.setInterval(() => goTo(idx + 1), 7000);
  };
  const stop = () => {
    if (timer) clearInterval(timer);
    timer = null;
  };
  if (carousel) {
    carousel.addEventListener('mouseenter', stop);
    carousel.addEventListener('mouseleave', start);
    carousel.addEventListener('focusin', stop);
  }
  const prevBtn = document.getElementById('testimonial-prev');
  const nextBtn2 = document.getElementById('testimonial-next');
  if (prevBtn) prevBtn.addEventListener('click', () => { stop(); goTo(idx - 1); });
  if (nextBtn2) nextBtn2.addEventListener('click', () => { stop(); goTo(idx + 1); });
  if (track) {
    let tx = null;
    track.addEventListener('touchstart', (e) => { tx = e.changedTouches[0].clientX; stop(); }, { passive: true });
    track.addEventListener('touchend', (e) => {
      if (tx === null) return;
      const dx = e.changedTouches[0].clientX - tx;
      if (Math.abs(dx) > 40) goTo(idx + (dx < 0 ? 1 : -1));
      tx = null;
    }, { passive: true });
  }
  start();

  // ── GOOGLE TAG (Consent Mode v2: loads always, storage denied until consent) ──
  const CATEGORIES_KEY = 'axis_cookie_categories';
  function loadGA4() {
    if (!window.AXIS_GA4_ID || window.__axisGA4Loaded) return;
    window.__axisGA4Loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function() { window.dataLayer.push(arguments); };
    // Consent Mode v2: everything denied until the visitor opts in.
    window.gtag('consent', 'default', {
      analytics_storage: 'denied',
      ad_storage: 'denied',
      ad_user_data: 'denied',
      ad_personalization: 'denied',
      wait_for_update: 500,
    });
    var s = document.createElement('script');
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + window.AXIS_GA4_ID;
    s.async = true;
    document.head.appendChild(s);
    window.gtag('js', new Date());
    [window.AXIS_GA4_ID].concat(window.AXIS_GA4_EXTRA_IDS || []).forEach(function(id) {
      window.gtag('config', id, { anonymize_ip: true });
    });
  }
  function updateGoogleConsent(categories) {
    if (typeof window.gtag !== 'function') return;
    window.gtag('consent', 'update', {
      analytics_storage: categories.analytics ? 'granted' : 'denied',
      ad_storage: categories.marketing ? 'granted' : 'denied',
      ad_user_data: categories.marketing ? 'granted' : 'denied',
      ad_personalization: categories.marketing ? 'granted' : 'denied',
    });
  }
  function trackEvent(name, params) {
    if (typeof window.gtag === 'function') window.gtag('event', name, params || {});
  }
  function applyConsentCategories(categories) {
    localStorage.setItem(CATEGORIES_KEY, JSON.stringify(categories));
    loadGA4();
    updateGoogleConsent(categories);
    syncMaps(categories);
  }
  // Google Maps can set its own cookies, so the embed only loads after the visitor
  // accepts marketing cookies and is removed again if consent is withdrawn.
  function syncMaps(categories) {
    document.querySelectorAll('.map-embed[data-map-src]').forEach(function(box) {
      var frame = box.querySelector('iframe');
      if (categories && categories.marketing) {
        if (frame) return;
        frame = document.createElement('iframe');
        frame.src = box.getAttribute('data-map-src');
        frame.title = box.getAttribute('data-map-title') || 'Map';
        frame.loading = 'lazy';
        frame.referrerPolicy = 'no-referrer-when-downgrade';
        box.appendChild(frame);
        var note = box.querySelector('.map-placeholder');
        if (note) note.hidden = true;
      } else if (frame) {
        frame.remove();
        var note2 = box.querySelector('.map-placeholder');
        if (note2) note2.hidden = false;
      }
    });
  }
  (function restoreConsent() {
    try {
      const stored = JSON.parse(localStorage.getItem(CATEGORIES_KEY) || 'null');
      loadGA4();
      if (stored) { updateGoogleConsent(stored); syncMaps(stored); }
    } catch (_err) { /* ignore malformed stored consent */ }
  })();
  document.querySelectorAll('a[href^="tel:"]').forEach((link) => {
    link.addEventListener('click', () => {
      trackEvent('phone_click', { event_category: 'Lead', link_url: link.getAttribute('href') });
    });
  });
  document.querySelectorAll('a[href^="https://wa.me/"]').forEach((link) => {
    link.addEventListener('click', () => {
      trackEvent('whatsapp_click', { event_category: 'Lead', link_url: link.getAttribute('href') });
    });
  });
  document.querySelectorAll('.axis-quote-form').forEach((form) => {
    let started = false;
    form.addEventListener('input', () => {
      if (started) return;
      started = true;
      trackEvent('quote_start', { event_category: 'Lead', event_label: form.dataset.formName || 'quote_form' });
    }, { once: false, capture: true });
  });
  // ── END ANALYTICS ──

  // ── ATTRIBUTION (captured on every page, read by the quote wizard) ──
  (function captureAttribution() {
    try {
      const params = new URLSearchParams(window.location.search);
      const utmKeys = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'];
      const stored = JSON.parse(localStorage.getItem('axis_attribution') || '{}');
      let changed = false;
      utmKeys.forEach((key) => {
        const value = params.get(key);
        if (value) { stored[key] = value; changed = true; }
      });
      if (!sessionStorage.getItem('axis_landing_page')) {
        sessionStorage.setItem('axis_landing_page', window.location.pathname);
        sessionStorage.setItem('axis_referrer', document.referrer || '');
      }
      if (changed) localStorage.setItem('axis_attribution', JSON.stringify(stored));
    } catch (_err) { /* storage unavailable — attribution is best-effort, never blocking */ }
  })();

  // ── ATTRIBUTION FIELD POPULATION (any form, not just the wizard) ──
  // Fills in .quote-attr-field[data-attr] hidden inputs from what
  // captureAttribution() stored above. Runs page-wide so any form that
  // carries these hidden fields gets them populated — originally only
  // the /quote wizard had them; the PPC landing pages now do too.
  (function populateAttributionFields() {
    try {
      const attribution = JSON.parse(localStorage.getItem('axis_attribution') || '{}');
      document.querySelectorAll('.quote-attr-field[data-attr]').forEach((field) => {
        const key = field.dataset.attr;
        if (key === 'referrer') field.value = sessionStorage.getItem('axis_referrer') || '';
        else if (key === 'landingPage') field.value = sessionStorage.getItem('axis_landing_page') || window.location.pathname;
        else if (attribution[key]) field.value = attribution[key];
      });
    } catch (_err) { /* best-effort only — never blocks form submission */ }
  })();

  // ── QUOTE WIZARD ──
  (function quoteWizard() {
    const form = document.querySelector('.quote-wizard-form');
    if (!form) return;

    const steps = Array.from(form.querySelectorAll('.quote-step'));
    const progress = document.querySelector('.quote-progress');
    const progressSteps = progress ? Array.from(progress.querySelectorAll('.quote-progress-step')) : [];
    const backBtn = form.querySelector('.quote-back');
    const nextBtn = form.querySelector('.quote-next');
    const submitBtn = form.querySelector('.quote-submit');
    const emergencyBanner = form.querySelector('[data-emergency-banner]');
    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let current = 0;
    const stepEventNames = ['quote_project_type', 'quote_location', 'quote_timing', 'quote_details', 'quote_photo_upload'];

    function updateAudience() {
      const checked = form.querySelector('input[name="projectType"]:checked');
      const audience = checked ? checked.dataset.audience : '';
      form.querySelectorAll('[data-audience-fields]').forEach((block) => {
        block.hidden = block.dataset.audienceFields !== audience;
      });
      if (emergencyBanner) emergencyBanner.hidden = audience !== 'emergency';
    }

    function showStep(index) {
      steps.forEach((step, i) => { step.hidden = i !== index; });
      if (progress) {
        progress.hidden = false;
        progressSteps.forEach((el, i) => {
          el.classList.toggle('is-active', i === index);
          el.classList.toggle('is-done', i < index);
          if (i === index) el.setAttribute('aria-current', 'step');
          else el.removeAttribute('aria-current');
        });
      }
      backBtn.hidden = index === 0;
      const isLast = index === steps.length - 1;
      nextBtn.hidden = isLast;
      submitBtn.hidden = !isLast;
      current = index;
      (steps[index].querySelector('input, select, textarea') || steps[index]).focus({ preventScroll: true });
      steps[index].scrollIntoView({ block: 'nearest', behavior: reduceMotion ? 'auto' : 'smooth' });
    }

    function stepIsValid(index) {
      const fields = steps[index].querySelectorAll('input, select, textarea');
      let valid = true;
      fields.forEach((field) => {
        if (field.closest('[hidden]')) return; // conditional fields not currently shown
        if (!field.checkValidity()) { valid = false; field.reportValidity(); }
      });
      return valid;
    }

    // Progressive enhancement: JS now takes over from "all fields visible,
    // real submit button showing" (the no-JS state) into stepped mode.
    nextBtn.hidden = false;
    showStep(0);

    // Belt-and-suspenders for the checked-state highlight: CSS :has() does
    // this alone in current browsers, but toggling a class works everywhere.
    form.querySelectorAll('.quote-choice-grid input[type="radio"]').forEach((radio) => {
      radio.addEventListener('focus', () => radio.closest('.quote-choice').classList.add('is-focused'));
      radio.addEventListener('blur', () => radio.closest('.quote-choice').classList.remove('is-focused'));
      radio.addEventListener('change', () => {
        // Re-evaluate every choice in this group, not just the one that
        // fired — the previously-checked sibling's radio doesn't emit its
        // own 'change' event when it becomes unchecked.
        radio.closest('.quote-choice-grid').querySelectorAll('.quote-choice').forEach((label) => {
          const input = label.querySelector('input');
          label.classList.toggle('is-checked', !!input && input.checked);
        });
        // Emergency banner reacts immediately on selection — the whole
        // point is to surface "call us" before the visitor clicks
        // Continue, not after.
        if (radio.name === 'projectType') updateAudience();
      });
    });

    nextBtn.addEventListener('click', () => {
      if (!stepIsValid(current)) return;
      const eventName = stepEventNames[current];
      if (eventName) trackEvent(eventName, { event_category: 'Lead', event_label: form.dataset.formName });
      if (current < steps.length - 1) showStep(current + 1);
    });
    backBtn.addEventListener('click', () => {
      if (current > 0) showStep(current - 1);
    });
    form.addEventListener('keydown', (event) => {
      // Enter on a non-final step advances instead of submitting early
      // (textarea keeps its normal newline behaviour).
      if (event.key === 'Enter' && event.target.tagName !== 'TEXTAREA' && !nextBtn.hidden) {
        event.preventDefault();
        nextBtn.click();
      }
    });

    // ── Photos: validate, compress client-side, list, allow removal ──
    const photoInput = form.querySelector('#qw-photos');
    const photoList = form.querySelector('.quote-photo-list');
    const photoStatus = form.querySelector('.quote-photo-status');
    const MAX_PHOTOS = 5;
    const MAX_SOURCE_MB = 15;
    let acceptedFiles = [];

    function compressImage(file) {
      return new Promise((resolve) => {
        try {
          const img = new Image();
          const url = URL.createObjectURL(file);
          img.onload = () => {
            URL.revokeObjectURL(url);
            const maxEdge = 1600;
            const scale = Math.min(1, maxEdge / Math.max(img.width, img.height));
            const canvas = document.createElement('canvas');
            canvas.width = Math.round(img.width * scale);
            canvas.height = Math.round(img.height * scale);
            const ctx = canvas.getContext('2d');
            if (!ctx) { resolve(file); return; }
            ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
            canvas.toBlob((blob) => {
              if (!blob) { resolve(file); return; }
              resolve(new File([blob], file.name.replace(/\.\w+$/, '.jpg'), { type: 'image/jpeg' }));
            }, 'image/jpeg', 0.72);
          };
          img.onerror = () => { URL.revokeObjectURL(url); resolve(file); };
          img.src = url;
        } catch (_err) {
          resolve(file); // compression is best-effort — never block the upload over it
        }
      });
    }

    function renderPhotoList() {
      photoList.innerHTML = '';
      acceptedFiles.forEach((file, i) => {
        const li = document.createElement('li');
        const sizeKb = Math.round(file.size / 1024);
        li.innerHTML = '<span>' + file.name + ' (' + sizeKb + 'KB)</span>';
        const removeBtn = document.createElement('button');
        removeBtn.type = 'button';
        removeBtn.setAttribute('aria-label', 'Remove ' + file.name);
        removeBtn.textContent = '×';
        removeBtn.addEventListener('click', () => {
          acceptedFiles.splice(i, 1);
          syncPhotoInput();
          renderPhotoList();
        });
        li.appendChild(removeBtn);
        photoList.appendChild(li);
      });
    }

    function syncPhotoInput() {
      try {
        const dt = new DataTransfer();
        acceptedFiles.forEach((file) => dt.items.add(file));
        photoInput.files = dt.files;
      } catch (_err) { /* DataTransfer unsupported — files still submit as originally selected */ }
    }

    if (photoInput) {
      photoInput.addEventListener('change', async () => {
        const incoming = Array.from(photoInput.files || []);
        if (!incoming.length) return;
        photoStatus.textContent = 'Processing photos…';
        let rejected = 0;
        for (const file of incoming) {
          if (acceptedFiles.length >= MAX_PHOTOS) { rejected++; continue; }
          if (!file.type.startsWith('image/')) { rejected++; continue; }
          if (file.size > MAX_SOURCE_MB * 1024 * 1024) { rejected++; continue; }
          const compressed = await compressImage(file);
          acceptedFiles.push(compressed);
        }
        syncPhotoInput();
        renderPhotoList();
        const parts = [acceptedFiles.length + ' photo' + (acceptedFiles.length === 1 ? '' : 's') + ' added.'];
        if (rejected) parts.push(rejected + ' skipped (over ' + MAX_PHOTOS + ' photos, too large, or not an image).');
        photoStatus.textContent = parts.join(' ');
        trackEvent('quote_photo_upload', { event_category: 'Lead', event_label: form.dataset.formName, value: acceptedFiles.length });
      });
    }
  })();

  const CONSENT_KEY = 'axis_cookie_consent';
  var bar = document.getElementById('axis-cookie-bar');
  function showBar() {
    if (bar) bar.style.display = 'flex';
  }
  function hideBar() {
    if (bar) bar.style.display = 'none';
  }
  function setConsent(value) {
    localStorage.setItem(CONSENT_KEY, value);
    hideBar();
  }
  if (!localStorage.getItem(CONSENT_KEY)) {
    showBar();
  }
  var acceptBtn = document.getElementById('axis-cookie-accept');
  if (acceptBtn) {
    acceptBtn.addEventListener('click', function() {
      setConsent('accepted');
      applyConsentCategories({ analytics: true, marketing: true });
    });
  }
  var rejectBtn = document.getElementById('axis-cookie-reject');
  if (rejectBtn) {
    rejectBtn.addEventListener('click', function() {
      setConsent('rejected');
      applyConsentCategories({ analytics: false, marketing: false });
    });
  }
  var manageBtn = document.getElementById('axis-cookie-manage');
  if (manageBtn) {
    manageBtn.addEventListener('click', function() {
      var existing = document.getElementById('axis-cookie-prefs');
      if (existing) { existing.remove(); return; }
      var panel = document.createElement('div');
      panel.id = 'axis-cookie-prefs';
      panel.className = 'cookie-prefs-panel';
      panel.innerHTML = '<p class="cookie-prefs-title">Cookie Preferences</p>' +
        '<div>' +
        '<label class="cookie-prefs-row">' +
        '<span>Necessary <span style="color:#9ca3af;font-size:0.75rem;">(always on)</span></span>' +
        '<input type="checkbox" checked disabled></label>' +
        '<label class="cookie-prefs-row">' +
        '<span>Analytics</span><input type="checkbox" id="axis-pref-analytics"></label>' +
        '<label class="cookie-prefs-row">' +
        '<span>Marketing</span><input type="checkbox" id="axis-pref-marketing"></label>' +
        '</div>' +
        '<button id="axis-pref-save" class="btn-save-prefs">Save Preferences</button>';
      document.body.appendChild(panel);
      var save = document.getElementById('axis-pref-save');
      if (save) {
        save.addEventListener('click', function() {
          var analyticsChecked = document.getElementById('axis-pref-analytics');
          var marketingChecked = document.getElementById('axis-pref-marketing');
          panel.remove();
          setConsent('custom');
          applyConsentCategories({
            analytics: !!(analyticsChecked && analyticsChecked.checked),
            marketing: !!(marketingChecked && marketingChecked.checked),
          });
        });
      }
    });
  }
  var footerBtn = document.getElementById('axis-footer-cookie-btn');
  if (footerBtn) {
    footerBtn.addEventListener('click', function() {
      localStorage.removeItem(CONSENT_KEY);
      localStorage.removeItem(CATEGORIES_KEY);
      syncMaps(null);
      showBar();
    });
  }

  document.querySelectorAll('.axis-quote-form').forEach((form) => {
    form.addEventListener('submit', async (event) => {
      const webhook = window.AXIS_QUOTE_WEBHOOK;

      // No webhook is configured: allow the form's native FormSubmit action to run.
      // The previous code prevented the native POST and then displayed a false success
      // message, which could silently discard every quote enquiry.
      // transport_type: 'beacon' asks gtag to send this hit via navigator.sendBeacon
      // rather than a regular XHR/image ping, so the browser queues and flushes it
      // even though a same-tab navigation to formsubmit.co starts immediately after
      // this handler returns (no preventDefault here — see comment above).
      if (!webhook) {
        trackEvent('generate_lead', { event_category: 'Lead', event_label: form.dataset.formName || 'quote_form', transport_type: 'beacon' });
        return;
      }

      event.preventDefault();
      const message = form.querySelector('.form-message');
      const data = Object.fromEntries(new FormData(form).entries());
      const payload = { ...data, notification_email: CONTACT_EMAIL };
      let ok = false;

      try {
        const res = await fetch(webhook, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        });
        ok = res.ok;
      } catch (_err) {
        ok = false;
      }

      if (message) {
        message.textContent = ok
          ? 'Thanks. Your quote request has been received. We will respond within one working day.'
          : 'There was a problem submitting your request. Please call 01702 820468 to reach us directly.';
      }

      if (ok) {
        trackEvent('generate_lead', { event_category: 'Lead', event_label: form.dataset.formName || 'quote_form' });
        form.reset();
        window.setTimeout(() => {
          window.location.assign('/thank-you');
        }, 250);
      } else {
        trackEvent('quote_error', { event_category: 'Lead', event_label: form.dataset.formName || 'quote_form' });
      }
    });
  });
})();

// ── WHITE MOUSE GLOW ──────────────────────
(function() {
  if (window.matchMedia('(hover: none)').matches) return;
  if (window.matchMedia('(max-width: 768px)').matches) return;

  var glow = document.getElementById('mouse-glow');
  if (!glow) return;

  var mouseX = window.innerWidth / 2;
  var mouseY = window.innerHeight / 2;
  var currentX = mouseX;
  var currentY = mouseY;

  function lerp(start, end, factor) {
    return start + (end - start) * factor;
  }

  function animate() {
    currentX = lerp(currentX, mouseX, 0.12);
    currentY = lerp(currentY, mouseY, 0.12);
    glow.style.left = currentX + 'px';
    glow.style.top  = currentY + 'px';
    requestAnimationFrame(animate);
  }

  document.addEventListener('mousemove', function(e) {
    mouseX = e.clientX;
    mouseY = e.clientY;
  }, { passive: true });

  animate();

  document.addEventListener('mouseleave', function() {
    glow.style.opacity = '0';
  });
  document.addEventListener('mouseenter', function() {
    glow.style.opacity = '1';
  });
})();
// ── END MOUSE GLOW ────────────────────────
"""
    write("assets/js/main.js", rjsmin.jsmin(js) if rjsmin else js)


CATEGORY_LABELS = {"residential": "Residential", "roofing": "Roofing", "commercial": "Commercial"}

# Every entry here is a real, existing Axis project photograph. slug maps to
# images/{slug}.webp (+ {slug}-480w/-768w/-1080w.webp responsive variants,
# generated once from the true-resolution originals archived at
# images/originals/ — see the image pipeline notes in the PR). category is
# used only for the Projects-page filter UI (grouped from the existing
# label text, nothing invented); area_slug/service_slug link each project
# to its real area/service page where one exists.
PROJECTS = [
    {"slug": "project-1", "label": "Residential Scaffolding", "location": "Benfleet", "area_slug": "benfleet",
     "desc": "Full perimeter scaffold for roof replacement on a detached house.",
     "category": "residential", "service_slug": "residential-scaffolding", "w": 1080, "h": 721},
    {"slug": "project-2", "label": "Commercial Scaffolding", "location": "Canvey Island", "area_slug": "canvey-island",
     "desc": "Multi-elevation access scaffold for a commercial refurbishment.",
     "category": "commercial", "service_slug": "commercial-scaffolding", "w": 640, "h": 800},
    {"slug": "project-3", "label": "Shopfront Access Scaffold", "location": "Rayleigh", "area_slug": "rayleigh",
     "desc": "Single-elevation scaffold for shopfront rendering and signage work.",
     "category": "commercial", "service_slug": "commercial-scaffolding", "w": 1080, "h": 1350},
    {"slug": "project-5", "label": "Roof Scaffolding", "location": "Basildon", "area_slug": "basildon",
     "desc": "Roof-level scaffold for chimney repointing and ridge tile replacement.",
     "category": "roofing", "service_slug": "roof-scaffolding", "w": 1080, "h": 1440},
    {"slug": "project-6", "label": "Domestic Scaffolding", "location": "Chelmsford", "area_slug": "chelmsford",
     "desc": "Rear-elevation scaffold for extension construction access.",
     "category": "residential", "service_slug": "residential-scaffolding", "w": 640, "h": 800},
    {"slug": "project-7", "label": "Residential Scaffolding", "location": "Wickford", "area_slug": "wickford",
     "desc": "Full scaffold erected for a complete re-roofing project.",
     "category": "residential", "service_slug": "residential-scaffolding", "w": 640, "h": 800},
    {"slug": "project-8", "label": "Roof Scaffolding", "location": "Hadleigh", "area_slug": "hadleigh",
     "desc": "Scaffold for roof and roofline replacement on a semi-detached property.",
     "category": "roofing", "service_slug": "roof-scaffolding", "w": 960, "h": 1280},
    {"slug": "project-9", "label": "Domestic Scaffolding", "location": "Leigh-on-Sea", "area_slug": "leigh-on-sea",
     "desc": "Single-elevation domestic scaffold for fascia and soffit replacement.",
     "category": "residential", "service_slug": "residential-scaffolding", "w": 960, "h": 1280},
    {"slug": "project-10", "label": "Residential Scaffolding", "location": "Thundersley", "area_slug": "thundersley",
     "desc": "Full perimeter scaffold for a complete exterior renovation project.",
     "category": "residential", "service_slug": "residential-scaffolding", "w": 960, "h": 1280},
    {"slug": "project-11", "label": "Commercial Scaffolding", "location": "Rayleigh", "area_slug": "rayleigh",
     "desc": "Commercial scaffold erected for building envelope maintenance works.",
     "category": "commercial", "service_slug": "commercial-scaffolding", "w": 960, "h": 1280},
    {"slug": "project-12", "label": "Render Scaffold", "location": "Benfleet", "area_slug": "benfleet",
     "desc": "Scaffold providing full access for external render replacement.",
     "category": "residential", "service_slug": "residential-scaffolding", "w": 720, "h": 1280},
    {"slug": "project-13", "label": "Extension Scaffold", "location": "Chelmsford", "area_slug": "chelmsford",
     "desc": "Side and rear scaffold to support a two-storey extension build.",
     "category": "residential", "service_slug": "residential-scaffolding", "w": 960, "h": 1280},
    {"slug": "project-14", "label": "Roof Scaffolding", "location": "Rochford", "area_slug": "rochford",
     "desc": "Roof scaffold for full tile replacement and chimney repointing.",
     "category": "roofing", "service_slug": "roof-scaffolding", "w": 960, "h": 1280},
    {"slug": "project-18", "label": "Access Scaffold & Handrail", "location": "Chelmsford", "area_slug": "chelmsford",
     "desc": "Scaffolding and handrail erected for a local builder to remove a concrete slab.",
     "category": "commercial", "service_slug": "commercial-scaffolding", "w": 960, "h": 1280},
    {"slug": "project-19", "label": "Commercial Scaffolding", "location": "Southend-on-Sea", "area_slug": "southend",
     "desc": "Scaffold erected for a local printer.",
     "category": "commercial", "service_slug": "commercial-scaffolding", "w": 960, "h": 1280},
    # No town supplied for this one, so it carries none (no area link, no location claim).
    {"slug": "project-20", "label": "Roof Access Scaffold", "location": "", "area_slug": "",
     "desc": "Access provided for a local solar company to install new solar.",
     "category": "roofing", "service_slug": "solar-panel-scaffolding", "w": 960, "h": 1280},
]

# Founder-supplied photos processed from images/originals/ (see generate_media_assets).
NEW_PROJECT_PHOTOS = ["project-18", "project-19", "project-20"]

# Homepage "Recent Projects": none of these may also appear elsewhere on the
# homepage (hero = project-1's source job, service cards use project-3/4/7/8/10/12/13/14/17,
# For Builders & Roofers uses project-18). project-6 is the extra tile.
HOME_RECENT_PROJECTS = ["project-1", "project-2", "project-5", "project-6", "project-19", "project-20"]


# Genuine Axis Scaffolding site photography, confirmed directly by the
# founder — but not yet carrying the specific town/service information every
# PROJECTS entry above needs for its area/service links. Deliberately kept
# out of PROJECTS and project_card() (which both assume that information
# exists) rather than inventing a location or service category to force
# them into the same shape. Shown once, on /gallery only, with no area or
# service link and no claim beyond "this is a genuine Axis photograph" —
# add the missing details and fold each into PROJECTS above once known.
#
# project-4 moved here from PROJECTS: it was tagged "Temporary Roofing
# Scaffold, Southend-on-Sea" but the actual photo shows an indoor scaffold
# tower around a large vehicle/aircraft body inside a hangar-type building —
# nothing matching that label or a temporary weatherproof roof. Flagged
# during live-site review; genuine Axis work, but its real job/location
# needs confirming before it can carry a specific claim again.
# project-4 may be shown on the specialist access page with a caption that says
# only what is visible (an access scaffold inside a hangar, around an aircraft) —
# no location or customer claim, per the note above.
EXTRA_PAGE_PHOTOS = {
    "project-4": {"slug": "project-4", "label": "Specialist Access Scaffold", "location": "", "area_slug": "",
                  "desc": "Specialist access scaffold built around an aircraft inside a hangar.",
                  "category": "commercial", "service_slug": "access-specialist-scaffolding", "w": 640, "h": 800},
}

UNTAGGED_PHOTOS = [
    {"slug": "project-4", "w": 640, "h": 800},
    {"slug": "project-15", "w": 1536, "h": 2048},
    {"slug": "project-16", "w": 1536, "h": 2048},
    {"slug": "project-17", "w": 1536, "h": 2048},
]


def _project_srcset(slug: str, native_w: int) -> str:
    widths = [w for w in (480, 768, 1080) if w <= native_w]
    return ", ".join(f"/images/{slug}-{w}w.webp {w}w" for w in widths)


SERVICE_NAME_BY_SLUG = {s["slug"]: s["name"] for s in SERVICES}


def project_card(p: dict, *, featured: bool = False, eager: bool = False) -> str:
    srcset = _project_srcset(p["slug"], p["w"])
    sizes = "(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw" if not featured else "(max-width: 900px) 100vw, 60vw"
    area_link = f'/areas/{p["area_slug"]}' if p.get("area_slug") else ""
    service_link = f'/services/{p["service_slug"]}'
    service_name = SERVICE_NAME_BY_SLUG.get(p["service_slug"], p["service_slug"])
    loading = "eager" if eager else "lazy"
    fetchpriority = ' fetchpriority="high"' if eager else ""
    loc = p.get("location", "")
    alt = (
        f"{p['label']} in {loc}, Essex — real Axis Scaffolding project photograph"
        if loc else f"{p['label']} — real Axis Scaffolding project photograph"
    )
    meta_html = (
        f'<span class="project-item-meta"><a href="{area_link}">{loc}</a> &middot; Essex</span>' if loc else ""
    )
    in_loc = f" in {loc}" if loc else ""
    # The photo itself opens the lightbox (a button, not a link — it performs
    # an in-page action, it doesn't navigate); the service relationship gets
    # its own explicit text link instead of overloading the image's click
    # target with two different destinations.
    return f"""
<figure class="project-item{' project-item-featured' if featured else ''}{' project-item-landscape' if p['w'] > p['h'] else ''}" data-category="{p['category']}"
        data-label="{p['label']}" data-location="{loc}" data-desc="{p['desc']}"
        data-service-href="{service_link}" data-service-name="{service_name}" data-area-href="{area_link}">
  <button type="button" class="project-item-media" aria-label="View full-size photo — {p['label']}{in_loc}">
    <img src="/images/{p['slug']}.webp" srcset="{srcset}" sizes="{sizes}"
         alt="{alt}"
         width="{p['w']}" height="{p['h']}" loading="{loading}"{fetchpriority} decoding="async">
  </button>
  <figcaption>
    <span class="project-item-label">{p['label']}</span>
    {meta_html}
    {f'<p class="project-item-desc">{p["desc"]}</p>' if featured else ''}
    <a class="project-item-service-link" href="{service_link}">View {service_name} &rarr;</a>
  </figcaption>
</figure>
"""


def project_cards() -> str:
    # First row (3-col desktop grid) is likely at or above the fold on the
    # /gallery page, so it's a plausible LCP candidate — don't lazy-load it.
    return "".join(project_card(p, eager=i < 3) for i, p in enumerate(PROJECTS))


def untagged_photo_card(p: dict) -> str:
    # Deliberately not a project_card(): no area link, no service link, no
    # category filter — those all require information this photo doesn't
    # carry yet (see UNTAGGED_PHOTOS above). A plain figure, a genuine claim
    # ("Axis Scaffolding photograph"), nothing else. The image itself still
    # opens full-size in a new tab — that needs no metadata to be honest.
    srcset = _project_srcset(p["slug"], p["w"])
    return f"""
<figure class="untagged-photo">
  <a href="/images/{p['slug']}.webp" target="_blank" rel="noopener noreferrer" aria-label="View full-size photo — genuine Axis Scaffolding photograph (opens in a new tab)">
    <img src="/images/{p['slug']}.webp" srcset="{srcset}" sizes="(max-width: 640px) 100vw, 33vw"
         alt="Genuine Axis Scaffolding site photograph"
         width="{p['w']}" height="{p['h']}" loading="lazy" decoding="async">
  </a>
  <figcaption>Genuine Axis Scaffolding work &mdash; full project details to follow.</figcaption>
</figure>
"""


SERVICES_BY_SLUG = {svc["slug"]: svc for svc in SERVICES}


# Genuine Axis site photography used as a decorative strip on each service
# card (right-hand side, fading into the card). Deliberately:
#  * none of these appear elsewhere on the homepage (hero / Recent Projects /
#    For Builders use project-1, project-2, project-5), and
#  * alt="" — the photos are decoration, so they make no claim about which
#    job or town they show. Only residential/domestic/roof/commercial are
#    chosen to visibly fit; the rest are generic scaffold photography.
SERVICE_CARD_PHOTO = {
    "residential-scaffolding": "project-7",
    "roof-scaffolding": "project-14",
    "commercial-scaffolding": "project-11",
    "scaffold-supply-erection": "project-9",
    "temporary-roofing": "project-10",
    "emergency-scaffolding": "project-3",
    "dismantling-scaffolding": "project-12",
    "roof-replacement-scaffolding": "project-8",
    "solar-panel-scaffolding": "project-16",
    "chimney-scaffolding": "project-15",
    "render-scaffolding": "project-17",
    "extension-loft-scaffolding": "project-13",
    "access-specialist-scaffolding": "project-4",
    # Stock photograph (Pexels, photo 39078620; free to use, no attribution needed),
    # used ONLY as a decorative card strip until a real Axis industrial job photo is
    # supplied. It is never captioned or presented as Axis work.
    "industrial-scaffolding": "stock-industrial",
}
_CARD_PHOTO_WIDTH = {  # native widths from PROJECTS / UNTAGGED_PHOTOS
    "stock-industrial": 900,
    **{p["slug"]: p["w"] for p in PROJECTS},
    **{u["slug"]: u["w"] for u in UNTAGGED_PHOTOS},
}


def _service_card_media(svc: dict, town: str | None = None) -> str:
    pslug = SERVICE_CARD_PHOTO.get(svc["slug"])
    if not pslug:
        return ""
    native_w = _CARD_PHOTO_WIDTH.get(pslug, 480)
    widths = [w for w in (480, 768) if w <= native_w]
    candidates = [(f"/images/{pslug}-{w}w.webp", w) for w in widths]
    if native_w < 768:
        candidates.append((f"/images/{pslug}.webp", native_w))
    src = candidates[-1][0]
    srcset = ", ".join(f"{u} {w}w" for u, w in candidates)
    alt = f"{svc['name']} in {town}" if town else f"{svc['name']} by Axis Scaffolding in Essex"
    return (
        f'<div class="service-card-photo" aria-hidden="true"><img src="{src}" srcset="{srcset}" '
        f'sizes="(max-width: 768px) 100vw, 420px" alt="{alt}" width="480" height="640" '
        f'loading="lazy" decoding="async"></div>'
    )


def _service_card(svc: dict, *, heading_tag: str = "h3", cta: str = "View Service", town: str | None = None) -> str:
    """The overview card's job is recognition, not education — "is this
    the service I need?", not the full page. Name, a visible audience
    pill (the fast visual cue), one short sentence, one CTA. The page
    itself (service_detail_body) does the actual explaining."""
    urgent_class = " service-card-urgent" if svc["slug"] == "emergency-scaffolding" else ""
    return f"""
<article class="service-card{urgent_class}">
  {_service_card_media(svc, town)}
  <{heading_tag}>{svc['name']}</{heading_tag}>
  <span class="service-card-audience">{svc['audience']}</span>
  <p>{svc['card_blurb']}</p>
  <a href="/services/{svc['slug']}">{cta} &rarr;</a>
</article>
"""


def services_grouped_section(*, heading_tag: str = "h3", cta: str = "View Service", group_heading_tag: str = "h3", town: str | None = None) -> str:
    """The three functional groups (SERVICE_GROUPS), each a self-contained
    services-grid of exactly 3 cards — used on both the homepage and the
    /services index so a visitor sees the same understandable system
    wherever they land, not nine equally-weighted cards in one place and
    a flat list in another."""
    return "".join(
        f"""
<div class="services-group" id="group-{group['name'].lower().replace(' & ', '-').replace(' ', '-')}">
  <{group_heading_tag} class="services-group-heading">{group['name']}</{group_heading_tag}>
  <p class="services-group-intro">{group['intro']}</p>
  <div class="services-grid">
    {"".join(_service_card(SERVICES_BY_SLUG[slug], heading_tag=heading_tag, cta=cta, town=town) for slug in group['slugs'])}
  </div>
</div>
"""
        for group in SERVICE_GROUPS
    )


def area_pills() -> str:
    return "".join(
        f'<li><a class="area-pill-link" href="/areas/{data["slug"]}">{name}</a></li>'
        for name, data in AREA_DATA.items()
    )


def all_area_entries() -> list[tuple[str, str]]:
    """Every area page (24), core towns first, then London and the wider towns."""
    out = [(n, d["slug"]) for n, d in AREA_DATA.items()]
    out += [(n, d["slug"]) for n, d in EXPANSION_AREA_DATA.items()]
    out += [(n, d["slug"]) for n, d in MORE_ESSEX_TOWNS.items()]
    return out


def all_area_pills() -> str:
    return "".join(
        f'<li><a class="area-pill-link" href="/areas/{slug}">{name}</a></li>'
        for name, slug in all_area_entries()
    )


def expansion_area_pills() -> str:
    return "".join(
        f'<li><a class="area-pill-link" href="/areas/{data["slug"]}">{name}</a></li>'
        for name, data in EXPANSION_AREA_DATA.items()
    )


GUIDE_FAQS: dict[str, list[tuple[str, str]]] = {
    "do-i-need-scaffolding": [
        ("Do I need scaffolding to replace a roof?", "Yes. A roof replacement needs a stable working platform and edge protection, and somewhere to land materials at roof level. Roofers do not normally re-roof from ladders."),
        ("Can a ladder be used instead of scaffolding?", "For a brief, light task, a ladder used with the correct technique can be appropriate under a risk assessment. For sustained work, two-handed work or work near a roof edge, scaffold is the right solution under the Work at Height Regulations 2005."),
        ("Who decides whether a job needs scaffolding?", "The tradesperson carrying out the work is responsible for planning it safely. If you are unsure, call Axis Scaffolding on " + NAP["phone"] + " and describe the job; we will tell you what access it needs."),
    ],
    "scaffolding-cost-essex": [
        ("What affects the cost of scaffolding?", "Size and height, the number of elevations, how long the scaffold stays up, and site access. A highway licence, where one is needed, is an additional cost."),
        ("Do you quote for free?", "Yes. Axis Scaffolding gives free, no-obligation quotes. Call " + NAP["phone"] + " or use the online quote form."),
        ("Why can't you give an exact price without seeing the job?", "Every property is different. The only reliable figure is a quote from a scaffolder who has assessed your specific project."),
    ],
    "scaffolding-hire-essex": [
        ("Can I hire scaffolding and erect it myself?", "Not from Axis Scaffolding. We do not generally supply materials for self-erection. HSE says scaffolds should be designed, erected, altered and dismantled only by competent people under a competent supervisor."),
        ("How long can I hire scaffolding for?", "Hire is usually priced for a set period, often two to four weeks for a domestic job, with longer periods for builds such as extensions. Extra weeks typically cost around £50–£150 each."),
        ("Is erection and dismantling included in the hire?", "Yes. Our hire includes qualified erection, an inspection certificate at handover, routine checks through the hire period and dismantling when your work is finished."),
    ],
    "choose-a-scaffolding-company": [
        ("How do I check a scaffolder is qualified?", "Ask to see their CISRS card and check it on the NOCN card checker. CISRS is the scaffolders' training and record scheme."),
        ("What insurance should a scaffolding company have?", "Public liability insurance, and you should ask to see evidence. Essex Highways requires £10 million public liability from scaffold licence applicants. Axis holds £10 million."),
        ("What should a scaffolding quote include?", "The scaffold being supplied, the hire period, the extra-week rate, any highway licence cost and dismantling. Axis quotes are clear, itemised and no-obligation."),
    ],
    "how-long-does-scaffolding-stay-up": [
        ("How long does it take to put scaffolding up?", "Most standard house scaffolds are erected in half a day to a full day, depending on size. Larger or more complex runs take longer."),
        ("How long does scaffolding stay up for a roof replacement?", "Typically two to four weeks for a standard domestic re-roof, including time either side for weather and snagging."),
        ("What happens if my job overruns?", "Tell us as early as you can. Extra weeks typically cost around £50–£150 each, and we will agree how to extend the hire with you before it runs on."),
    ],
    "commercial-industrial-scaffolding-essex": [
        ("Do you provide RAMS for commercial scaffolding?", "Yes. Risk assessments and method statements are available on request and can be tailored to your principal contractor's requirements."),
        ("Do you work on industrial buildings?", "Yes. We provide scaffold access for commercial premises including offices, retail units, schools and industrial buildings, quoted individually after a site survey."),
        ("Can loading bays be added to a commercial scaffold?", "Yes. Loading bays can be integrated into a scaffold at any stage where materials need to be handled at height."),
    ],
    "emergency-scaffolding-storm-damage": [
        ("What should I do first if my roof is storm damaged?", "Keep people away from the damaged area, stay off the roof, take photos from the ground and call a scaffolder early. HSE says all roofs should be treated as fragile."),
        ("Do you offer emergency scaffolding?", "Yes. Axis Scaffolding prioritises urgent enquiries and takes emergency calls out of hours. Call " + NAP["phone"] + " and tell us the address, what needs access and whether scaffold will be on a pavement."),
        ("Does emergency scaffolding cost more?", "Out-of-hours and same-day attendance may carry a premium. We give you a clear indication of cost and availability when you call."),
    ],
    "types-of-scaffolding": [
        ("What type of scaffold is used on a house?", "Most house jobs use an independent tied scaffold: a freestanding frame built against the building and tied to it, used for roof, wall and extension work."),
        ("Can I use a scaffold tower for roof work?", "A tower suits short, light tasks. For roof work HSE says sloping roofs need scaffolding to prevent falls from the edge, so a proper scaffold with edge protection is needed."),
        ("What is a chimney scaffold?", "A smaller scaffold that gives a stable working platform around a chimney stack, used for repointing, flashing repairs and rebuilds."),
    ],
    "safe-scaffold-homeowner-checklist": [
        ("How do I know a scaffold is safe?", "A properly built scaffold has guardrails and toe boards, fully boarded platforms, firm footing and a record of inspection, and has been erected by competent people."),
        ("Do I have to check the scaffold myself?", "No. A competent person must inspect it. HSE says a scaffold from which a person might fall 2 metres or more needs an inspection on completion and at least weekly. Ask for the inspection record."),
        ("What should I do if a scaffold looks damaged?", "Do not use it, keep people away and call the scaffolder. A scaffold may need inspecting after bad weather and must be inspected after any modification."),
    ],
    "scaffold-inspection-requirements": [
        ("How often does a scaffold have to be inspected?", "HSE says the law requires inspection of scaffolding from which a person might fall 2 metres or more, with a report by a competent person on completion and at least weekly after that. It may also need inspecting after bad weather, and always after any modification."),
        ("Does a scaffold have to have a tag on it?", "No. HSE says tag systems are not a legal requirement; the legal duty is the inspection and the report. A visible tag is a useful way to show people it has been inspected."),
        ("Who is allowed to inspect a scaffold?", "A competent person: someone with the knowledge, training and experience appropriate to the type and complexity of the scaffold. HSE also says scaffolds should only be designed, erected, altered and dismantled by competent people under a competent supervisor."),
        ("What should I ask my scaffolder for?", "Ask for the inspection record when the scaffold is handed over, and ask when the next inspection is due. Axis Scaffolding hands over a scaffold inspection certificate on every job."),
    ],
    "scaffolding-for-roof-and-solar-work": [
        ("Can solar panels be installed from a ladder?", "Not for the install itself. HSE says secured ladders and roof ladders can be used for roof tasks lasting only minutes, and that sloping roofs require scaffolding to prevent people or materials falling from the edge. Fitting panels takes far longer than minutes."),
        ("Is every roof treated as fragile?", "Yes. HSE says all roofs should be treated as fragile until a competent person has confirmed they are not, so nobody should assume a roof will take their weight."),
        ("Who is responsible for work at height safety on my roof job?", "HSE says employers and those in control of work at height must make sure it is properly planned, supervised and carried out by competent people. Your roofer or installer plans the roof work; Axis Scaffolding provides and inspects the access scaffold."),
        ("How long does the scaffold stay up for a re-roof or solar install?", "Typically two to four weeks for a standard domestic re-roof and days rather than weeks for a solar install, depending on the job. Tell us your contractor's dates and we will plan around them."),
    ],
    "highway-licence-scaffolding": [
        ("Do I need a licence for scaffolding on the pavement?", "Yes. If any part of a scaffold is on, or projects over, a public footway or road, the highway authority's licence is required before it goes up. Scaffold entirely within your own boundary does not need one."),
        ("Who applies for the scaffold licence?", "The scaffolding contractor applies, not the homeowner. Essex Highways requires the contractor to apply, and Southend-on-Sea City Council asks for at least 28 days' notice."),
        ("How long does the licence take?", "Essex Highways states 15 working days to process an application. Southend-on-Sea City Council asks for at least 28 days' notice. Raise it as early as possible."),
        ("Can Axis Scaffolding arrange the licence for me?", "Yes. We identify at quotation stage whether your job needs one and handle the application as the contractor."),
    ],
}


def guide_closing(slug: str) -> str:
    faqs = GUIDE_FAQS.get(slug, [])
    items = "".join(
        f"""<div class="faq-item"><button class="faq-question" id="gfaq-btn-{i}" aria-expanded="false" aria-controls="gfaq-panel-{i}">{q}</button><div class="faq-answer" id="gfaq-panel-{i}" role="region" aria-labelledby="gfaq-btn-{i}"><p>{a}</p></div></div>"""
        for i, (q, a) in enumerate(faqs)
    )
    faq_block = f'<h2>Common Questions</h2><div class="faq-list">{items}</div>' if items else ""
    return f"""
<section class="section section-light hex-texture">
  <div class="container">
    {faq_block}
    <h2>Why Call Axis Scaffolding?</h2>
    <ul class="usp-list">
      <li>CISRS-qualified, fully insured scaffolders based in Rayleigh</li>
      <li>5.0 from {APPROVED_RATING['reviewCount']} Google reviews</li>
      <li>A scaffold inspection certificate handed over on every job</li>
      <li>Free, no-obligation quotes &mdash; call <a href="tel:{NAP['phone_e164']}">{NAP['phone']}</a> or <a href="/quote">request one online</a></li>
    </ul>
  </div>
</section>
"""


def related_guides_section(current_slug: str) -> str:
    slugs = [g["slug"] for g in GUIDES]
    k = slugs.index(current_slug)
    others = [GUIDES[(k + n) % len(GUIDES)] for n in (1, 2, 3)]
    cards = "".join(
        f"""
<article class="service-card">
  <h3>{g['title']}</h3>
  <p>{g['summary']}</p>
  <a href="/guides/{g['slug']}">Read Guide &rarr;</a>
</article>
"""
        for g in others
    )
    return f"""
<section class="section hex-texture">
  <div class="container">
    <h2>Related Guides</h2>
    <div class="services-grid">{cards}</div>
    <p class="centered"><a class="btn btn-outline-orange" href="/guides">All Guides &rarr;</a></p>
  </div>
</section>
"""


# ── APPROVED TESTIMONIAL SOURCE OF TRUTH ────────────────────────────────
# The one and only approved list of real customer testimonials. Every
# testimonial displayed anywhere on the site — generated pages via
# testimonials() below, and hand-authored pages (e.g. the /lp/* landing
# pages) alike — must reproduce an entry from this list verbatim (text,
# name, and platform label all matching exactly). scripts/check_testimonials.py
# validates every real HTML page against this list and fails the build on
# any mismatch.
#
# This exists because, during Phase B (Trust, Consistency & Customer-Journey
# Integration), six fabricated or altered testimonials were found on the
# hand-authored /lp/* PPC landing pages — near-verbatim copies of entries
# below with the customer's name and/or a location changed, plus two wholly
# invented quotes. See CLAIM_VERIFICATION.md's Phase B section for the full
# record. Do not add a new entry here without a genuine, sourced review.
TESTIMONIALS = [
    # Genuine Google reviews, copied from the live Google Business Profile
    # (supplied by the business, Oct 2026). Names shortened to first name + initial;
    # truncated reviews end with an ellipsis rather than guessing the rest.
    {
        "text": 'Great job by Ashley and his lads, on time and courteous. We liked his attention to detail and was clean and tidy. Well done to Axis Scaffolding Essex, we wouldn’t hesitate in recommending the company in future. 5*',
        "name": 'Mike L.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'I wouldn’t use any other company Axis Scaffolding are the best out there great bunch of lads efficiency is key they never let you down they are polite and hard working and very reasonable on cost you won’t get a better price or job',
        "name": 'Lee C.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Good communication, reliable and fair price. Definitely recommend Ashley and his team to anyone looking for a good service, we will definitely look to use him again.',
        "name": 'Ryan H.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Axis was great company to deal with. Did exactly what I needed and a quick turnaround, Thank you Ashley',
        "name": 'Styles G.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": "Ashley's quote was very competitive and the service provided was excellent and very prompt. Quoted Friday scaffolding up on the Tuesday morning. Highly recommended.",
        "name": 'Martin D.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Have been using Axis recently for all of our rendering jobs. ( We are a small plastering and rendering firm.). Ashley and the boys always arrive on the pre arranged time and day. …',
        "name": 'Adie T.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": '5 Star service from Ashley and his team. Couldn’t have been more polite and helpful. Excellent work.',
        "name": 'Colin',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Used Axis on multiple jobs and services has always been second to none! Wouldn’t go to any other firm',
        "name": 'Ollie S.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Great reliable service .very clean workers No messing just got on with job very courteous to my neighbours and took it down the day we wanted would recommend axis to anyone having a new roof or other works done thanks axis Essex.',
        "name": 'Fred M.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'This company responded promptly and did a good job. I hereby recommend them.',
        "name": 'Olu A.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Being a painter/decorator, I have been using Axis now for a couple of years on my exterior projects. Ash and his team are fantastic. …',
        "name": 'Hannah M.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Been using Ashely at axis scaffolding for the past four years (many jobs ) his work is always too a good standard , my customers always comment on his polite manner and can do attitude',
        "name": 'Lee H.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Great work very reliable and good prices definitely use again',
        "name": 'Paul G.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Ashley and his team turned up on the day worked very well and got the job done. Great Communication with a sensible price.',
        "name": 'James',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'These scaffolder are highly recommended from me, helped me out with my home. Being a tradsmen myself I know good people when I meet them. Go with this company 👍',
        "name": 'Gary B.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Professional and fast service with very competitive prices. I use this scaffolding company regularly for my rendering projects and they consistently deliver excellent results.',
        "name": 'Andrius A.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'great communication, arrived when they said they would. no problems',
        "name": 'Jane C.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": "Best scaffolders, I can not say anything about these guys. I've got more then 22 years working on scaffolds, nobody look after me except these guys. Perfect work",
        "name": 'Rumen A.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Great service from start to finish. The team was professional, punctual, and the scaffolding was solid and safely installed. Highly recommend for any scaffolding needs!',
        "name": 'Grace K.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Great workers Very tidy and clean up after scaffolding done Very polite',
        "name": 'Raul P.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'A great company and great service and I know a lot of others that have used them',
        "name": 'Carol C.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Very professional service all round, excellent communication from start to finish. Highly recommend this company',
        "name": 'Louise R.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Great company . Very reliable Highly recommend',
        "name": 'Paul K.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Reliable, efficient, and professional service. Would definitely recommend.',
        "name": 'Mollie',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Good price, good communication, friendly staff',
        "name": 'Dave S.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Had axis-scaffolding install scaffolding at the front of my shop for new sign, Great service',
        "name": 'Hannah M.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Great job, would highly recommend!',
        "name": 'Emily A.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Ashley and crew were fantastic from day one. No need to use any other Scaffolding company, Axis scaffolding Essex Ltd is the GOAT. …',
        "name": 'Stu',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": 'Great work from Ash and his team, Axis is Quick and reliable and safe on site would definitely recommend if you need scaffolding',
        "name": 'Thomas H.',
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": "They turned up on time and completed the work efficiently. The tower was exactly as our builder requested.",
        "name": "Sally M.",
        "badge_icon": "/images/icons/google-badge.svg",
        "badge_alt": "Google review",
        "platform": "Google Review",
    },
    {
        "text": "Ashley and his team were professional throughout: on time, polite and great value for our project.",
        "name": "Hannah M.",
        "badge_icon": "/images/icons/verified-badge.svg",
        "badge_alt": "Verified review",
        "platform": "Verified Review",
    },
    {
        "text": "Quick, efficient and friendly. Great communication throughout and they met every requirement we had.",
        "name": "Jason R.",
        "badge_icon": "/images/icons/bark-badge.svg",
        "badge_alt": "Bark.com review",
        "platform": "Bark.com Review",
    },
    {
        "text": "Very professional setup, clear communication and tidy dismantling at the end of works.",
        "name": "Verified Customer",
        "badge_icon": "/images/icons/bark-badge.svg",
        "badge_alt": "Bark.com review",
        "platform": "Bark.com Review",
    },
]

# No approved sitewide aggregate rating / review-count claim currently
# exists — no review-platform integration is wired up anywhere in this
# repository (see CLAIM_VERIFICATION.md's removed fabricated AggregateRating
# / "Rated 5.0 on Google" findings). If one is ever genuinely confirmed,
# set this to e.g. {"ratingValue": "4.9", "reviewCount": "12", "source":
# "Google"} — until then, scripts/check_testimonials.py treats ANY rating
# or review-count claim found anywhere on the site as unsupported and fails
# the build.
# Confirmed from the live Google Business Profile panel (5.0, 33 Google reviews,
# supplied by the business, Oct 2026). Shown as plain text only — deliberately no
# schema.org AggregateRating (self-serving reviews aren't eligible for rich results).
# Update the count here if it changes.
APPROVED_RATING: dict | None = {"ratingValue": "5.0", "reviewCount": "33", "source": "Google"}


def _testimonial_card(t: dict) -> str:
    return f"""
<div class="testimonial-card">
  <div class="review-stars" role="img" aria-label="5 out of 5 stars">
    <span aria-hidden="true">★★★★★</span>
  </div>
  <blockquote class="review-text">
    "{t['text']}"
  </blockquote>
  <div class="reviewer-info">
    <span class="reviewer-name">{t['name']}</span>
    <span class="review-source">
      <img src="{t['badge_icon']}" alt="{t['badge_alt']}" width="16" height="16">
      {t['platform']}
    </span>
  </div>
</div>
"""


def testimonials() -> str:
    return "".join(_testimonial_card(t) for t in TESTIMONIALS)


# Which approved Google reviews to show where (matched on a unique opening of the
# approved text, so the checker still validates every one verbatim).
_REVIEW_PICKS = {
    "general": ("Good communication, reliable and fair price", "Ashley's quote was very competitive", "Great job by Ashley and his lads"),
    "trade": ("Have been using Axis recently for all of our rendering jobs", "Professional and fast service with very competitive prices", "Being a painter/decorator"),
}


def review_strip(kind: str = "general", heading: str = "What Our Customers Say") -> str:
    """Three approved Google reviews plus the confirmed rating line, as a static
    row — social proof on the pages where a visitor is deciding whether to call."""
    picks = [next(t for t in TESTIMONIALS if t["text"].startswith(prefix)) for prefix in _REVIEW_PICKS[kind]]
    return f"""
<section class="section section-light hex-texture review-strip" aria-label="Customer reviews">
  <div class="container">
    <h2>{heading}</h2>
    <p class="review-summary"><span class="review-summary-stars" aria-hidden="true">★★★★★</span> <strong>{APPROVED_RATING['ratingValue']}</strong> from {APPROVED_RATING['reviewCount']} Google reviews &middot; <a href="{GOOGLE_BUSINESS_URL}" target="_blank" rel="noopener noreferrer">Read them on Google</a></p>
    <div class="review-strip-grid">{"".join(_testimonial_card(t) for t in picks)}</div>
  </div>
</section>
"""


def homepage() -> str:
    return f"""
<section class="hero" id="top">
  <img class="hero-media"
       src="/images/hero-bg.webp"
       srcset="/images/hero-bg-480w.webp 480w, /images/hero-bg-768w.webp 768w, /images/hero-bg-1024w.webp 1024w, /images/hero-bg-1440w.webp 1440w, /images/hero-bg.webp 1920w"
       sizes="100vw"
       alt="Scaffolding erected on a residential property in South Essex by Axis Scaffolding Ltd"
       width="1920" height="1280" loading="eager" fetchpriority="high" decoding="async">
  <div class="hero-overlay"></div>
  <div class="container hero-content">
    <h1>Scaffolding in Essex for Homes, Roofers, Builders &amp; Commercial Projects</h1>
    <p>Safe, fully qualified scaffolding across Essex and surrounding areas. Free quotes. Fast response.</p>
    <div class="hero-cta-row">
      <a class="btn btn-primary btn-hero-call" href="tel:{NAP['phone_e164']}">Call {NAP['phone']}</a>
      <a class="btn btn-outline" href="/quote">Get a Free Quote</a>
      <a class="btn btn-outline" href="{WHATSAPP_URL}" target="_blank" rel="noopener noreferrer">{WHATSAPP_ICON}WhatsApp us</a>
    </div>
    <div class="hero-trust-badges" aria-label="Trust credentials">
      <span>CISRS Qualified</span>
      <span>Fully Insured</span>
      <span>10+ Years' Experience</span>
      <span>Based in Rayleigh</span>
    </div>
  </div>
</section>

<section class="section section-light hex-texture reviews-section" aria-labelledby="reviews-heading">
  <div class="container">
    <h2 id="reviews-heading">What Our Customers Say</h2>
    <p class="review-summary"><span class="review-summary-stars" aria-hidden="true">★★★★★</span> <strong>{APPROVED_RATING['ratingValue']}</strong> from {APPROVED_RATING['reviewCount']} Google reviews &middot; <a href="{GOOGLE_BUSINESS_URL}" target="_blank" rel="noopener noreferrer">Read them on Google</a></p>
    <div class="testimonial-wrap">
      <button type="button" class="testimonial-nav testimonial-prev" id="testimonial-prev" aria-label="Previous review">&lsaquo;</button>
      <div class="testimonial-carousel" id="testimonial-carousel">
        <div class="testimonial-track" id="testimonial-track">{testimonials()}</div>
      </div>
      <button type="button" class="testimonial-nav testimonial-next" id="testimonial-next" aria-label="Next review">&rsaquo;</button>
    </div>
    <p class="centered review-source-note" style="font-size:0.85rem; color:#9ca3af; margin-top:1rem;">Genuine customer reviews. <a href="{GOOGLE_BUSINESS_URL}" target="_blank" rel="noopener noreferrer">Leave a Google review</a></p>
  </div>
</section>

<section class="section why-axis" aria-labelledby="why-heading">
  <div class="container">
   <div class="why-panel">
    <h2 id="why-heading">The Axis Difference</h2>
    <div class="why-grid">
      <div class="why-item"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l2.4 1.8 3-.1.9 2.9 2.4 1.8-.9 2.9.9 2.9-2.4 1.8-.9 2.9-3-.1L12 22l-2.4-1.8-3 .1-.9-2.9-2.4-1.8.9-2.9-.9-2.9 2.4-1.8.9-2.9 3 .1z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg><h3>Qualified and insured</h3><p>CISRS-qualified scaffolders, fully insured, with a scaffold inspection certificate handed over on every job.</p></div>
      <div class="why-item"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l2.4 1.8 3-.1.9 2.9 2.4 1.8-.9 2.9.9 2.9-2.4 1.8-.9 2.9-3-.1L12 22l-2.4-1.8-3 .1-.9-2.9-2.4-1.8.9-2.9-.9-2.9 2.4-1.8.9-2.9 3 .1z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg><h3>Founder-led, direct communication</h3><p>You deal with the people who plan and build your scaffold, so decisions stay clear and nothing gets lost.</p></div>
      <div class="why-item"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 2l2.4 1.8 3-.1.9 2.9 2.4 1.8-.9 2.9.9 2.9-2.4 1.8-.9 2.9-3-.1L12 22l-2.4-1.8-3 .1-.9-2.9-2.4-1.8.9-2.9-.9-2.9 2.4-1.8.9-2.9 3 .1z"/><path d="M8.5 12l2.5 2.5 4.5-5"/></svg><h3>Quick quotes, on the agreed day</h3><p>We aim to respond to every enquiry within one working day, and to erect and strike when we said we would.</p></div>
    </div>
   </div>
  </div>
</section>

<section class="section section-light hex-texture" aria-labelledby="services-heading">
  <div class="container">
    <h2 id="services-heading">Our Scaffolding Services</h2>
    <p class="section-intro">Axis Scaffolding Ltd is a founder-led, CISRS-qualified team based in Rayleigh, providing safe, fully insured scaffold access across <a href="/areas">South Essex</a> — from a single <a href="/services/chimney-scaffolding">chimney scaffold</a> to a full <a href="/services/commercial-scaffolding">commercial site package</a>, with <a href="/services/emergency-scaffolding">emergency access</a> when it can't wait.</p>
    {services_grouped_section(heading_tag="h4")}
  </div>
</section>

<section class="section section-dark" aria-labelledby="projects-heading">
  <div class="container">
    <h2 id="projects-heading">Recent Projects</h2>
    <p class="section-intro">Real Axis Scaffolding work across Essex — no stock photography.</p>
    <div class="projects-grid projects-grid-home{' projects-grid-home-4' if len(HOME_RECENT_PROJECTS) == 4 else ''}">
      {"".join(project_card(next(p for p in PROJECTS if p["slug"] == slug)) for slug in HOME_RECENT_PROJECTS)}
    </div>
    <p class="centered"><a class="btn btn-outline-orange" href="/gallery">View All Projects &rarr;</a></p>
  </div>
</section>

<section class="section section-dark parallax-split" aria-labelledby="builders-heading">
  <div class="container split-grid">
    <div>
      <h2 id="builders-heading">For Builders &amp; Roofers</h2>
      <p>Working with a trade or principal contractor is a different job to a one-off domestic scaffold — you need a scaffolder who turns up when agreed, communicates clearly and doesn't hold up your programme.</p>
      <ul class="usp-list">
        <li>CISRS-qualified team, verifiable on request</li>
        <li>Planned erection and strike dates — we work to your programme</li>
        <li>RAMS available for sites that require documentation</li>
        <li>Trade and repeat-business enquiries welcome</li>
      </ul>
      <div class="hero-cta-row" style="justify-content:flex-start;">
        <a class="btn btn-primary" href="/contractors">For Builders &amp; Contractors</a>
        <a class="btn btn-outline" href="tel:{NAP['phone_e164']}">Call {NAP['phone']}</a>
      </div>
    </div>
    <div>
      <img src="/images/project-18.webp" srcset="/images/project-18-480w.webp 480w, /images/project-18-768w.webp 768w, /images/project-18.webp 960w" sizes="(max-width: 900px) 100vw, 50vw" alt="Access scaffold and handrail on a commercial building in Chelmsford, Essex by Axis Scaffolding Ltd" width="960" height="1280" loading="lazy" decoding="async" class="rounded-image parallax-image">
    </div>
  </div>
</section>

<section class="section section-paper" aria-labelledby="process-heading">
  <div class="container">
    <h2 id="process-heading">How It Works</h2>
    <p class="section-intro">From your first call to final dismantling — here is what to expect when you work with Axis Scaffolding.</p>
    <ol class="process-steps">
      <li class="process-step"><span class="process-num" aria-hidden="true">1</span><div><h3>Tell us about your project</h3><p>Call <a href="tel:{NAP['phone_e164']}">{NAP['phone']}</a> or complete the short quote form. Tell us what work you are having done, your address and when you need access.</p></div></li>
      <li class="process-step"><span class="process-num" aria-hidden="true">2</span><div><h3>We assess the requirements</h3><p>We establish property and site access, the right scaffold type, any access constraints and your timeline. We advise on highway licence requirements if relevant.</p></div></li>
      <li class="process-step"><span class="process-num" aria-hidden="true">3</span><div><h3>You receive a clear quote</h3><p>We aim to respond to all quote requests within one working day. Your quote is clear and no-obligation — no hidden extras.</p></div></li>
      <li class="process-step"><span class="process-num" aria-hidden="true">4</span><div><h3>We erect safely and on time</h3><p>Our CISRS-qualified team installs the agreed scaffold, working around your roofer, builder or site schedule.</p></div></li>
      <li class="process-step"><span class="process-num" aria-hidden="true">5</span><div><h3>We dismantle and leave you tidy</h3><p>Once your work is finished, we return promptly to dismantle and remove all scaffold. Tidy handover — no materials left on site.</p></div></li>
    </ol>
  </div>
</section>

<section class="section hex-texture" id="areas-covered" aria-labelledby="areas-heading">
  <div class="container">
    <h2 id="areas-heading">Areas We Cover in Essex</h2>
    <p>Based in Rayleigh, Axis Scaffolding Ltd provides domestic, residential and commercial scaffolding across Essex, from Southend, Rayleigh and Basildon to Chelmsford, Colchester and Grays, and into East London. Pick your area below, or <a href="/areas">see all areas we cover</a>, and contact us to confirm coverage for your specific location.</p>
    <ul class="area-pills">{all_area_pills()}</ul>
  </div>
</section>

<section class="section section-paper" aria-labelledby="pricing-heading">
  <div class="container">
    <h2 id="pricing-heading">How Much Does Scaffolding Cost in Essex?</h2>
    <p class="direct-answer">Residential scaffolding in Essex typically starts from around &pound;300&ndash;&pound;500 for smaller jobs, rising to &pound;1,500 or more for full roof scaffolds on larger properties.</p>
    <p class="section-intro"><strong>This is indicative guidance, not a quote.</strong> Your actual price depends on the factors below — we confirm it in writing after seeing the job or your photos, and it's free and no-obligation either way.</p>
    <h3>What affects the price?</h3>
    <ul class="pricing-factors">
      <li>Scaffold height and the number of elevations required</li>
      <li>Footprint and overall scaffold size</li>
      <li>Site access — narrow driveways, close neighbours, restricted entry</li>
      <li>Whether a pavement or highway licence is required</li>
      <li>Duration of hire</li>
      <li>Temporary roofing requirement</li>
    </ul>
    <p>We provide free, no-obligation quotations. Call <a href="tel:{NAP['phone_e164']}">{NAP['phone']}</a> or complete the quote form below.</p>
  </div>
</section>

<section class="section section-light hex-texture" aria-labelledby="guides-heading">
  <div class="container">
    <h2 id="guides-heading">Scaffolding Guides for Essex Homeowners and Trades</h2>
    <p class="section-intro">Plain-English answers before you book: what it costs, how scaffold hire works, how to choose a company and what the law requires.</p>
    <div class="services-grid">{"".join(f'<article class="service-card"><h3>{GUIDES_BY_SLUG[g]["title"]}</h3><p>{GUIDES_BY_SLUG[g]["summary"]}</p><a href="/guides/{g}">Read Guide &rarr;</a></article>' for g in ["scaffolding-cost-essex", "scaffolding-hire-essex", "choose-a-scaffolding-company"])}</div>
    <h3 class="guide-more-heading">More scaffolding guides</h3>
    <ul class="guide-more-list">{"".join(f'<li><a href="/guides/{g["slug"]}">{g["title"]}</a></li>' for g in GUIDES if g["slug"] not in ("scaffolding-cost-essex", "scaffolding-hire-essex", "choose-a-scaffolding-company"))}</ul>
    <p class="centered"><a class="btn btn-outline-orange" href="/guides">View all guides &rarr;</a></p>
  </div>
</section>

<section class="section" aria-labelledby="faq-heading">
  <div class="container faq-wrap">
    <h2 id="faq-heading">Frequently Asked Questions</h2>
    {faq_accordion()}
    <p class="centered" style="margin-top:1.5rem;">Need more detail? Read our <a href="/guides">full guides</a> — do you need scaffolding, what it costs, and highway licences explained.</p>
  </div>
</section>

<section class="section section-light" aria-labelledby="quote-heading">
  <div class="container">
    <h2 id="quote-heading">Get a Free Scaffolding Quote</h2>
    {quote_form("home", "Tell us about your project")}
  </div>
</section>

<section class="cta-banner hex-texture">
  <div class="container cta-banner-inner">
    <div>
      <h2>Need Scaffolding in Essex?</h2>
      <p>Free quote &middot; Fast response &middot; CISRS qualified</p>
    </div>
    <div class="hero-cta-row">
      <a class="btn btn-light" href="tel:{NAP['phone_e164']}">{NAP['phone']}</a>
      <a class="btn btn-dark" href="/quote">Request a Quote</a>
    </div>
  </div>
</section>

<section class="connect-section">
  <div class="connect-inner">
    <h2>Connect With Us</h2>
    <p>Follow Axis Scaffolding for project updates, behind-the-scenes content and the latest news from our team across Essex.</p>
    <div class="social-links">
      <a href="https://www.facebook.com/Axisscaffoldingltd/" target="_blank" rel="noopener noreferrer" class="social-card" aria-label="Follow Axis Scaffolding on Facebook">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M22 12.06C22 6.5 17.52 2 12 2S2 6.5 2 12.06c0 5.02 3.66 9.18 8.44 9.94v-7.03H7.9v-2.9h2.54V9.84c0-2.52 1.49-3.92 3.77-3.92 1.09 0 2.23.2 2.23.2v2.47h-1.25c-1.24 0-1.62.77-1.62 1.56v1.87h2.75l-.44 2.9h-2.31V22c4.78-.76 8.44-4.92 8.44-9.94Z"/></svg>
        <span>Facebook</span>
        <small>@Axisscaffoldingltd</small>
      </a>
      <a href="https://www.instagram.com/axis_scaffoldingessex/" target="_blank" rel="noopener noreferrer" class="social-card" aria-label="Follow Axis Scaffolding on Instagram">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.75 2h8.5A5.76 5.76 0 0 1 22 7.75v8.5A5.76 5.76 0 0 1 16.25 22h-8.5A5.76 5.76 0 0 1 2 16.25v-8.5A5.76 5.76 0 0 1 7.75 2Zm0 1.8A3.95 3.95 0 0 0 3.8 7.75v8.5a3.95 3.95 0 0 0 3.95 3.95h8.5a3.95 3.95 0 0 0 3.95-3.95v-8.5a3.95 3.95 0 0 0-3.95-3.95h-8.5Zm8.9 1.35a1.2 1.2 0 1 1 0 2.4 1.2 1.2 0 0 1 0-2.4ZM12 7a5 5 0 1 1 0 10 5 5 0 0 1 0-10Zm0 1.8A3.2 3.2 0 1 0 12 15.2 3.2 3.2 0 0 0 12 8.8Z"/></svg>
        <span>Instagram</span>
        <small>@axis_scaffoldingessex</small>
      </a>
      <a href="https://share.google/F46FyrQwCSKgjuaC5" target="_blank" rel="noopener noreferrer" class="social-card" aria-label="Find Axis Scaffolding on Google">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a7 7 0 0 1 7 7c0 5.03-7 13-7 13S5 14.03 5 9a7 7 0 0 1 7-7Zm0 3.1A3.9 3.9 0 1 0 12 12.9 3.9 3.9 0 0 0 12 5.1Z"/></svg>
        <span>Google</span>
        <small>Leave us a review</small>
      </a>
    </div>
  </div>
</section>
"""


def inner_hero(path_items: list[tuple[str, str]], h1: str, intro: str) -> str:
    return f"""
<section class="inner-hero hex-texture">
  <div class="container">
    {breadcrumb_nav(path_items)}
    <h1>{h1}</h1>
    <p>{intro}</p>
  </div>
</section>
"""


SERVICE_DETAIL: dict[str, dict] = {
    "residential-scaffolding": {
        "h1": "Residential and Domestic Scaffolding in Essex",
        "who_for_detail": "Homeowners across South Essex who need scaffold for a job on their home: extensions, full roof replacements, rendering and major exterior work, or shorter-term access for repairs, painting, guttering, fascias and chimney work on an occupied property.",
        "whats_included": [
            "Site assessment and scaffold design tailored to your property",
            "Installation by CISRS-qualified operatives",
            "Scaffold boards, guardrails and toe boards for safe access",
            "Routine safety checks throughout the hire period",
            "Prompt dismantling and full site clearance on completion",
            "Highway licence application support where a pavement licence is required",
            "Scaffold designed to minimise impact on your property and neighbours",
        ],
        "pricing": "Scaffold for homes in Essex typically costs <strong>£400–£900</strong> for a chimney scaffold, <strong>£650–£1,300</strong> for a single elevation, <strong>£650–£1,300</strong> for a side or rear extension scaffold and <strong>£1,350–£2,600</strong> for a full roof scaffold on a standard semi-detached or detached house. Pricing depends on height, footprint, number of elevations, access, duration and whether a highway licence is needed.",
        "process_steps": [
            ("Tell us about your project", "Call 01702 820468 or complete the quote form with your address, the work being done and your required dates."),
            ("We assess and quote", "We evaluate access, scaffold type, height and any licence requirements. You receive a clear, itemised quote, and we aim to respond within one working day."),
            ("Scaffold is erected", "Our CISRS-qualified team erects to the agreed specification, coordinating with your roofer or builder."),
            ("Works proceed safely", "The scaffold is checked regularly. We can adjust if your project scope changes."),
            ("Dismantling and clear-up", "Once works are complete, we return promptly to dismantle and remove all scaffold materials."),
        ],
        "faqs": [
            ("How much does residential scaffolding cost in Essex?", "For most homes in South Essex, expect £650–£1,300 for a single-elevation scaffold, £400–£900 for a chimney scaffold and £1,350–£2,600 for a full roof scaffold on a standard semi-detached or detached house. We provide itemised, no-obligation quotes."),
            ("Do you notify neighbours before erecting scaffold?", "We recommend homeowners notify immediate neighbours before erection, particularly where scaffold is close to boundaries. We work tidily and efficiently to minimise any inconvenience."),
            ("Do I need a licence for scaffolding on my driveway?", "A licence is only required if scaffold overhangs or occupies a public highway (road or pavement). Scaffold within your private property boundary does not require a licence. We advise on this when we quote."),
            ("How long does it take to erect residential scaffolding?", "Most standard residential scaffolds are erected in half a day to a full day depending on size. We aim to fit your builder or roofer's schedule."),
            ("Will you protect my driveway and garden?", "Yes. Base plates and scaffold boards are used to distribute load. If you have a block-paved or resin driveway, let us know when you enquire so we can plan appropriately."),
        ],
        "cta_label": "Need scaffolding for your home?",
    },
    "commercial-scaffolding": {
        "h1": "Commercial Scaffolding in Essex",
        "who_for_detail": "Builders, principal contractors, developers, property managers and commercial premises including offices, retail units, schools and industrial buildings requiring planned scaffold access.",
        "whats_included": [
            "Pre-contract site survey and scaffold design",
            "Risk assessments and method statements (RAMS) available on request",
            "Installation by CISRS-qualified operatives to TG20 or bespoke design",
            "Bespoke scaffold design for specialised jobs where a standard configuration will not do",
            "Loading bay scaffold integration where materials handling is required",
            "Regular statutory inspections and handover certificates",
            "Long-term hire arrangements to match project programmes",
            "Site communication and coordination with principal contractors",
        ],
        "pricing": "Commercial scaffolding pricing depends on the scale and complexity of the project, duration, access constraints and documentation requirements. We quote competitively for both one-off commercial contracts and ongoing site relationships. Call 01702 820468 to discuss your project and receive a detailed quotation.",
        "process_steps": [
            ("Initial enquiry and site review", "Contact us with your project details, site address and programme. We carry out a site survey to understand access, scale and documentation requirements."),
            ("RAMS and quotation", "We provide risk assessments, method statements and a detailed quotation aligned to your programme."),
            ("Scaffold installation", "CISRS-qualified operatives erect to specification with full handover documentation and a scaffold inspection certificate."),
            ("Programme management", "We check the scaffold regularly and adapt to programme changes. Loading bays can be integrated at any stage."),
            ("Strike and clearance", "Scaffold is struck promptly once your programme allows, with full site clearance and waste removal."),
        ],
        "faqs": [
            ("Do you provide RAMS for commercial scaffolding?", "Yes. Risk assessments and method statements are available for all commercial projects. These can be tailored to your principal contractor's requirements."),
            ("Can you integrate a loading bay into the scaffold?", "Yes. Loading bays for safe materials handling can be incorporated into the scaffold design from the outset or added during the project."),
            ("Do you offer long-term scaffold hire for large developments?", "Yes. We work with developers and contractors on extended programmes. Long-term hire rates and dedicated account management are available — contact us to discuss."),
            ("Are you familiar with working on occupied commercial premises?", "Yes. We are experienced working on occupied retail units, offices and schools where phased access and minimal disruption are priorities."),
        ],
        "cta_label": "Need a scaffold package for your site?",
    },
    "roof-scaffolding": {
        "h1": "Roof Scaffolding in Essex",
        "who_for_detail": "Homeowners and roofing contractors requiring safe scaffold access to pitched or flat roofs for repairs, replacement, chimney work, ridge tiles, guttering or fascia and soffit replacement.",
        "whats_included": [
            "Roof-level scaffold designed for safe access to pitched and flat roofs",
            "Ridge board and eaves-level platforms as required",
            "Full guardrails, toe boards and edge protection",
            "Installation by CISRS-qualified operatives",
            "Safety checks throughout the hire period",
            "Dismantling and site clearance on completion",
        ],
        "pricing": "Roof scaffolding in Essex typically costs <strong>£650–£1,300</strong> for a single-elevation access scaffold, <strong>£1,350–£2,600</strong> for a full-perimeter scaffold on a standard semi-detached or detached house, and <strong>£400–£900</strong> for a chimney scaffold. Hipped roofs, tall properties and difficult access cost more, and a highway licence, where needed, is additional.",
        "process_steps": [
            ("Tell us about the roof job", "Call us or complete the quote form with your address, roof type and the work being carried out. A site visit may be required for complex roofs."),
            ("Quotation", "We confirm the scaffold design, height, number of elevations and any special requirements. You receive a clear, itemised quote."),
            ("Erection", "Our CISRS-qualified operatives erect roof-level scaffold to your roofer's specification, coordinating access around your programme."),
            ("Roofer access", "Your roofing contractor works safely at roof level with full edge protection throughout."),
            ("Dismantling", "Once roofing works are complete, we dismantle and remove all scaffold promptly."),
        ],
        "faqs": [
            ("Do I need scaffold for a roof repair?", "For any work at eaves height or above, scaffold is the safest access method. Work at roof level without proper scaffold creates serious fall risk and is not compliant with HSE guidance. Ladders alone are not adequate for most roof repair jobs."),
            ("Can you scaffold around a chimney?", "Yes. We design and erect chimney scaffolds for repointing, chimney rebuilds, flaunching repair and lead flashing work. Height and access route are assessed at the site visit or from photographs where the job is straightforward."),
            ("How long does roof scaffolding take to erect?", "A standard semi-detached or terraced house roof scaffold can typically be erected in half a day. Larger or more complex setups take a full day or more."),
            ("Do you work with roofing contractors directly?", "Yes. Many roofing contractors in Essex use Axis Scaffolding regularly. If you are a roofer looking for a reliable scaffold supply partner, call us to discuss rates and turnaround times."),
        ],
        "cta_label": "Need roof scaffolding for your project?",
    },
    "temporary-roofing": {
        "h1": "Temporary Roofing in Essex",
        "who_for_detail": "Builders, roofers and homeowners who need to protect an exposed structure from weather while roof replacement or major repair work is underway — typically over winter months or during extended roofing programmes.",
        "whats_included": [
            "Scaffold-supported temporary roof structure over the exposed area",
            "Polycarbonate or sheeted roof panels for weather protection",
            "Full edge protection and safe working platform beneath the structure",
            "Installation by CISRS-qualified operatives",
            "Regular inspections throughout the hire period",
            "Dismantling and removal on completion",
        ],
        "pricing": "Temporary roofing pricing depends on the span, pitch and complexity of the structure required, the duration of protection needed and site access conditions. It is always quoted in conjunction with the underlying scaffold. Call 01702 820468 to discuss your project.",
        "process_steps": [
            ("Describe the project", "Tell us the building type, roof area to be covered, duration and the roofing programme. We assess whether a temporary roof is required."),
            ("Design and quotation", "We design the temporary roof structure in conjunction with the underlying scaffold and provide a combined quotation."),
            ("Installation", "The scaffold and temporary roof are erected together. Your roofer can begin work in a weather-protected environment."),
            ("Works proceed", "Roofing works continue without weather delay. Inspections ensure the structure remains safe throughout."),
            ("Strike", "Both the temporary roof and scaffold are struck and removed once works are complete."),
        ],
        "faqs": [
            ("What is a temporary roof used for?", "A temporary roof is a scaffold-supported weatherproof structure erected over a property where the existing roof has been removed or is substantially open to the elements. It allows roofing works to continue regardless of weather and protects the building and its contents."),
            ("How long can a temporary roof remain in place?", "Temporary roofs can remain in place for the full duration of a roofing project — weeks or months if needed. Regular inspections ensure the structure remains safe and wind-resistant throughout."),
            ("Is a temporary roof always necessary for roof replacement?", "Not always. For straightforward strip-and-re-tile jobs on smaller properties, works can often be completed quickly without temporary weatherproofing. For larger projects, complex roofs or where weather risk is significant, a temporary roof is advisable."),
        ],
        "cta_label": "Need temporary weatherproofing for your roof project?",
    },
    "emergency-scaffolding": {
        "h1": "Emergency Scaffolding in Essex",
        "who_for_detail": "Anyone facing an urgent structural access need — storm-damaged roofs, structural instability, post-incident protection or emergency access requirements that cannot wait for a standard scheduling window.",
        "whats_included": [
            "Priority response for urgent enquiries — call 01702 820468, including out of hours",
            "Rapid site assessment to determine the scaffold required",
            "Same-day or next-day erection where operatives are available",
            "Temporary propping, debris protection and access scaffold as required",
            "Safety checks throughout the emergency hire period",
            "Liaison with loss adjusters or insurers on request",
        ],
        "pricing": "Emergency scaffolding is priced on the specific requirements of each situation. Out-of-hours and same-day attendance may carry a premium. Call 01702 820468 immediately for urgent requirements — we will give you a clear indication of cost and availability.",
        "process_steps": [
            ("Call us immediately", "For emergency scaffolding in Essex, call 01702 820468 directly. Do not use the form for urgent requirements."),
            ("Rapid assessment", "We assess the situation over the phone and, where necessary, attend site to determine what scaffold is required."),
            ("Priority erection", "We prioritise emergency jobs in our scheduling. Same-day or next-day erection where operatives are available."),
            ("Safe access or protection established", "The emergency scaffold provides immediate safe access, temporary protection or structural stabilisation as required."),
            ("Follow-on works", "Once the immediate risk is addressed, we can discuss longer-term scaffold hire for remediation works."),
        ],
        "faqs": [
            ("How quickly can you respond to an emergency?", "We prioritise emergency calls and aim to attend site or arrange erection as quickly as operatives are available. Call 01702 820468 directly — do not rely on the contact form for urgent situations."),
            ("What counts as an emergency scaffolding situation?", "Storm-damaged roofs with exposed structures, partial roof collapse, structural instability following an incident, fire or flood damage requiring safe access, or any situation where delay creates ongoing risk to life or property."),
            ("Do you work with insurance companies on emergency scaffold?", "Yes. We can liaise with loss adjusters and provide documentation to support insurance claims where required."),
        ],
        "cta_label": "Emergency? Call us now:",
        "cta_is_phone": True,
    },
    "dismantling-scaffolding": {
        "h1": "Scaffold Dismantling in Essex",
        "who_for_detail": "Anyone who needs an existing scaffold safely removed and the site left clear — including scaffolds erected by other contractors, scaffolds where the original company is no longer available, and all Axis Scaffolding installations at completion.",
        "whats_included": [
            "Safe dismantling of any scaffold system by CISRS-qualified operatives",
            "Removal of all scaffold materials, boards and fittings",
            "Tidy handover with the site left clear",
            "Works coordinated around your completion programme",
            "We can dismantle scaffolds erected by other contractors",
        ],
        "pricing": "Dismantling costs depend on scaffold size, complexity and site access. For Axis Scaffolding installations, dismantling is included as part of the hire agreement. For third-party scaffold removal, we provide a separate quotation.",
        "process_steps": [
            ("Contact us with details", "Tell us the scaffold size, location and who originally erected it (if known). Photographs help us assess the job remotely."),
            ("Quotation", "We provide a dismantling-only quotation if the scaffold was erected by another contractor."),
            ("Scheduled dismantling", "We attend site on the agreed date and dismantle safely and efficiently."),
            ("Site clearance", "All materials are removed and the site is left tidy."),
        ],
        "faqs": [
            ("Can you dismantle scaffold erected by another company?", "Yes. We dismantle scaffolds erected by other contractors across South Essex. Provide us with details or photographs and we will quote accordingly."),
            ("What if I don't know who erected the scaffold?", "That is not a problem. We assess the scaffold on site and dismantle it safely regardless of origin."),
            ("How quickly can scaffold be dismantled?", "Most domestic scaffolds can be dismantled in half a day. Larger commercial scaffolds take longer. We work to fit your completion programme."),
        ],
        "cta_label": "Need scaffold removed?",
    },
    "loading-bay-scaffolding": {
        "h1": "Loading Bay Scaffolding in Essex",
        "who_for_detail": "Builders and contractors on commercial or residential construction sites who need a safe, structured platform for receiving and distributing materials at height — reducing manual handling risk and improving site efficiency.",
        "whats_included": [
            "Scaffold-integrated loading bay platform designed for your site",
            "Rated and tested for materials loading requirements",
            "Gates, edge protection and safe access routes",
            "Coordination with site logistics and delivery programme",
            "Regular safety inspections throughout the project",
            "Dismantling and removal on strike",
        ],
        "pricing": "Loading bay pricing depends on platform size, load rating, height and integration with the surrounding scaffold. It is normally quoted as part of the wider scaffold package. Call 01702 820468 to discuss your site requirements.",
        "process_steps": [
            ("Describe the site and delivery needs", "Tell us your site, the scaffold scope and what materials you need to receive and distribute at height."),
            ("Design and quotation", "We design a loading bay integrated into the overall scaffold specification and include it in the site quotation."),
            ("Installation", "The loading bay is erected as part of the scaffold, tested and handed over with a scaffold inspection certificate."),
            ("Materials handling", "Deliveries are received and distributed safely at the loading bay throughout the project."),
            ("Strike", "The loading bay and scaffold are dismantled and removed on programme completion."),
        ],
        "faqs": [
            ("What is a loading bay scaffold?", "A loading bay is a scaffold-supported platform with a rated capacity for receiving and distributing materials at height. It typically includes gates, edge protection and a clear access route from the delivery point."),
            ("How much weight can a loading bay scaffold take?", "Rated capacity depends on the design. We specify the load rating at the design stage based on your materials handling requirements."),
            ("Can a loading bay be added to an existing scaffold?", "Yes. Loading bays can be incorporated into an existing scaffold installation where the structure allows. Contact us to arrange a site assessment."),
        ],
        "cta_label": "Need a loading bay for your site?",
    },
    "scaffold-supply-erection": {
        "h1": "Scaffold Supply and Erection in Essex",
        "who_for_detail": "Contractors and homeowners who need a complete, managed scaffold solution from a single point of contact — materials supply, qualified labour and site coordination included.",
        "whats_included": [
            "Supply of all scaffold materials: standards, ledgers, boards, fittings",
            "Erection by CISRS-qualified operatives",
            "Site coordination and programme planning",
            "Scaffold inspection certificate on handover",
            "Regular safety checks throughout the hire period",
            "Dismantling, removal and tidy handover on completion",
        ],
        "pricing": "Full supply-and-erect pricing depends on scaffold scope, materials quantity, duration and site access. We provide transparent, itemised quotations covering materials and labour. Call 01702 820468 or complete the quote form.",
        "process_steps": [
            ("Tell us your requirements", "Describe the project, site address, scaffold scope and programme. We assess materials and labour requirements."),
            ("Itemised quotation", "You receive a quotation covering both materials supply and erection labour — one invoice, one point of contact."),
            ("Delivery and erection", "Materials are delivered to site and the scaffold is erected by our CISRS-qualified team on the agreed date."),
            ("Handover", "We provide a scaffold inspection certificate and handover documentation."),
            ("Strike and removal", "At programme completion, we dismantle, remove all materials and leave the site clear."),
        ],
        "faqs": [
            ("What is the difference between scaffold supply-and-erect and labour-only?", "Supply-and-erect means we provide both the scaffold materials and the qualified operatives to erect them. Labour-only means the client supplies materials and we provide the erection team. Most of our clients use supply-and-erect for simplicity."),
            ("Do you supply scaffold materials for self-erect projects?", "We do not generally supply materials for self-erection. Scaffold erection requires CISRS-qualified operatives for safety and insurance reasons."),
            ("How quickly can you mobilise for a supply-and-erect job?", "Most South Essex jobs can be scheduled within 3–7 working days of quote approval, subject to current workload."),
        ],
        "cta_label": "Need a complete scaffold supply and erection package?",
    },
    # ── "Jobs We Scaffold": job-specific pages. Homeowner price ranges reuse the
    # published /guides/scaffolding-cost-essex figures; timings are the typical
    # industry ranges for each job (not Axis guarantees); safety statements are
    # taken from HSE guidance and linked at the foot of each page.
    "roof-replacement-scaffolding": {
        "h1": "Roof Replacement Scaffolding in Essex",
        "who_for_detail": "Homeowners and roofers re-roofing houses, bungalows and flats across South Essex — full re-roofs, partial re-roofs and re-roofs with new fascias, soffits and guttering.",
        "at_a_glance": [("Typical re-roof on site", "2–5 working days"), ("Scaffold usually up for", "2–4 weeks"), ("Erection", "Half a day to a day"), ("Typical price", "£1,350–£2,600")],
        "whats_included": [
            "Full-perimeter or single-elevation scaffold, designed around your roof",
            "Edge protection at the eaves, with boarded platforms, guardrails and toe boards",
            "A safe place to land tiles and materials at roof level",
            "Scaffold built to suit your roofer's start date",
            "Inspection certificate handed over, with routine checks while the scaffold is up",
            "Prompt strike and clear-up, plus highway licence support where one is needed",
        ],
        "safety": [
            ("Sloping roofs need scaffold", "HSE guidance is that sloping roofs require scaffolding to prevent people or materials falling from the edge, with edge protection at the eaves — to the front and rear on terraced houses."),
            ("Ladders are for minutes, not days", "HSE only accepts secured ladders and roof ladders for jobs lasting minutes. A re-roof is days of work, which is why no reputable roofer will do one from a ladder."),
            ("Every roof is treated as fragile", "HSE says all roofs should be treated as fragile until a competent person confirms they are not — another reason the working platform sits at the eaves, not on the roof."),
            ("Checked while it is up", "A scaffold should be inspected before first use and at least every 7 days after that, and again after bad weather or alteration. We hand over an inspection certificate on every job."),
        ],
        "timeline": "A typical domestic re-roof takes two to five working days on site once the scaffold is up, so the scaffold is normally in place for two to four weeks to allow for weather and snagging. If the roofers overrun, call us early and we will agree how to extend the hire.",
        "pricing": "A full-perimeter scaffold for a re-roof on a standard semi-detached or detached house in Essex typically costs <strong>£1,350–£2,600</strong>. If only one slope or elevation needs access, a single-elevation scaffold is typically <strong>£650–£1,300</strong>. A highway licence, where needed, is an additional cost. Every job is quoted individually after we have assessed it.",
        "photo_slugs": ["project-7", "project-1"],
        "faqs": [
            ("How long does scaffolding stay up for a roof replacement?", "Typically two to four weeks for a standard domestic re-roof: about a day to erect, two to five working days of roofing, and a margin for weather and snagging. Tell us your roofer's dates and we will plan the hire around them."),
            ("Does my roofer arrange the scaffold, or do I?", "Either can. Many roofers ask us directly; homeowners can also book us and pass the details to their roofer. Call " + NAP["phone"] + " with the address and dates."),
            ("Do I need a full-perimeter scaffold for a re-roof?", "If the whole roof is being replaced, access is normally needed at the eaves on every side the roof drains to. If only one slope is being done, a single-elevation scaffold may be enough. We will tell you what the job needs when we assess it."),
            ("Can you erect scaffold over a pavement for my roof job?", "Yes, with a highway licence. The licence is applied for by the scaffolding contractor; see our guide to scaffold licences for Essex Highways and Southend timescales."),
        ],
        "cta_label": "Planning a roof replacement?",
    },
    "solar-panel-scaffolding": {
        "h1": "Solar Panel Scaffolding in Essex",
        "who_for_detail": "Homeowners and solar installers across South Essex who need safe, compliant roof-edge access for installing, inspecting or repairing solar panels.",
        "at_a_glance": [("Typical panel install", "1–3 days on site"), ("Scaffold usually up for", "Days, not weeks"), ("Erection", "Half a day to a day"), ("Typical price", "£650–£1,300")],
        "whats_included": [
            "Scaffold to eaves height on the elevation(s) the panels are going on",
            "Boarded working platform with guardrails and toe boards",
            "Erected to suit your installer's start date",
            "Inspection certificate handed over before use",
            "Struck promptly once the installer has finished roof work",
            "Highway licence support where scaffold is on or over a pavement",
        ],
        "safety": [
            ("Edge protection is required", "HSE guidance is that sloping roofs require scaffolding to prevent people or materials falling from the edge, with edge protection fitted at the eaves."),
            ("Panels take hours or days, not minutes", "HSE only accepts secured ladders and roof ladders for tasks lasting minutes. Carrying and fixing panels and rails is far longer, and heavy, work at the roof edge."),
            ("Assume the roof is fragile", "HSE says all roofs should be treated as fragile until a competent person confirms they are not. A scaffold platform at the eaves keeps people off the roof surface while materials are passed up."),
            ("Inspected before use", "A scaffold should be inspected before first use and at least every 7 days after that. We hand over an inspection certificate on every job."),
        ],
        "timeline": "Most home solar installations take one to three days on site. The scaffold normally goes up shortly before the install date and comes down once the installer has finished roof work, so it is usually in place for days rather than weeks. Give us the install date and we will work back from it.",
        "pricing": "Solar panels on a pitched roof normally need a single-elevation scaffold, which in Essex typically costs <strong>£650–£1,300</strong> depending on height and access. If panels are going on more than one elevation, the price rises with the extra scaffold. A highway licence, where needed, is an additional cost, and we confirm everything in your quote.",
        "photo_slugs": ["project-20"],
        "faqs": [
            ("Do I need scaffolding to install solar panels?", "On a pitched roof, almost always. HSE guidance is that sloping roofs need scaffold edge protection, and a solar install takes far longer than the minutes for which ladders are acceptable."),
            ("Who arranges the scaffold: me or the solar installer?", "Either. Some installers arrange it themselves; you can also book us directly. We work with homeowners and installers — call " + NAP["phone"] + " with the address and install date."),
            ("How long does the scaffold stay up?", "Typically for days rather than weeks: most home installs take one to three days on site. If your installer needs a second visit, tell us and we will agree how long to leave it up."),
            ("Do I need a licence if the scaffold is on my pavement?", "Yes. A licence is required if any scaffold is on or over a public pavement or road. The contractor applies for it, and we will tell you at quotation stage whether your job needs one."),
        ],
        "cta_label": "Booked your solar install?",
    },
    "chimney-scaffolding": {
        "h1": "Chimney Scaffolding in Essex",
        "who_for_detail": "Homeowners, roofers and builders needing safe access to a chimney stack for repointing, flaunching, lead flashing, rebuilds or removal.",
        "at_a_glance": [("Typical repointing job", "1–3 days"), ("Scaffold usually up for", "1–2 weeks"), ("Erection", "Half a day to a day"), ("Typical price", "£400–£900")],
        "whats_included": [
            "A boarded platform and guardrails around the stack, so the work can be done two-handed",
            "Scaffold to roof level on the elevation the stack sits on",
            "Edge protection at the eaves below the stack",
            "Inspection certificate handed over before use",
            "Prompt strike once the repair is finished",
            "Highway licence support where one is needed",
        ],
        "safety": [
            ("Sloping roofs need scaffold", "HSE guidance is that sloping roofs require scaffolding to prevent people or materials falling from the edge, with edge protection at the eaves."),
            ("A ladder is not a work platform", "HSE only accepts secured ladders and roof ladders for tasks lasting minutes. Repointing or rebuilding a stack means hours of two-handed work at height."),
            ("Don't climb on a fragile roof", "HSE says all roofs should be treated as fragile until a competent person confirms they are not. A platform at the stack avoids walking across the roof surface."),
            ("Taller stacks need more planning", "Height and awkward roof pitches can change the scaffold needed. We assess this before quoting so the price reflects the real job."),
        ],
        "timeline": "Chimney repointing typically takes one to three days once the scaffold is up; rebuilds and removals can take longer, up to a week or two including materials. The scaffold is normally up for one to two weeks.",
        "pricing": "A chimney scaffold in Essex typically costs <strong>£400–£900</strong> for a single-stack access platform, usually on a one to two week hire. Taller stacks and difficult access cost more, and a highway licence, where needed, is additional. We confirm the price when we assess the job.",
        "photo_slugs": ["project-5", "project-14"],
        "faqs": [
            ("How much does chimney scaffolding cost in Essex?", "Typically £400–£900 for a single-stack access platform on a one to two week hire. Height, access and any licence can change that, so we quote each job after assessing it."),
            ("Can a roofer repoint a chimney from a ladder?", "For anything more than a few minutes' work, no. HSE only accepts ladders for tasks lasting minutes; repointing and rebuilds need a stable working platform."),
            ("How long will the scaffold need to stay up?", "Normally one to two weeks. Repointing often takes one to three days once access is in place; a rebuild takes longer. Tell us the scope and we will plan the hire."),
            ("Is a chimney scaffold a different thing from a roof scaffold?", "It is smaller. A chimney scaffold gives access to the stack itself, while a full roof scaffold goes around the perimeter for re-roofing. We will advise which your job needs."),
        ],
        "cta_label": "Need access to a chimney?",
    },
    "render-scaffolding": {
        "h1": "Render and Painting Scaffolding in Essex",
        "who_for_detail": "Homeowners, renderers and decorators working on external walls — new render, render repairs, pebbledash removal, masonry paint and exterior decoration.",
        "at_a_glance": [("Typical render job", "4 days to 3 weeks"), ("Scaffold usually up for", "2–4 weeks"), ("Erection", "Half a day to a day"), ("Typical price", "£650–£2,600")],
        "whats_included": [
            "Full-width boarded platforms across the elevation, so the finish can be worked continuously",
            "Guardrails and toe boards at every working lift",
            "Scaffold planned around your renderer's or decorator's schedule",
            "Inspection certificate handed over before use",
            "Prompt strike and clear-up",
            "Highway licence support where one is needed",
        ],
        "safety": [
            ("Work at height needs planning", "The Work at Height Regulations 2005 require work at height to be planned, supervised and carried out by competent people using suitable equipment. A boarded scaffold platform is the collective protection for wall work."),
            ("Both hands free", "Rendering and painting need both hands, which is why a ladder is the wrong tool for anything beyond a small patch."),
            ("Tell us your finish", "Scaffold ties fix to the building. Tell us your renderer's plans before we start so tie positions can be planned around the finish being applied."),
            ("Inspected before use", "A scaffold should be inspected before first use and at least every 7 days after that. We hand over an inspection certificate on every job."),
        ],
        "timeline": "Rendering a house typically takes anywhere from four days for a small elevation to two to three weeks for a large detached house, and cement-based render usually needs 7–14 days to dry before painting. Scaffold is normally in place for two to four weeks; if the job needs to stay up longer for drying, tell us and we will agree it.",
        "pricing": "A single-elevation scaffold for render or painting in Essex typically costs <strong>£650–£1,300</strong>. Wrapping the whole house is typically <strong>£1,350–£2,600</strong>. A highway licence, where needed, is additional, and a longer hire for drying time adds to the cost. We quote each job after assessing it.",
        "photo_slugs": ["project-12", "project-10"],
        "faqs": [
            ("How long does scaffolding need to stay up for rendering?", "Typically two to four weeks. A house render usually takes anything from four days to three weeks, and cement-based render typically needs 7–14 days to dry before painting. Tell us the plan and we will agree the hire."),
            ("Do I need scaffolding for exterior painting?", "For anything above a ladder's reach and more than a small patch, yes. Painting a full elevation needs a stable platform with both hands free."),
            ("How much does render scaffolding cost?", "Typically £650–£1,300 for a single elevation and £1,350–£2,600 for a whole house in Essex, plus any licence cost. Longer hires cost more."),
            ("Will the scaffold ties mark my walls?", "Ties fix to the building, so tell us what finish is going on. We will plan the positions with your renderer or decorator."),
        ],
        "cta_label": "Rendering or painting your home?",
    },
    "extension-loft-scaffolding": {
        "h1": "Extension and Loft Conversion Scaffolding in Essex",
        "who_for_detail": "Homeowners and builders running house extensions, loft conversions and dormer builds who need scaffold for the full build, from walls to roof.",
        "at_a_glance": [("Typical build", "6–12+ weeks"), ("Scaffold usually up for", "4–8 weeks"), ("Erection", "Half a day to a day, longer for large runs"), ("Typical price", "£650–£1,300")],
        "whats_included": [
            "Side, rear or full scaffold designed around the extension or dormer",
            "Edge protection and boarded lifts up to eaves height and above",
            "A loading platform where materials need to reach roof level",
            "Alterations as the build progresses",
            "Inspection certificate handed over, with routine checks through the hire",
            "Highway licence support where one is needed",
        ],
        "safety": [
            ("Roof work needs edge protection", "HSE guidance is that sloping roofs require scaffolding to prevent people or materials falling from the edge, with edge protection at the eaves."),
            ("Planned work at height", "The Work at Height Regulations 2005 require work at height to be planned, supervised and carried out by competent people with suitable equipment. On a build, that applies to every trade."),
            ("Long hires need regular checks", "A scaffold should be inspected before first use, at least every 7 days, and after bad weather or alteration. That matters most on a multi-week build."),
            ("Tell us the build stages", "Scaffold often needs altering as walls rise or a dormer goes in. Tell us the programme so we can plan the alterations."),
        ],
        "timeline": "Scaffold for an extension is typically up for four to eight weeks, and a whole loft conversion typically takes six to twelve weeks or more depending on type. Tell us your builder's programme and we will plan the erection, any alterations and the strike around it.",
        "pricing": "Scaffold for a house extension in Essex typically costs <strong>£650–£1,300</strong> for a side or rear scaffold for the first hire period, with extra weeks typically adding £50–£150 each. Loft conversions that need a full wrap, or builds that run longer, cost more. A highway licence, where needed, is additional. We quote each job after assessing it.",
        "photo_slugs": ["project-13", "project-6"],
        "faqs": [
            ("How long does scaffolding stay up for an extension?", "Typically four to eight weeks, depending on how quickly the build progresses. Tell us your builder's programme and we will plan the hire."),
            ("Do I need scaffolding for a loft conversion?", "Yes. Loft conversions involve roof-level work, so edge protection and a safe platform are needed, plus somewhere to land materials. We will tell you what your build needs."),
            ("Can the scaffold be altered during the build?", "Yes. Walls rise and dormers go in, so alterations are normal. Tell us early when your builder needs a change."),
            ("How much does extension scaffolding cost?", "Typically £650–£1,300 for a side or rear scaffold for the first hire period, with extra weeks typically £50–£150 each, plus any licence cost. Longer hires and full wraps cost more."),
        ],
        "cta_label": "Planning an extension or loft conversion?",
    },
    "industrial-scaffolding": {
        "h1": "Industrial Scaffolding in Essex",
        "who_for_detail": "Builders, contractors, property managers and business owners who need scaffold on industrial units, warehouses and workshops, whether for roof and cladding work, refurbishment, maintenance or an extension.",
        "at_a_glance": [("Pricing", "Quoted individually after a site survey"), ("Paperwork", "RAMS available on request"), ("Inspection", "Certificate at handover, then at least weekly"), ("Programme", "Planned erection and strike dates")],
        "whats_included": [
            "Pre-contract site survey and scaffold design for the building, not a guess",
            "Risk assessments and method statements (RAMS) available on request",
            "Installation by CISRS-qualified operatives",
            "Loading bays where materials must be landed at height",
            "Scaffold inspection certificate at handover, with routine checks through the hire",
            "Long-term hire to match your programme, with alterations as the job progresses",
            "Bespoke scaffold design for specialised jobs where a standard configuration will not do",
            "Emergency calls taken out of hours",
        ],
        "safety": [
            ("Planned, supervised, competent", "The Work at Height Regulations 2005 require work at height to be properly planned, supervised and carried out by competent people, after the risks are assessed. A scaffold built for the building and its loads is part of that plan."),
            ("Inspected on completion and at least weekly", "HSE says the law requires inspection of scaffolding from which a person might fall 2 metres or more, with a report by a competent person on completion and at least weekly after that, and after bad weather or any modification."),
            ("Assume the roof is fragile", "HSE says all roofs should be treated as fragile until a competent person has confirmed they are not, and that no sheeted roof, ridge or purlin should be assumed to support a person's weight. Industrial roofs are often sheeted, so access is planned from outside and below."),
            ("Paperwork your site manager expects", "RAMS are available on request and can be tailored to your principal contractor's requirements. Tell us your site rules when you enquire."),
        ],
        "timeline": "Industrial scaffolds are planned to your programme: we agree erection, any alterations and the strike date up front. Smaller scaffolds on a unit go up in a day or two; larger or complex runs take longer, and we confirm this after the survey.",
        "pricing": "Industrial scaffolding is priced individually. Size, height, access, loading, duration and documentation vary too much for a standard figure, so we survey the site and give you a clear, itemised quotation.",
        "photo_slugs": ["project-19", "project-2"],
        "process_steps": [
            ("Tell us about the site", "Call 01702 820468 or send the site address, the work being done and your programme."),
            ("Survey and design", "We visit, assess access, height and loading, and design the scaffold. RAMS are provided on request."),
            ("Quotation", "You receive a clear, itemised quotation aligned to your programme."),
            ("Erection and handover", "CISRS-qualified operatives erect to specification and hand over an inspection certificate."),
            ("Checks, alterations and strike", "The scaffold is checked through the hire, altered as the job progresses and struck on the agreed date."),
        ],
        "faqs": [
            ("Do you provide industrial scaffolding in Essex?", "Yes. We provide scaffold access for industrial buildings, including units, warehouses and workshops, across Essex. Call " + NAP["phone"] + " with the site address."),
            ("Do you provide RAMS for industrial jobs?", "Yes. Risk assessments and method statements are available on request and can be tailored to your principal contractor's requirements."),
            ("How is industrial scaffolding priced?", "Individually, after a site survey. There is no standard rate because size, height, access, loading and duration vary so much."),
            ("How often is an industrial scaffold inspected?", "HSE says a scaffold from which a person might fall 2 metres or more needs inspecting on completion and at least weekly, and after bad weather or modification. We hand over an inspection certificate and check the scaffold routinely through the hire."),
            ("Can you design a scaffold for an unusual industrial job?", "Yes, for specialised jobs where a standard scaffold will not do, we can provide a bespoke design. Standard jobs do not need one."),
        ],
        "cta_label": "Planning scaffold for an industrial site?",
        "cta_is_phone": True,
    },
    "access-specialist-scaffolding": {
        "h1": "Access and Specialist Scaffolding in Essex",
        "who_for_detail": "Homeowners, trades and businesses whose job does not suit a standard scaffold: restricted access, a shopfront or pavement, a walkway or handrail, access to a roof or around an unusual structure, or any one-off brief.",
        "at_a_glance": [("Best for", "Awkward, restricted or one-off access"), ("Design", "Bespoke for specialised jobs"), ("Paperwork", "Inspection certificate; RAMS on request"), ("Pricing", "Quoted after we assess the job")],
        "whats_included": [
            "A site assessment of access, height, ground and what the scaffold must carry",
            "Bespoke scaffold design where a standard configuration will not do",
            "Shopfront and pavement access, with highway licence support where one is needed",
            "Walkways, handrails and stair access for people to reach work areas",
            "Roof access for solar installation, roofing and chimney work",
            "Loading bays and temporary roofs where the job needs them",
            "Installation by CISRS-qualified operatives, with an inspection certificate at handover",
        ],
        "safety": [
            ("Plan the access first", "The Work at Height Regulations 2005 require work at height to be properly planned, supervised and carried out by competent people. For awkward jobs the planning is most of the job."),
            ("Inspected on completion and at least weekly", "HSE says a scaffold from which a person might fall 2 metres or more needs a report by a competent person on completion and at least weekly, and after bad weather or modification."),
            ("Edge protection on roofs", "HSE says sloping roofs require scaffolding to prevent people or materials falling from the edge, with edge protection at the eaves."),
            ("Pavement scaffolds need a licence", "Scaffold on or over a pavement needs a licence from the highway authority, applied for by the contractor: Essex Highways, Southend-on-Sea City Council or Thurrock Council depending on where the job is."),
        ],
        "timeline": "Specialist jobs vary, so we give timings after we have assessed the job. Tell us the date you need access by and what the scaffold must do, and we will say what is possible.",
        "pricing": "Access and specialist scaffolding is priced individually once we have assessed access, height and duration, because no two specialised jobs are the same.",
        "photo_slugs": ["project-4", "project-18", "project-3"],
        "process_steps": [
            ("Describe the job", "Call 01702 820468 or send photos and the address. Tell us what needs access and by when."),
            ("We assess", "We look at access, ground, height and loading, and decide whether a standard scaffold will do or a bespoke design is needed."),
            ("Clear quote", "You receive an itemised, no-obligation quote."),
            ("Built and handed over", "CISRS-qualified operatives erect the scaffold and hand over an inspection certificate."),
            ("Checked and struck", "The scaffold is checked through the hire and dismantled when you finish."),
        ],
        "faqs": [
            ("What is access scaffolding?", "Scaffold that gives people a safe working platform and a safe way up to reach work at height. Most house and commercial scaffolds are access scaffolds."),
            ("What counts as specialist scaffolding?", "Jobs where a standard scaffold will not do: restricted access, shopfronts and pavements, walkways and handrails, access around an unusual structure, or a one-off brief. Specialised jobs can have a bespoke design."),
            ("Do you offer bespoke scaffold designs?", "Yes, for specialised jobs only. Standard jobs use standard configurations and do not need a bespoke design."),
            ("Can you scaffold a shopfront or a pavement?", "Yes, with a highway licence where scaffold is on or over the pavement. The contractor applies for the licence and we will tell you at quotation stage whether you need one."),
            ("Can you send someone to assess an awkward job?", "Yes. Call " + NAP["phone"] + " or send photos and the address, and we will tell you what the job needs."),
        ],
        "cta_label": "Got an awkward or specialised job?",
    },
}


# Contextual guide links per service page (one short sentence in the main content).
SERVICE_RELATED_GUIDES: dict[str, list[str]] = {
    "emergency-scaffolding": ["emergency-scaffolding-storm-damage", "how-long-does-scaffolding-stay-up"],
    "residential-scaffolding": ["do-i-need-scaffolding", "safe-scaffold-homeowner-checklist", "scaffolding-cost-essex"],
    "commercial-scaffolding": ["commercial-industrial-scaffolding-essex", "scaffold-inspection-requirements"],
    "industrial-scaffolding": ["commercial-industrial-scaffolding-essex", "scaffold-inspection-requirements"],
    "roof-scaffolding": ["scaffolding-for-roof-and-solar-work", "how-long-does-scaffolding-stay-up"],
    "roof-replacement-scaffolding": ["scaffolding-for-roof-and-solar-work", "scaffolding-cost-essex"],
    "solar-panel-scaffolding": ["scaffolding-for-roof-and-solar-work", "how-long-does-scaffolding-stay-up"],
    "chimney-scaffolding": ["scaffolding-cost-essex", "types-of-scaffolding"],
    "render-scaffolding": ["how-long-does-scaffolding-stay-up", "highway-licence-scaffolding"],
    "extension-loft-scaffolding": ["do-i-need-scaffolding", "highway-licence-scaffolding"],
    "temporary-roofing": ["emergency-scaffolding-storm-damage", "types-of-scaffolding"],
    "access-specialist-scaffolding": ["types-of-scaffolding", "scaffold-inspection-requirements"],
    "scaffold-supply-erection": ["scaffolding-hire-essex", "choose-a-scaffolding-company"],
    "loading-bay-scaffolding": ["commercial-industrial-scaffolding-essex"],
    "dismantling-scaffolding": ["how-long-does-scaffolding-stay-up", "safe-scaffold-homeowner-checklist"],
}


def service_detail_body(service: dict) -> str:
    slug = service["slug"]
    detail = SERVICE_DETAIL.get(slug, {})
    path = [("Home", "/"), ("Services", "/services"), (service["name"], f"/services/{slug}")]

    h1 = detail.get("h1", f"{service['name']} in Essex")
    who_for = detail.get("who_for_detail", service.get("who_for", ""))
    whats_included = detail.get("whats_included", [])
    pricing_text = detail.get("pricing", "")
    process_steps = detail.get("process_steps", [])
    # Service-specific FAQs plus a small, curated selection from the
    # general FAQ set (see SERVICE_GENERAL_FAQ_SLUGS) — one relevant
    # accordion, not the whole FAQ database dumped on every page.
    faqs = service_faqs(slug)
    # Phase H PR H2: exactly one guide link per service page, per the fixed
    # SERVICE_TO_GUIDE_SLUG mapping — no blanket "read our guides" link,
    # no guide for services the mapping doesn't cover (see its docstring).
    related_guides = list(SERVICE_RELATED_GUIDES.get(slug, []))
    legacy_guide = SERVICE_TO_GUIDE_SLUG.get(slug)
    if legacy_guide and legacy_guide not in related_guides:
        related_guides.append(legacy_guide)
    guide_link_html = ""
    if related_guides:
        links = [f'<a href="/guides/{g}">{GUIDES_BY_SLUG[g]["title"]}</a>' for g in related_guides]
        joined = links[0] if len(links) == 1 else ", ".join(links[:-1]) + " and " + links[-1]
        guide_link_html = f'<p class="centered" style="margin-top:1.5rem;">Related guides: {joined}.</p>'
    cta_label = detail.get("cta_label", f"Need {service['name'].lower()}?")
    cta_is_phone = detail.get("cta_is_phone", False)

    included_html = "".join(f"<li>{item}</li>" for item in whats_included) if whats_included else ""
    steps_html = "".join(
        f'<li class="process-step"><span class="process-num" aria-hidden="true">{i+1}</span><div><h3>{title}</h3><p>{desc}</p></div></li>'
        for i, (title, desc) in enumerate(process_steps)
    )
    faq_html = "".join(
        f"""<div class="faq-item"><button class="faq-question" id="sfaq-btn-{idx}" aria-expanded="{'true' if idx==0 else 'false'}" aria-controls="sfaq-panel-{idx}">{q}</button><div class="faq-answer" id="sfaq-panel-{idx}" role="region" aria-labelledby="sfaq-btn-{idx}" {'style="display:block;"' if idx==0 else ''}><p>{a}</p></div></div>"""
        for idx, (q, a) in enumerate(faqs)
    )

    if cta_is_phone:
        cta_buttons = f'<a class="btn btn-primary" href="tel:{NAP["phone_e164"]}">{NAP["phone"]}</a><a class="btn btn-outline" href="/quote">Request a Quote</a>'
    else:
        cta_buttons = f'<a class="btn btn-light" href="tel:{NAP["phone_e164"]}">{NAP["phone"]}</a><a class="btn btn-dark" href="/quote">Request a Quote</a>'

    photo_slugs = detail.get("photo_slugs")
    if photo_slugs:
        by_slug = {**{p["slug"]: p for p in PROJECTS}, **EXTRA_PAGE_PHOTOS}
        related = [by_slug[x] for x in photo_slugs if x in by_slug]
    else:
        related = [p for p in PROJECTS if p["service_slug"] == slug][:3]

    glance_html = ""
    if detail.get("at_a_glance"):
        glance_html = '<section class="glance-strip"><div class="container"><ul class="glance-grid">' + "".join(
            f'<li class="glance-card"><span class="glance-label">{label}</span><strong class="glance-value">{value}</strong></li>'
            for label, value in detail["at_a_glance"]
        ) + '</ul><p class="glance-note">Typical figures for this type of job. Your quote confirms the real ones.</p></div></section>'
    safety_html = ""
    if detail.get("safety"):
        safety_html = f"""
<section class="section section-dark hex-texture">
  <div class="container">
    <h2>Safety and Regulations</h2>
    <p class="section-intro">What the rules say about this job, and how a properly built scaffold meets them.</p>
    <div class="decision-grid">{"".join(f'<div class="decision-card"><h3>{t}</h3><p>{d}</p></div>' for t, d in detail["safety"])}</div>
    <p class="source-note">Sources: <a href="https://www.hse.gov.uk/construction/safetytopics/roofwork.htm" target="_blank" rel="noopener">HSE &mdash; roof work</a> &middot; <a href="https://www.hse.gov.uk/construction/faq-scaffold.htm" target="_blank" rel="noopener">HSE &mdash; scaffolding</a> &middot; <a href="https://www.legislation.gov.uk/uksi/2005/735/contents" target="_blank" rel="noopener">Work at Height Regulations 2005</a></p>
  </div>
</section>
"""
    timeline_html = ""
    if detail.get("timeline"):
        timeline_html = f"""
<section class="section section-light hex-texture">
  <div class="container">
    <h2>How Long Does It Take?</h2>
    <p class="direct-answer">{detail["timeline"]}</p>
  </div>
</section>
"""
    siblings = ""
    if slug in SERVICES_BY_SLUG and slug in SERVICE_GROUPS_BY_KEY["jobs"]["slugs"]:
        sib = [x for x in SERVICE_GROUPS_BY_KEY["jobs"]["slugs"] if x != slug]
        siblings = '<section class="section hex-texture"><div class="container"><h2>Other Jobs We Scaffold</h2><ul class="area-pills">' + "".join(
            f'<li><a class="area-pill-link" href="/services/{x}">{SERVICES_BY_SLUG[x]["name"]}</a></li>' for x in sib
        ) + '</ul></div></section>'

    # Where a real, tagged project photo exists for this service, "Who Is
    # This For?" becomes a split-grid with that photo — real proof reaches
    # the visitor in the first content section, not buried after five
    # stacked text blocks. Where no photo is tagged (4 of 9 services), the
    # section stays plain text rather than borrowing an unrelated image.
    proof_photo = related[0] if related else None
    if proof_photo:
        proof_srcset = _project_srcset(proof_photo["slug"], proof_photo["w"])
        who_for_section = f"""
<section class="section section-light">
  <div class="container split-grid">
    <div>
      <h2>Who Is This For?</h2>
      <p>{who_for}</p>
    </div>
    <div>
      <img src="/images/{proof_photo['slug']}.webp" srcset="{proof_srcset}" sizes="(max-width: 900px) 100vw, 50vw"
           alt="{proof_photo['label']}{(' in ' + proof_photo['location']) if proof_photo.get('location') else ''}, Essex — real Axis Scaffolding project photograph"
           width="{proof_photo['w']}" height="{proof_photo['h']}" loading="lazy" decoding="async" class="rounded-image proof-photo">
    </div>
  </div>
</section>
"""
    else:
        who_for_section = f"""
<section class="section section-light hex-texture">
  <div class="container">
    <h2>Who Is This For?</h2>
    <p>{who_for}</p>
  </div>
</section>
"""

    return (
        inner_hero(path, h1, f"{service['summary']} Free, no-obligation quotes — call {NAP['phone']} or complete the form below.")
        + glance_html
        + who_for_section
        + (f"""
<section class="section hex-texture">
  <div class="container">
    <h2>What&rsquo;s Included</h2>
    <ul class="usp-list">{included_html}</ul>
  </div>
</section>
""" if included_html else "")
        + safety_html
        + timeline_html
        + (f"""
<section class="section section-light hex-texture">
  <div class="container">
    <h2>Pricing</h2>
    <p class="direct-answer">{pricing_text}</p>
  </div>
</section>
""" if pricing_text else "")
        + (f"""
<section class="section hex-texture">
  <div class="container">
    <h2>How It Works</h2>
    <ol class="process-steps">{steps_html}</ol>
  </div>
</section>
""" if steps_html else "")
        + (f"""
<section class="section section-light">
  <div class="container faq-wrap">
    <h2>Frequently Asked Questions</h2>
    {faq_html}{guide_link_html}
  </div>
</section>
""" if faq_html else (f'<section class="section section-light"><div class="container">{guide_link_html}</div></section>' if guide_link_html else ""))
        + (lambda more_projects=related[1:] if proof_photo else related: f"""
<section class="section section-dark">
  <div class="container">
    <h2>Related Projects</h2>
    <p class="section-intro">Real {service['name'].lower()} completed by Axis.</p>
    <div class="projects-grid">{"".join(project_card(p) for p in more_projects)}</div>
    <p class="centered"><a class="btn btn-outline-orange" href="/gallery">View All Projects &rarr;</a></p>
  </div>
</section>
""" if (related[1:] if proof_photo else related) else "")()
        + siblings
        + f"""
<section class="section hex-texture">
  <div class="container">
    <h2>Areas We Cover</h2>
    <p class="section-intro">Based in Rayleigh, providing {service['name'].lower()} across South Essex.</p>
    <ul class="area-pills">{area_pills()}</ul>
  </div>
</section>
"""
        + f"""
{review_strip("general")}
<section class="cta-banner hex-texture">
  <div class="container cta-banner-inner">
    <div>
      <h2>{cta_label}</h2>
      <p>CISRS qualified &middot; Fully insured &middot; Free quotes &middot; South Essex</p>
    </div>
    <div class="hero-cta-row">{cta_buttons}</div>
  </div>
</section>
"""
    )


AREA_DATA: dict[str, dict] = {
    "Benfleet": {
        "slug": "benfleet",
        "postcode": "SS7",
        "desc": "Scaffolding in Benfleet, Essex — residential, roof and commercial access by Axis Scaffolding Ltd. CISRS qualified. Free quotes — call 01702 820468.",
        "intro": "Axis Scaffolding Ltd provides residential, commercial and roof scaffolding in Benfleet, SS7. Based in nearby Rayleigh, we cover Benfleet and surrounding villages including Thundersley, Hadleigh and Canvey Island.",
        "housing": "Benfleet is predominantly a residential area with a mix of 1930s–1970s semi-detached and detached homes along roads such as Kents Hill Road, Vicarage Hill and the estates around Cemetery Corner. Many of these properties are reaching an age where roof replacements, chimney repointing and full exterior renders are common projects — all of which require scaffold access.",
        "typical_projects": "Typical scaffolding jobs in Benfleet include full roof replacements on detached and semi-detached houses, chimney scaffold for repointing and rebuild, single-elevation scaffold for fascia, soffit and guttering replacement, rendering scaffold for properties with pebbledash or sand-and-cement renders, and extension scaffold for rear and side additions.",
        "access": "Most residential streets in Benfleet are standard residential width with adequate access for a scaffold lorry. Properties along Kents Hill Road and on the Benfleet Hill area can require additional planning due to the slope and narrower road widths. We assess access at the site visit or from photographs before committing.",
        "nearby": ["Thundersley", "Hadleigh", "Canvey Island", "Rayleigh", "Leigh-on-Sea"],
    },
    "Canvey Island": {
        "slug": "canvey-island",
        "postcode": "SS8",
        "desc": "Scaffolding in Canvey Island, Essex — domestic, residential and commercial by Axis Scaffolding Ltd. CISRS qualified. Free quotes — call 01702 820468.",
        "intro": "Axis Scaffolding Ltd provides scaffolding services across Canvey Island, SS8. We cover the whole island including the seafront, residential estates and commercial areas from our Rayleigh base.",
        "housing": "Canvey Island has a dense residential character with a high proportion of bungalows, semi-detached houses and some larger detached properties. The flat terrain and largely standard street widths make scaffold access straightforward in most areas. Properties along Furtherwick Road, Long Road and the seafront streets are typical of the housing stock we work on regularly.",
        "typical_projects": "Common scaffolding jobs on Canvey Island include bungalow roof scaffolding (often requiring full perimeter access at a lower working height), chimney scaffold, render scaffold for properties with older pebbledash or Tyrolean finishes, and domestic maintenance scaffold for fascia and guttering replacement. Commercial scaffolding on the High Street and retail parade areas is also undertaken.",
        "access": "Canvey Island is accessed across the bridge and causeway, which we factor into scheduling. Most residential streets have good lorry access. Some bungalow plots with rear extensions or conservatories require careful scaffold planning to allow access around the full perimeter.",
        "nearby": ["Benfleet", "Hadleigh", "South Benfleet", "Thundersley"],
    },
    "Rayleigh": {
        "slug": "rayleigh",
        "postcode": "SS6",
        "desc": "Scaffolding in Rayleigh, Essex — residential, commercial and roof access by Axis Scaffolding Ltd. Local, CISRS qualified. Free quotes — call 01702 820468.",
        "intro": "Axis Scaffolding Ltd is based in Rayleigh, SS6 — making us the most local scaffolding company available for residential and commercial projects in the town.",
        "housing": "Rayleigh has a varied housing stock from Victorian and Edwardian terraces in the town centre area to post-war semi-detached and detached houses across the residential estates of Downhall Park, Rawreth and London Road. The older housing stock in particular generates steady demand for roof replacement, chimney repair and rendering scaffold.",
        "typical_projects": "Being locally based, we undertake a high volume of work in Rayleigh itself — full roof scaffolding, extension scaffold, render scaffold, chimney access and domestic maintenance scaffold. Commercial scaffolding on the High Street and in the industrial areas around Arterial Road is also a regular part of our work.",
        "access": "As locals, we have detailed knowledge of access points, parking restrictions and narrow streets throughout Rayleigh. The High Street area and some older residential streets require early-morning access or prior arrangement with the council for scaffold on pavements.",
        "nearby": ["Wickford", "Hockley", "Rochford", "Benfleet", "Chelmsford"],
    },
    "Southend-on-Sea": {
        "slug": "southend",
        "postcode": "SS1–SS2",
        "desc": "Scaffolding in Southend-on-Sea, Essex — residential, commercial and emergency access by Axis Scaffolding Ltd. CISRS qualified. Free quotes — call 01702 820468.",
        "intro": "Axis Scaffolding Ltd provides scaffolding across Southend-on-Sea, covering SS1, SS2 and surrounding areas. We handle domestic repairs, full residential roof scaffolding and commercial projects across the borough.",
        "housing": "Southend has a diverse housing stock including Victorian and Edwardian terraces close to the seafront and town centre, 1930s and post-war semi-detached houses in Leigh, Thorpe Bay and Eastwood, and a significant number of purpose-built flats. The older housing stock along roads such as Hamlet Court Road, Eastern Esplanade and in the Westcliff area generates regular demand for roof and chimney scaffold.",
        "typical_projects": "Roof scaffold for terraced and semi-detached houses, chimney scaffold in the older parts of town, render scaffold for Victorian and Edwardian properties, flat-roof scaffold for commercial and mixed-use buildings, and emergency scaffolding for storm-damaged roofs following sea-facing weather events.",
        "access": "Southend has a mix of good and restricted access. Seafront and town centre locations may require highway licences where scaffold extends over pavements. We advise on licence requirements as part of the quoting process. Residential streets in Westcliff, Leigh and Thorpe Bay generally have good lorry access.",
        "nearby": ["Leigh-on-Sea", "Rochford", "Rayleigh", "Benfleet"],
    },
    "Basildon": {
        "slug": "basildon",
        "postcode": "SS13–SS16",
        "desc": "Scaffolding in Basildon, Essex — residential, commercial and roof access by Axis Scaffolding Ltd. CISRS qualified. Free quotes — call 01702 820468.",
        "intro": "Axis Scaffolding Ltd covers Basildon and the surrounding areas including Laindon, Pitsea, Billericay and Wickford. We provide residential, commercial and emergency scaffolding across the SS13–SS16 postcode area.",
        "housing": "Basildon's housing stock reflects its origins as a post-war new town — a large proportion of properties are 1950s–1970s semi-detached and terraced houses across the Fryerns, Kingswood, Lee Chapel and Vange areas. These properties are now of an age where full roof replacements, chimney repairs and window and render projects are commonplace.",
        "typical_projects": "Full roof scaffold on post-war semi-detached and terraced houses, chimney scaffold, render scaffold for 1960s and 1970s properties with original pebbledash, extension scaffold across residential estates, and commercial scaffolding on Basildon town centre and the business parks around the A127.",
        "access": "Basildon's planned street layout generally provides good lorry access across most residential areas. Some of the earlier estate roads with parking areas close to boundaries require careful positioning.",
        "nearby": ["Wickford", "Benfleet", "Rayleigh", "Chelmsford"],
    },
    "Chelmsford": {
        "slug": "chelmsford",
        "postcode": "CM1–CM3",
        "desc": "Scaffolding in Chelmsford, Essex — residential, roof and commercial by Axis Scaffolding Ltd. CISRS qualified. Free quotes — call 01702 820468.",
        "intro": "Axis Scaffolding Ltd covers Chelmsford and surrounding villages including Galleywood, Sandon and Springfield. We provide residential and commercial scaffolding across the CM1 and CM2 postcode areas.",
        "housing": "Chelmsford has a mix of Victorian and Edwardian terraces in the city centre and inner suburbs, 1930s–1970s semi-detached and detached houses in areas such as Moulsham, Galleywood and Writtle, and more modern developments. The city's growth has created demand across all housing types for scaffold access.",
        "typical_projects": "Roof scaffold for detached and semi-detached houses, chimney scaffold for Victorian and Edwardian properties, extension scaffold for growing families, render and cladding scaffold for commercial and residential refurbishment, and commercial scaffolding around the city centre and business parks.",
        "access": "The city centre has parking and access restrictions that require early scheduling and, in some cases, highway licences for scaffold over pavements. Residential areas generally have good access. We confirm access requirements at the quotation stage.",
        "nearby": ["Rayleigh", "Wickford", "Basildon", "Rochford", "Hockley"],
    },
    "Wickford": {
        "slug": "wickford",
        "postcode": "SS11–SS12",
        "desc": "Scaffolding in Wickford, Essex — residential, roof and commercial access by Axis Scaffolding Ltd. CISRS qualified. Free quotes — call 01702 820468.",
        "intro": "Axis Scaffolding Ltd covers Wickford and surrounding villages from our Rayleigh base. We provide residential, domestic and commercial scaffolding across SS11 and SS12.",
        "housing": "Wickford is a predominantly residential market town with a mix of 1930s–1970s semi-detached and detached houses, particularly in the Runwell Road, Market Road and Nevendon areas. New developments on the outskirts are also active.",
        "typical_projects": "Full roof scaffold for residential properties, chimney access, render scaffold for older housing stock, domestic maintenance scaffold, and commercial scaffolding on the High Street and retail areas.",
        "access": "Most residential streets in Wickford have good lorry access. The High Street area may require early morning access and highway licences for scaffold over footpaths.",
        "nearby": ["Rayleigh", "Basildon", "Chelmsford", "Hockley"],
    },
    "Hadleigh": {
        "slug": "hadleigh",
        "postcode": "SS7",
        "desc": "Scaffolding in Hadleigh, Essex — domestic, residential and commercial by Axis Scaffolding Ltd. CISRS qualified. Free quotes — call 01702 820468.",
        "intro": "Axis Scaffolding Ltd provides scaffolding in Hadleigh, SS7. Our Rayleigh base means we are close to Hadleigh for fast response on domestic, residential and commercial scaffold requirements.",
        "housing": "Hadleigh has a mix of pre-war properties along the London Road and Chapel Lane areas, together with post-war semi-detached and detached houses across the residential streets between Hadleigh and Thundersley. Properties on the hillside around Castle Lane often require careful access planning due to gradient and restricted road widths.",
        "typical_projects": "Chimney and roof scaffold on older properties along London Road, residential roof replacement scaffold, render scaffold for 1930s and post-war properties, domestic maintenance scaffold for fascia and guttering, and occasional commercial scaffold on the High Street.",
        "access": "The hilly terrain in parts of Hadleigh, particularly around Castle Lane and the Scrub Lane area, can require additional planning. Lorry access is generally good in the flat residential areas.",
        "nearby": ["Benfleet", "Thundersley", "Leigh-on-Sea", "Canvey Island"],
    },
    "Leigh-on-Sea": {
        "slug": "leigh-on-sea",
        "postcode": "SS9",
        "desc": "Scaffolding in Leigh-on-Sea, Essex — residential, roof and domestic access by Axis Scaffolding Ltd. CISRS qualified. Free quotes — call 01702 820468.",
        "intro": "Axis Scaffolding Ltd covers Leigh-on-Sea across the SS9 postcode, from the Old Town area to Eastwood and Belfairs. We provide residential, domestic and commercial scaffolding throughout.",
        "housing": "Leigh-on-Sea has a particularly varied housing stock. Old Town Leigh contains Victorian fishermen's cottages and historic buildings that often require specialist scaffold approaches due to their age and tight access. The Broadway and surrounding streets have a mix of Edwardian and inter-war properties. Belfairs and Eastwood have predominantly post-war semi-detached and detached houses.",
        "typical_projects": "Old Town Leigh chimney and roof scaffold on historic properties (sometimes requiring highway licences for tight street access), residential roof scaffold across Leigh Hill and the Broadway area, render scaffold for Victorian and Edwardian properties, domestic maintenance scaffold, and commercial scaffolding on The Broadway.",
        "access": "Old Town Leigh has some of the most restricted access we encounter in South Essex — narrow roads, historic buildings and close neighbours require careful planning. We always assess these jobs in detail before committing. The residential streets in Belfairs and Eastwood have good access.",
        "nearby": ["Hadleigh", "Thundersley", "Southend-on-Sea", "Benfleet"],
    },
    "Thundersley": {
        "slug": "thundersley",
        "postcode": "SS7",
        "desc": "Scaffolding in Thundersley, Essex — residential, roof and domestic access by Axis Scaffolding Ltd. CISRS qualified. Free quotes — call 01702 820468.",
        "intro": "Axis Scaffolding Ltd covers Thundersley, SS7. We are based close by in Rayleigh and provide fast response for domestic, residential and commercial scaffold enquiries.",
        "housing": "Thundersley is a largely residential area with a mix of 1930s–1960s semi-detached and detached houses across the Church Road, Kenneth Road and Rushbottom Lane areas, together with some newer developments. The housing stock is at an age where roof replacements, chimney repairs and external improvement projects are common.",
        "typical_projects": "Residential roof scaffold, chimney access scaffold, domestic maintenance scaffold for fascia and guttering, render scaffold for 1930s and post-war properties, and extension scaffold for home improvements.",
        "access": "Residential streets in Thundersley generally have good access for a standard scaffold lorry. Some of the older estate roads with narrower widths require planning, which we assess at the site visit.",
        "nearby": ["Benfleet", "Hadleigh", "Rayleigh", "Canvey Island"],
    },
    "Hockley": {
        "slug": "hockley",
        "postcode": "SS5",
        "desc": "Scaffolding in Hockley, Essex — residential, roof and domestic access by Axis Scaffolding Ltd. CISRS qualified. Free quotes — call 01702 820468.",
        "intro": "Axis Scaffolding Ltd provides scaffolding in Hockley, SS5. Our Rayleigh base puts us within 10 minutes of most Hockley addresses for domestic, residential and commercial scaffold requirements.",
        "housing": "Hockley has a primarily residential character with a mix of inter-war semi-detached and detached houses along Main Road and the surrounding streets, together with newer developments in Hawkwell and Rochford Road areas. The wood areas and rural-edge properties can have longer access routes.",
        "typical_projects": "Residential roof scaffold, domestic chimney access, fascia and guttering scaffold, extension scaffold and occasional commercial scaffold on Main Road.",
        "access": "Most residential streets in Hockley have good access. Properties on rural roads beyond the main residential areas require a site assessment to confirm lorry access before quoting.",
        "nearby": ["Rayleigh", "Rochford", "Wickford", "Chelmsford"],
    },
    "Rochford": {
        "slug": "rochford",
        "postcode": "SS4",
        "desc": "Scaffolding in Rochford, Essex — residential, roof and domestic by Axis Scaffolding Ltd. CISRS qualified. Free quotes — call 01702 820468.",
        "intro": "Axis Scaffolding Ltd covers Rochford, SS4 — a short drive from our Rayleigh base. We provide residential, domestic and commercial scaffolding across the town and surrounding villages.",
        "housing": "Rochford town centre contains some of the oldest properties in South Essex, including a range of listed and historic buildings around the market square. The wider Rochford area has a mix of inter-war and post-war semi-detached and detached houses across the residential streets towards Stambridge and Hockley.",
        "typical_projects": "Chimney and roof scaffold on period town-centre properties, residential roof scaffold, domestic maintenance scaffold, render scaffold for older properties, and commercial scaffolding on the market square and nearby retail premises.",
        "access": "The historic town centre of Rochford has restricted access in places, with narrow roads and on-street parking. Highway licences may be required for scaffold over footpaths in the town centre. Residential areas surrounding the town generally have good lorry access.",
        "nearby": ["Rayleigh", "Hockley", "Southend-on-Sea", "Chelmsford"],
    },
}


# Expansion-tier area pages: genuine coverage beyond the 12 core South Essex
# towns above, but with no tagged real projects (PROJECTS/AREA_DATA) and no
# hyper-local housing-stock narrative we can honestly write (unlike the core
# towns, we have no established basis for "Housing and Properties in X"
# claims about London boroughs). Content here is the genuine, existing
# copy these pages already carried as hand-authored files — restructured
# onto the current V2 template, not rewritten or expanded. See
# CLAIM_VERIFICATION.md for the claims embedded in this content (TG20:21,
# CDM, Section 169, £10m insurance on London) that are left unchanged here,
# per instruction not to delete or propagate them.
EXPANSION_AREA_DATA: dict[str, dict] = {
    "London": {
        "slug": "london",
        "coverage_label": "East & North-East London",
        "desc": "CISRS-certified scaffolding across East and North-East London — Barking, Dagenham, Havering, Redbridge, Waltham Forest & Newham. Free quotes, Rayleigh-based.",
        "intro": "Axis Scaffolding Essex provides fully certified scaffolding services across East and North-East London, working from our Rayleigh base in South Essex. We cover Barking, Dagenham, Havering, Redbridge, Waltham Forest and Newham. Whether you need domestic scaffolding for a roof repair or a full commercial scaffold for a development project, we deliver safe, reliable access — on time and within budget.",
        "services_intro": "Axis Scaffolding Essex has been providing professional scaffolding to residential and commercial clients across South Essex and East London for over 10 years. Our fully qualified, CISRS-certified scaffolding teams regularly travel into East and North-East London, bringing the same standards of safety, communication and workmanship that our Essex clients rely on.",
        "service_blocks": [
            ("Residential Scaffolding in East London", "East London's housing stock — Victorian terraces, Edwardian semis, post-war estates and modern new builds — all require specialist scaffolding approaches. Our residential scaffolding service across East London covers roof replacements, chimney repairs, loft conversions, full-house extensions, rendering and exterior painting. We design each scaffold system around your specific property, considering party wall access, highway licensing where required, and neighbour notification. Every installation is compliant with current HSE guidance and TG20:21 standards."),
            ("Commercial Scaffolding in London", "For commercial and industrial clients in East London, we provide comprehensive scaffolding packages to support building refurbishments, cladding programmes, warehouse maintenance, office building works and new construction. Our commercial scaffolding service includes full method statements and risk assessments, co-ordination with principal contractors, and experienced teams accustomed to working under CDM regulations."),
            ("Emergency Scaffolding in London", "When urgent scaffolding is needed in East London — following a storm, structural incident, fire or flood — our emergency team mobilises rapidly to help make your property safe. We erect make-safe scaffold structures as promptly as we can, protecting both the building and the public while permanent repairs are arranged."),
            ("Temporary Roofing in East London", "For major roof replacement projects or properties that have suffered sudden weather damage, our temporary roofing service provides full weatherproof protection. We erect a fully enclosed scaffold roof structure over your property using industrial-grade sheeting, keeping rain, wind and debris out while works proceed below."),
        ],
        "coverage": [
            ("Barking and Dagenham", "RM8, RM9, RM10, IG11"),
            ("Havering", "Romford (RM1–RM7), Hornchurch, Upminster, Rainham"),
            ("Redbridge", "Ilford, Gants Hill, Woodford, Wanstead (IG1–IG8)"),
            ("Waltham Forest", "Walthamstow, Chingford, Leyton, Leytonstone (E4, E10, E11, E17)"),
            ("Newham", "Stratford, West Ham, East Ham, Plaistow (E6, E7, E13, E15, E16)"),
            ("Tower Hamlets borders", "enquire for coverage confirmation"),
        ],
        "faqs": [
            ("Do you provide scaffolding in East London?", "Yes. We regularly provide scaffolding across East and NE London including Barking, Dagenham, Havering (Romford, Hornchurch, Upminster), Redbridge, Waltham Forest and Newham. Call 01702 820468 to confirm coverage for your postcode."),
            ("How much does scaffolding cost in London?", "Scaffolding costs in London depend on property size, access, hire duration, borough and the type of work. For homes, a chimney scaffold typically costs £450–£1,000, a single-elevation scaffold on a two-storey house £750–£1,400 and a full house scaffold £1,200–£2,400, before any borough licence fee. Commercial projects are priced individually. Call 01702 820468 for a free quote after a site visit."),
            ("Are you CISRS certified for London scaffolding work?", "Yes. Every scaffolder on London jobs holds a current CISRS card, confirming competence to TG20:21 standards. We are fully insured with £10 million public liability cover and can provide method statements and risk assessments for all London commercial projects."),
            ("Do you need a licence to erect scaffolding on London streets?", "Yes. Scaffolding that overhangs or sits on a public highway in London requires a Section 169 Highways Act licence from the relevant London borough council. Processing times vary by borough (typically 5–15 working days). We advise clients on the application process as part of our service."),
        ],
        "nearby": ["Brentwood", "Loughton", "Rayleigh", "Basildon"],
    },
    "Brentwood": {
        "slug": "brentwood",
        "coverage_label": "Brentwood and the CM postcode area",
        "desc": "CISRS-certified scaffolding in Brentwood, Essex. Axis Scaffolding covers the CM13-CM15 postcode area. Fast response, free quotes. Call 01702 820468.",
        "intro": "Axis Scaffolding Essex provides fully certified scaffolding services across Brentwood and the surrounding CM postcode areas. Based in nearby Rayleigh, our team covers Brentwood town centre, Shenfield, Hutton, Pilgrims Hatch and Warley. Whether you need domestic scaffolding for a roof repair or a full commercial scaffold for a development project, we deliver safe, reliable access structures — on time and within budget.",
        "services_intro": "Axis Scaffolding Essex provides design, erection, inspection and dismantling support for domestic and commercial clients in Brentwood, delivered by CISRS-certified scaffolders with full insurance.",
        "service_blocks": [],
        "coverage": [
            ("Brentwood town centre", "CM14"),
            ("Shenfield", "CM15"),
            ("Hutton", "CM13"),
            ("Pilgrims Hatch and Warley", "CM15"),
        ],
        "faqs": [
            ("How quickly can you erect scaffolding in Brentwood?", "We aim to respond to Brentwood enquiries within one working day and can have scaffolding erected within 2-5 days of quote approval. For emergencies, call 01702 820468 directly."),
            ("Do you cover Shenfield and Hutton?", "Yes. Our Rayleigh base means we cover the full CM13, CM14 and CM15 postcode areas including Shenfield, Hutton, Warley and Pilgrims Hatch. Call 01702 820468 for availability."),
            ("Are you CISRS certified for Brentwood scaffolding work?", "Yes. All Axis Scaffolding scaffolders hold current CISRS cards. We are a registered limited company (No. 15050136) and are fully insured for all residential and commercial work in Brentwood."),
        ],
        "nearby": ["Chelmsford", "Basildon", "Rayleigh", "London"],
    },
    "Loughton": {
        "slug": "loughton",
        "coverage_label": "Loughton and the IG postcode area",
        "desc": "CISRS-certified scaffolding in Loughton, Essex. Axis Scaffolding covers IG10 and surrounding areas. Fast response, free quotes. Call 01702 820468.",
        "intro": "Axis Scaffolding Essex delivers professional scaffolding services across Loughton, Buckhurst Hill, Debden and the wider IG10 postcode area. Operating from our Rayleigh base in South Essex, we provide CISRS-certified scaffolders for residential roof work, loft conversions, extensions and commercial projects throughout the Epping Forest district.",
        "services_intro": "Axis Scaffolding Essex provides design, erection, inspection and dismantling support for domestic and commercial clients in Loughton, delivered by CISRS-certified scaffolders with full insurance.",
        "service_blocks": [],
        "coverage": [
            ("Loughton", "IG10"),
            ("Buckhurst Hill", "IG9"),
            ("Debden", "IG10"),
            ("Chigwell", "IG7"),
        ],
        "faqs": [
            ("Do you cover Loughton and Buckhurst Hill?", "Yes. We cover Loughton, Buckhurst Hill, Debden and Chigwell across the IG10 and IG7 postcodes. Call 01702 820468 to check availability in your specific area."),
            ("How far is Rayleigh from Loughton?", "Our Rayleigh base is approximately 30 minutes from Loughton via the A127. We regularly work throughout west Essex and can provide same-day site visits for urgent scaffolding requirements."),
            ("Can you provide scaffolding for Loughton loft conversions?", "Yes. Loft conversions are one of our most common residential jobs. We design the scaffold to your builder's exact specification and can accommodate party wall requirements in terraced and semi-detached properties common to the Loughton area."),
        ],
        "nearby": ["Chelmsford", "London", "Basildon"],
    },
}


# Further Essex towns Axis serves (owner-confirmed: "everywhere in Essex"). Pages
# carry only facts that apply to the place: postcode, district, and the council
# that issues scaffold licences there. No invented local detail.
MORE_ESSEX_TOWNS: dict[str, dict] = {
    "Westcliff-on-Sea": {"slug": "westcliff-on-sea", "postcode": "SS0", "district": "Southend-on-Sea", "authority": "southend",
                         "nearby": ["Southend-on-Sea", "Leigh-on-Sea", "Rochford"]},
    "Shoebury": {"slug": "shoebury", "postcode": "SS3", "district": "Southend-on-Sea", "authority": "southend",
                 "nearby": ["Southend-on-Sea", "Rochford", "Westcliff-on-Sea"]},
    "Laindon": {"slug": "laindon", "postcode": "SS15", "district": "Basildon", "authority": "essex",
                "nearby": ["Basildon", "Pitsea", "Wickford", "Billericay"]},
    "Pitsea": {"slug": "pitsea", "postcode": "SS13", "district": "Basildon", "authority": "essex",
               "nearby": ["Basildon", "Benfleet", "Laindon", "Wickford"]},
    "Hawkwell": {"slug": "hawkwell", "postcode": "SS5", "district": "Rochford", "authority": "essex",
                 "nearby": ["Rochford", "Hockley", "Rayleigh"]},
    "Billericay": {"slug": "billericay", "postcode": "CM11 / CM12", "district": "Basildon", "authority": "essex",
                   "nearby": ["Basildon", "Wickford", "Laindon", "Chelmsford"]},
    "Maldon": {"slug": "maldon", "postcode": "CM9", "district": "Maldon", "authority": "essex",
               "nearby": ["Chelmsford", "Wickford"]},
    "Colchester": {"slug": "colchester", "postcode": "CO1 to CO4", "district": "Colchester", "authority": "essex",
                   "nearby": ["Chelmsford", "Maldon"]},
    "Grays": {"slug": "grays", "postcode": "RM16 / RM17", "district": "Thurrock", "authority": "thurrock",
              "nearby": ["Basildon", "Brentwood", "Laindon"]},
}
AREA_AUTHORITY = {n: d["authority"] for n, d in MORE_ESSEX_TOWNS.items()}
AREA_AUTHORITY["Southend-on-Sea"] = "southend"


AREA_NAME_ALIASES = {"South Benfleet": "Benfleet"}


AREA_SERVICE_LINKS = [
    ("Domestic and residential scaffolding", "/services/residential-scaffolding"),
    ("Commercial scaffolding", "/services/commercial-scaffolding"),
    ("Industrial scaffolding", "/services/industrial-scaffolding"),
    ("Access and specialist scaffolding", "/services/access-specialist-scaffolding"),
    ("Roof replacement scaffolding", "/services/roof-replacement-scaffolding"),
    ("Solar panel scaffolding", "/services/solar-panel-scaffolding"),
    ("Chimney scaffolding", "/services/chimney-scaffolding"),
    ("Extension and loft scaffolding", "/services/extension-loft-scaffolding"),
    ("Render and painting scaffolding", "/services/render-scaffolding"),
    ("Temporary roofing scaffolding", "/services/temporary-roofing"),
    ("Emergency scaffolding", "/services/emergency-scaffolding"),
    ("Scaffolding hire", "/guides/scaffolding-hire-essex"),
]


# Nearby-area links: real neighbours, made reciprocal so the newer area pages are
# reachable from the pages around them (each pair is added in both directions).
_NEARBY_PAIRS = {
    "Grays": ["Basildon", "Laindon", "Brentwood", "London"],
    "Billericay": ["Basildon", "Wickford", "Brentwood", "Chelmsford", "Laindon"],
    "Brentwood": ["Billericay", "Basildon", "Chelmsford", "Loughton", "Grays"],
    "Colchester": ["Maldon", "Chelmsford"],
    "Hawkwell": ["Hockley", "Rochford", "Rayleigh", "Southend-on-Sea"],
    "Laindon": ["Basildon", "Billericay", "Pitsea", "Wickford", "Grays"],
    "Loughton": ["London", "Brentwood"],
    "Maldon": ["Chelmsford", "Colchester", "Wickford"],
    "Pitsea": ["Basildon", "Benfleet", "Laindon", "Canvey Island", "Wickford"],
    "Shoebury": ["Southend-on-Sea", "Rochford", "Westcliff-on-Sea"],
    "Westcliff-on-Sea": ["Southend-on-Sea", "Leigh-on-Sea", "Shoebury"],
}


def _apply_nearby_pairs() -> None:
    everything = {**AREA_DATA, **EXPANSION_AREA_DATA, **MORE_ESSEX_TOWNS}
    for a, others in _NEARBY_PAIRS.items():
        for b in others:
            for x, y in ((a, b), (b, a)):
                nearby = everything[x].setdefault("nearby", [])
                if y not in nearby:
                    nearby.append(y)


_apply_nearby_pairs()


def map_embed() -> str:
    """Responsive, lazy Google Map of the Arterial Road base (keyless embed)."""
    return (
        '<div class="map-embed" data-map-src="https://www.google.com/maps?q=Axis+Scaffolding+Ltd,+Arterial+Road,+Rayleigh+SS6+7XT&amp;output=embed" '
        'data-map-title="Map showing Axis Scaffolding Ltd, Arterial Road, Rayleigh SS6 7XT">'
        '<p class="map-placeholder">The map loads once you accept cookies. You can always use the link below.</p></div>'
        '<p class="map-link"><a href="https://www.google.com/maps/search/?api=1&amp;query=Axis+Scaffolding+Ltd,+Arterial+Road,+Rayleigh+SS6+7XT" '
        'target="_blank" rel="noopener noreferrer">Open in Google Maps</a></p>'
    )


def area_h1(area_name: str) -> str:
    """H1 for an area page. London is not in Essex, so it is the one exception."""
    if area_name == "London":
        return "Scaffolding in East London"
    return f"Scaffolding in {area_name}, Essex"


def area_service_links(area_name: str) -> str:
    """Keyword-anchored links from each town page to the job pages: lets a
    visitor (and a search engine) see exactly which jobs we do in that town."""
    items = "".join(
        f'<li><a href="{href}">{label} in {area_name}</a></li>' for label, href in AREA_SERVICE_LINKS
    )
    return f'<ul class="area-service-list">{items}</ul>'


def area_page_body(area_name: str, data: dict) -> str:
    # Link to the real area page, not /contact — every "nearby" name here
    # is a genuine AREA_DATA entry (or a known alias of one, e.g. "South
    # Benfleet" for "Benfleet"); falling back to /contact only if a name
    # genuinely has no area page rather than breaking the build.
    nearby_links = " &bull; ".join(
        (lambda slug=_expansion_nearby_slug(n):
         f'<a href="/areas/{slug}">{n}</a>' if slug else f'<a href="/contact">{n}</a>')()
        for n in data.get("nearby", [])
    )
    # Phase H PR H2: a guide link is added only where this area's own
    # existing "access" copy already raises the highway-licence question
    # (a genuine contextual bridge, not a blanket link on every area page).
    # Objective test, not judgement: does the area's own text mention
    # "licence" at all. Four of the twelve core towns currently do.
    licence_guide_html = (
        f'<p>Read our guide to <a href="/guides/highway-licence-scaffolding">highway licences for scaffolding on the pavement</a>.</p>'
        if "licence" in data["access"].lower() else ""
    )
    return (
        inner_hero(
            [("Home", "/"), ("Areas", "/areas"), (area_name, f"/areas/{data['slug']}")],
            area_h1(area_name),
            data["intro"],
        )
        + f"""
<section class="section section-light hex-texture">
  <div class="container">
    <p class="direct-answer">Axis Scaffolding Ltd provides scaffolding in {area_name}, Essex &mdash; residential, roof and commercial access from a Rayleigh base. CISRS-qualified and fully insured, with free quotes and a response within one working day: call {NAP['phone']}.</p>
    <h2>Housing and Properties in {area_name}</h2>
    <p>{data['housing']}</p>
    <h2>Typical Scaffolding Projects in {area_name}</h2>
    <p>{data['typical_projects']}</p>
  </div>
</section>

<section class="section hex-texture">
  <div class="container">
    <h2>Site Access in {area_name}</h2>
    <p>{data['access']}</p>
    {licence_guide_html}<h2>Nearby Areas We Also Cover</h2>
    <p>{nearby_links}</p>
    <p>We cover all of South Essex. <a href="/contact">Contact us</a> to confirm coverage for your specific location.</p>
    {('<h2>Find Us in Rayleigh</h2><p>Our base is on Arterial Road, Rayleigh, Essex, SS6 7XT.</p>' + map_embed()) if data['slug'] == 'rayleigh' else ''}
  </div>
</section>

<section class="section section-light hex-texture">
  <div class="container">
    <h2>Our Services in {area_name}</h2>
    <p class="section-intro">Every job we scaffold in {area_name}:</p>
    {area_service_links(area_name)}
    {services_grouped_section(heading_tag="h4", town=area_name)}
  </div>
</section>

<section class="section">
  <div class="container">
    <h2>Get a Free Quote in {area_name}</h2>
    {quote_form(f'area-{data["slug"]}', f'Request a Free Quote — {area_name}')}
  </div>
</section>

<section class="section" aria-labelledby="area-faq-heading">
  <div class="container faq-wrap">
    <h2 id="area-faq-heading">Scaffolding in {area_name}: Common Questions</h2>
    {faq_accordion(area_faqs(area_name), id_prefix="afaq-" + data["slug"])}
  </div>
</section>

{review_strip("general")}
<section class="cta-banner hex-texture">
  <div class="container cta-banner-inner">
    <div>
      <h2>Scaffolding in {area_name}?</h2>
      <p>Call us for a quote &middot; CISRS qualified &middot; Free quotes</p>
    </div>
    <div class="hero-cta-row">
      <a class="btn btn-primary" href="tel:{NAP['phone_e164']}">{NAP['phone']}</a>
      <a class="btn btn-outline" href="/quote">Request a Quote</a>
    </div>
  </div>
</section>
"""
    )


def _expansion_nearby_slug(name: str) -> str | None:
    if name in MORE_ESSEX_TOWNS:
        return MORE_ESSEX_TOWNS[name]["slug"]
    if name in EXPANSION_AREA_DATA:
        return EXPANSION_AREA_DATA[name]["slug"]
    target = AREA_DATA.get(AREA_NAME_ALIASES.get(name, name))
    return target["slug"] if target else None


def expansion_area_page_body(area_name: str, data: dict) -> str:
    # Structurally matches area_page_body (same hero/quote-form/CTA-banner
    # components, current nav/footer via render_page) but swaps the core
    # towns' "Housing and Properties"/"Typical Scaffolding Projects"/"Site
    # Access" narrative — which we have no genuine basis to write for London
    # boroughs — for each page's own existing genuine content: real per-
    # service copy (London only), a real postcode/borough coverage
    # breakdown, and the real page-specific FAQs it already had. No new
    # local-SEO paragraphs invented.
    nearby_links = " &bull; ".join(
        (lambda slug=_expansion_nearby_slug(n): f'<a href="/areas/{slug}">{n}</a>' if slug else f'<a href="/contact">{n}</a>')()
        for n in data.get("nearby", [])
    )
    service_blocks_html = "".join(
        f"<h3>{heading}</h3>\n<p>{body}</p>\n" for heading, body in data["service_blocks"]
    )
    coverage_html = "".join(
        f"<li><strong>{place}</strong> &mdash; {areas}</li>" for place, areas in data["coverage"]
    )
    return (
        inner_hero(
            [("Home", "/"), ("Areas", "/areas"), (area_name, f"/areas/{data['slug']}")],
            area_h1(area_name),
            data["intro"],
        )
        + f"""
<section class="section section-dark hex-texture">
  <div class="container">
    <h2>Our Scaffolding Services in {area_name}</h2>
    <p>{data['services_intro']}</p>
    {service_blocks_html}
  </div>
</section>

<section class="section section-light hex-texture">
  <div class="container">
    <h2>Our Scaffolding Services</h2>
    <p class="section-intro">Every job we scaffold in {area_name}:</p>
    {area_service_links(area_name)}
    {services_grouped_section(heading_tag="h4", town=area_name)}
  </div>
</section>

<section class="section hex-texture">
  <div class="container">
    <h2>Areas of {area_name} We Cover</h2>
    <p>From our Rayleigh base, we regularly provide scaffolding services across:</p>
    <ul class="usp-list">{coverage_html}</ul>
    <h2>Nearby Areas We Also Cover</h2>
    <p>{nearby_links}</p>
    <p>We cover all of South Essex. <a href="/contact">Contact us</a> to confirm coverage for your specific location.</p>
  </div>
</section>

<section class="section section-light hex-texture">
  <div class="container">
    <h2>Our Scaffolding Work</h2>
    <p>See real, recently completed Axis Scaffolding projects across our South Essex base.</p>
    <p><a class="btn btn-primary" href="/gallery">View Our Projects &rarr;</a></p>
  </div>
</section>

<section class="section">
  <div class="container">
    <h2>Get a Free Quote in {area_name}</h2>
    {quote_form(f'area-{data["slug"]}', f'Request a Free Quote — {area_name}')}
  </div>
</section>

<section class="section section-light faq-wrap">
  <div class="container">
    <h2>FAQs &mdash; Scaffolding in {area_name}</h2>
    {faq_accordion(data["faqs"], id_prefix=f'faq-{data["slug"]}')}
  </div>
</section>

<section class="cta-banner hex-texture">
  <div class="container cta-banner-inner">
    <div>
      <h2>Need Scaffolding in {area_name}?</h2>
      <p>Call our team for a free no-obligation quote.</p>
    </div>
    <div class="hero-cta-row">
      <a class="btn btn-primary" href="tel:{NAP['phone_e164']}">{NAP['phone']}</a>
      <a class="btn btn-outline" href="/quote">Get a Free Quote</a>
    </div>
  </div>
</section>
"""
    )



def _essex_town_intro(town: str, d: dict) -> str:
    return (
        f"Axis Scaffolding is based in Rayleigh and covers all of Essex, including {town} ({d['postcode']}). "
        "Domestic, roof, solar, chimney and commercial scaffolding, with free quotes."
    )


# One-line blurbs for the /areas/ hub, reworded from each town's own page intro (company name
# dropped, openings varied). Facts are only those already on that town's page: postcodes,
# neighbouring places and services named there.
AREA_HUB_BLURBS: dict[str, str] = {
    "Benfleet": "Residential, commercial and roof scaffolding in SS7.",
    "Canvey Island": "Scaffolding services across the island, SS8.",
    "Rayleigh": "Our home town (SS6), which makes us the most local scaffolding company available for residential and commercial projects here.",
    "Southend-on-Sea": "Covering SS1, SS2 and the surrounding areas.",
    "Basildon": "Covering the town and surrounding areas including Laindon, Pitsea, Billericay and Wickford.",
    "Chelmsford": "Covering the surrounding villages including Galleywood, Sandon and Springfield.",
    "Wickford": "Covering the town and surrounding villages from our Rayleigh base.",
    "Hadleigh": "Scaffolding in SS7.",
    "Leigh-on-Sea": "Across the SS9 postcode, from the Old Town area to Eastwood and Belfairs.",
    "Thundersley": "Covered in SS7.",
    "Hockley": "Scaffolding in SS5.",
    "Rochford": "SS4, a short drive from our Rayleigh base.",
    "London": "Fully certified scaffolding across East and North-East London, working from our Rayleigh base in South Essex.",
    "Brentwood": "Fully certified scaffolding across the town and the surrounding CM postcode areas.",
    "Loughton": "Professional scaffolding across Loughton, Buckhurst Hill, Debden and the wider IG10 postcode area.",
}
AREA_HUB_BLURBS_MORE = {
    "Westcliff-on-Sea": "Domestic, roof, solar, chimney and commercial scaffolding in {pc}, with free quotes.",
    "Shoebury": "Reached from our Rayleigh base, postcode {pc}.",
    "Laindon": "Free quotes for domestic, roof and commercial scaffolding in {pc}.",
    "Pitsea": "Part of our coverage across all of Essex, postcode {pc}.",
    "Hawkwell": "Chimney, solar, roof and domestic scaffolding in {pc}, plus commercial work.",
    "Billericay": "Scaffolding for homes, roofs, solar panels, chimneys and commercial sites in {pc}.",
    "Maldon": "Within our all-Essex coverage from Rayleigh, postcode {pc}.",
    "Colchester": "We cover all of Essex, including {pc}, with free quotes.",
    "Grays": "Domestic, roof, solar, chimney and commercial scaffolding in {pc}.",
}


def area_hub_sentence(name: str, data: dict, *, more: bool = False) -> str:
    """Short description for the /areas/ hub, taken from the town's own page intro."""
    if more:
        return AREA_HUB_BLURBS_MORE[name].format(pc=data["postcode"])
    return AREA_HUB_BLURBS[name]


def area_hub_list(entries) -> str:
    items = "".join(
        f'<li><a class="area-detail-link" href="/areas/{d["slug"]}">{name}</a> <span>{area_hub_sentence(name, d, more=more)}</span></li>'
        for name, d, more in entries
    )
    return f'<ul class="area-detail-list">{items}</ul>'


def essex_town_page_body(town: str, d: dict) -> str:
    nearby = " &bull; ".join(
        f'<a href="/areas/{_expansion_nearby_slug(n)}">{n}</a>' for n in d["nearby"] if _expansion_nearby_slug(n)
    )
    auth = d["authority"]
    if auth == "southend":
        licence = (f"{town} is in Southend-on-Sea, so scaffold on or over a pavement needs a licence from Southend-on-Sea City Council. "
                   "The council asks for at least 28 days' notice and requires a licence for any projection over the highway at any height. "
                   "The licence is applied for by the scaffolding contractor.")
    elif auth == "thurrock":
        licence = (f"{town} is in Thurrock, where the highway authority is Thurrock Council rather than Essex County Council. "
                   "If scaffold will be on or over a pavement or road, a licence from the council is needed and the contractor applies for it. "
                   "We will tell you at quotation stage whether your job needs one.")
    else:
        licence = (f"{town} is in the {d['district']} area, where Essex County Council (Essex Highways) is the highway authority. "
                   "Scaffold on or over a pavement needs a licence, applied for by the scaffolding contractor, and Essex Highways states 15 working days to process an application.")
    return (
        inner_hero(
            [("Home", "/"), ("Areas", "/areas"), (town, f"/areas/{d['slug']}")],
            area_h1(town),
            _essex_town_intro(town, d),
        )
        + f"""
<section class="section section-light hex-texture">
  <div class="container direct-answer">
    <h2>Scaffolders in {town}</h2>
    <p>Yes, we cover {town}. We are CISRS-qualified and fully insured, based in <a href="/areas/rayleigh">Rayleigh</a>, and rated 5.0 from {APPROVED_RATING['reviewCount']} Google reviews. Call <a href="tel:{NAP['phone_e164']}">{NAP['phone']}</a> or request a free quote and we will confirm timings for your address.</p>
  </div>
</section>

<section class="section section-dark hex-texture">
  <div class="container">
    <h2>Every Job We Scaffold in {town}</h2>
    {area_service_links(town)}
    <p>Typical prices are in our <a href="/guides/scaffolding-cost-essex">scaffolding cost guide</a>, and typical times in <a href="/guides/how-long-does-scaffolding-stay-up">how long scaffolding stays up</a>.</p>
  </div>
</section>

<section class="section hex-texture">
  <div class="container">
    <h2>Pavement Licences in {town}</h2>
    <p>{licence}</p>
    <p>See our <a href="/guides/highway-licence-scaffolding">scaffold licence guide</a> for how it works.</p>
    <h2>Nearby Areas We Also Cover</h2>
    <p>{nearby}</p>
    <p>We cover all of Essex. <a href="/areas">See every area</a> or <a href="/contact">contact us</a> to confirm your location.</p>
  </div>
</section>

<section class="section">
  <div class="container">
    <h2>Get a Free Quote in {town}</h2>
    {quote_form(f'area-{d["slug"]}', f'Request a Free Quote — {town}')}
  </div>
</section>

<section class="section section-light faq-wrap">
  <div class="container">
    <h2>Scaffolding in {town}: Common Questions</h2>
    {faq_accordion(area_faqs(town), id_prefix=f'faq-{d["slug"]}')}
  </div>
</section>

<section class="cta-banner hex-texture">
  <div class="container cta-banner-inner">
    <div>
      <h2>Need Scaffolding in {town}?</h2>
      <p>Call our team for a free no-obligation quote.</p>
    </div>
    <div class="hero-cta-row">
      <a class="btn btn-primary" href="tel:{NAP['phone_e164']}">{NAP['phone']}</a>
      <a class="btn btn-outline" href="/quote">Get a Free Quote</a>
    </div>
  </div>
</section>
"""
    )


def area_title(area_name: str) -> str:
    if area_name == "London":
        return "Scaffolding in East London | Axis Scaffolding"
    return f"Scaffolding in {area_name} \u2013 Local Scaffolders | Axis"


def area_desc(area_name: str) -> str:
    if area_name == "London":
        return (
            "Rayleigh-based scaffolders covering East London: homes, roofs and commercial. CISRS-qualified, fully insured, "
            f"{APPROVED_RATING['ratingValue']} from {APPROVED_RATING['reviewCount']} Google reviews. Free quote: {NAP['phone']}."
        )
    return (
        f"Local {area_name} scaffolders: homes, roofs and commercial. CISRS-qualified, fully insured, "
        f"{APPROVED_RATING['ratingValue']} from {APPROVED_RATING['reviewCount']} Google reviews. Free quote: {NAP['phone']}."
    )


def generate_pages() -> None:
    write(
        "index.html",
        render_page(
            title="Scaffolding Company in Rayleigh & Essex | Axis Scaffolding",
            desc=f"Rayleigh-based, CISRS-qualified scaffolders for homes, roofers and commercial sites across South Essex. 5.0 from {APPROVED_RATING['reviewCount']} Google reviews. Free quotes: 01702 820468.",
            path="/",
            body=homepage(),
            include_faq_schema=True,
            preload_hero=True,
        ),
    )

    services_body = (
        inner_hero(
            [("Home", "/"), ("Services", "/services")],
            "Scaffolding Services in Essex",
            "Axis Scaffolding Ltd provides complete scaffolding Essex services from Rayleigh for residential, domestic and commercial projects. Get a free quote today.",
        )
        + f"""
<section class="section section-light hex-texture"><div class="container">{services_grouped_section(heading_tag="h3", group_heading_tag="h2")}</div></section>
<section class="section section-light"><div class="container faq-wrap"><h2>Frequently Asked Questions</h2>{faq_accordion()}<p class="centered" style="margin-top:1.5rem;">Not sure what you need? Read our <a href="/guides">scaffolding guides</a> for plain-English answers.</p></div></section>
<section class="cta-banner hex-texture"><div class="container cta-banner-inner"><div><h2>Need Scaffolding in Essex?</h2><p>Call us today for a free, no-obligation quote.</p></div><div class="hero-cta-row"><a class="btn btn-light" href="tel:{NAP['phone']}">{NAP['phone']}</a><a class="btn btn-dark" href="/quote">Request a Quote</a></div></div></section>
"""
    )
    write(
        "services/index.html",
        render_page(
            title="Scaffolding Services in Essex | Axis Scaffolding",
            desc="Explore scaffolding Essex services from Rayleigh including domestic, roof and emergency access by Axis Scaffolding. Contact us and get a free quote today.",
            path="/services",
            body=services_body,
            breadcrumb_items=[("Home", "/"), ("Services", "/services")],
            include_faq_schema=True,
        ),
    )

    for svc in SERVICES:
        write(
            f"services/{svc['slug']}/index.html",
            render_page(
                title=svc["title"],
                desc=svc["desc"],
                path=f"/services/{svc['slug']}",
                body=service_detail_body(svc),
                breadcrumb_items=[("Home", "/"), ("Services", "/services"), (svc["name"], f"/services/{svc['slug']}")],
            ),
        )

    project_filter_tabs = f"""
<div class="project-filters" role="group" aria-label="Filter projects by type">
  <button class="project-filter-btn" data-filter="all" aria-pressed="true">All</button>
  {"".join(f'<button class="project-filter-btn" data-filter="{key}" aria-pressed="false">{label}</button>' for key, label in CATEGORY_LABELS.items())}
</div>
"""
    gallery_rest = list(PROJECTS)
    gallery_body = (
        inner_hero(
            [("Home", "/"), ("Projects", "/gallery")],
            "Real Projects Across South Essex",
            "Every photograph below is a completed Axis Scaffolding project — no stock imagery. Browse by type or get a free quote for your own job.",
        )
        + f"""<section class="section section-dark"><div class="container">
<h2 class="projects-grid-heading">The Full Portfolio</h2>
<p class="section-intro">Every completed job, filterable by type — no two scaffolds are the same.</p>
{project_filter_tabs}
<div class="projects-grid projects-grid-portfolio">{"".join(project_card(p, eager=i < 3) for i, p in enumerate(gallery_rest))}</div>
</div></section>"""
        + (f"""<section class="section"><div class="container">
<h2>Recently Added</h2>
<p class="section-intro">More genuine Axis Scaffolding photography — these haven't been matched to a specific town or service page yet, so they're shown here on their own rather than under a guessed location.</p>
<div class="untagged-photo-grid">{"".join(untagged_photo_card(p) for p in UNTAGGED_PHOTOS)}</div>
</div></section>""" if UNTAGGED_PHOTOS else "")
    )
    write(
        "gallery/index.html",
        render_page(
            title="Real Scaffolding Projects Across Essex | Axis Scaffolding",
            desc="Browse real Axis Scaffolding projects across South Essex — residential, roofing and commercial work, each with its location. Free quotes today.",
            path="/gallery",
            body=gallery_body,
            breadcrumb_items=[("Home", "/"), ("Projects", "/gallery")],
        ),
    )

    about_body = (
        inner_hero(
            [("Home", "/"), ("About", "/about")],
            "About Axis Scaffolding Ltd",
            "Axis Scaffolding Ltd delivers scaffolding Essex services from Rayleigh with certified standards and practical project support. Contact us and get a free quote today.",
        )
        + f"""
<section class="section"><div class="container split-grid">
  <div>
    <img src="/images/ashley-founder.jpg" alt="Ashley, founder of Axis Scaffolding Ltd" width="560" height="560" loading="lazy" decoding="async" class="rounded-image">
  </div>
  <div>
    <h2>Founder Ashley and team</h2>
    <p>Axis Scaffolding Ltd is a founder-led scaffolding company based in Rayleigh, Essex, registered in England and Wales under Company Number 15050136. Customers who've worked with us know the team by name — as one recent review put it, &ldquo;Ashley and his team were professional throughout: on time, polite and great value for our project.&rdquo;</p>
    <p>We're a CISRS-qualified team with over a decade of scaffolding experience across residential and commercial work in South Essex — full insurance and CISRS qualifications available to check on request.</p>
    <p>We support residential, domestic and commercial projects with safe scaffold design, reliable communication and punctual site delivery throughout Essex.</p>
    <a class="btn btn-primary" href="/quote">Get a Free Quote</a>
  </div>
</div></section>

<section class="section section-dark"><div class="container">
  <h2>Real Work, Not a Brochure</h2>
  <p class="section-intro">A small sample of completed jobs — the same real photography featured across this site, no stock imagery.</p>
  <div class="projects-grid">{"".join(project_card(p) for p in (lambda ps=["project-1", "project-11", "project-9"]: [next(x for x in PROJECTS if x["slug"] == s) for s in ps])())}</div>
  <p class="centered"><a class="btn btn-outline-orange" href="/gallery">View All Projects &rarr;</a></p>
</div></section>

<section class="section section-paper"><div class="container">
  <h2>Areas We Work In</h2>
  <p class="section-intro">Based in Rayleigh, covering South Essex.</p>
  <ul class="area-pills">{area_pills()}</ul>
</div></section>
"""
    )
    write(
        "about/index.html",
        render_page(
            title="About Axis Scaffolding Ltd | Rayleigh, Essex",
            desc="Learn about Axis Scaffolding in Rayleigh delivering scaffolding Essex support with CISRS certification and full insurance. Contact us for a free quote today.",
            path="/about",
            body=about_body,
            breadcrumb_items=[("Home", "/"), ("About", "/about")],
        ),
    )

    contact_body = (
        inner_hero(
            [("Home", "/"), ("Contact", "/contact")],
            "Contact Axis Scaffolding Essex",
            "Need scaffolding Essex support from Rayleigh? Call Axis Scaffolding or send your details for a fast response. Get a free quote today.",
        )
        + f"""
<section class="section"><div class="container two-col"><article class="contact-card"><h2>Contact Us</h2><p><strong>Name:</strong> Axis Scaffolding Ltd</p><p><strong>Phone:</strong> <a href="tel:+441702820468">01702 820468</a></p><p><strong>WhatsApp:</strong> <a href="{WHATSAPP_URL}" target="_blank" rel="noopener noreferrer">{WHATSAPP_DISPLAY}</a></p><p><strong>Email:</strong> <a href="mailto:axis-scaffolding@outlook.com">axis-scaffolding@outlook.com</a></p><p><strong>Address:</strong> Arterial Road, Rayleigh, Essex, SS6 7XT</p><p>Email us: <a href="mailto:axis-scaffolding@outlook.com" style="color:#c8cdd4;">axis-scaffolding@outlook.com</a></p></article>{quote_form("contact", "Request a Free Scaffolding Quote")}</div></section>
<section class="section hex-texture"><div class="container"><h2>Find Us</h2><p>Axis Scaffolding Ltd, Arterial Road, Rayleigh, Essex, SS6 7XT.</p>""" + map_embed() + """</div></section>
"""
    )
    write(
        "contact/index.html",
        render_page(
            title="Contact Axis Scaffolding | Rayleigh, Essex",
            desc="Contact Axis Scaffolding in Rayleigh for scaffolding Essex residential and commercial support. Speak to our team now and get a free quote today.",
            path="/contact",
            body=contact_body,
            breadcrumb_items=[("Home", "/"), ("Contact", "/contact")],
        ),
    )

    quote_body = (
        inner_hero(
            [("Home", "/"), ("Quote", "/quote")],
            "Get a Free Scaffolding Quote",
            "Tell us about your project in a few short steps — domestic, commercial or emergency access. Prefer to talk? Call " + NAP["phone"] + " instead.",
        )
        + f"""<section class="section section-light"><div class="container">{quote_wizard()}</div></section>"""
    )
    write(
        "quote/index.html",
        render_page(
            title="Get a Free Scaffolding Quote | Axis Scaffolding Essex",
            desc="Request scaffolding Essex pricing from Axis Scaffolding in Rayleigh for home and business projects. Complete the form now and get a free quote today.",
            path="/quote",
            body=quote_body,
            breadcrumb_items=[("Home", "/"), ("Quote", "/quote")],
        ),
    )

    policy_defs = [
        (
            "privacy-policy",
            "Privacy Policy | Axis Scaffolding",
            "Read how Axis Scaffolding in Benfleet handles personal data for scaffolding Essex enquiries and projects. Review our policy and get a free quote today.",
            "Privacy Policy",
        ),
        (
            "terms-and-conditions",
            "Terms and Conditions | Axis Scaffolding",
            "Review Axis Scaffolding terms for Benfleet and scaffolding Essex services including quotations and payment terms. Contact us and get a free quote today.",
            "Terms and Conditions",
        ),
        (
            "cookie-policy",
            "Cookie Policy | Axis Scaffolding",
            "Understand how Axis Scaffolding uses cookies on this Benfleet scaffolding Essex website. Manage preferences anytime and get a free quote today.",
            "Cookie Policy",
        ),
    ]
    for slug, title, desc, heading in policy_defs:
        body = (
            inner_hero([("Home", "/"), (heading, f"/{slug}")], heading, f"Axis Scaffolding Ltd provides transparent legal and privacy information for Benfleet and scaffolding Essex customers.")
            + f"""<section class="section hex-texture"><div class="container"><h2>Policy Information</h2><p>This page explains our {heading.lower()} for Axis Scaffolding Ltd services delivered from Rayleigh across Essex. If you need clarification, please contact our team directly by phone or email.</p></div></section>"""
        )
        write(
            f"{slug}/index.html",
            render_page(
                title=title,
                desc=desc,
                path=f"/{slug}",
                body=body,
                breadcrumb_items=[("Home", "/"), (heading, f"/{slug}")],
                robots="noindex, follow",
            ),
        )


    # ── Guide pages ──────────────────────────────────────────────────────────
    cost_guide_body = (
        inner_hero(
            [("Home", "/"), ("Guides", "/guides"), ("Scaffolding Cost in Essex", "/guides/scaffolding-cost-essex")],
            "How Much Does Scaffolding Cost in Essex?",
            "A straightforward guide to scaffolding prices in Essex — what affects the cost, typical price ranges for common jobs, and how to get an accurate quote from Axis Scaffolding Ltd.",
        )
        + f"""
<section class="section section-light hex-texture">
  <div class="container direct-answer">
    <h2>The Short Answer</h2>
    <p>Residential scaffolding in Essex typically costs <strong>£400–£900</strong> for a chimney scaffold, <strong>£650–£1,300</strong> for a single elevation and <strong>£1,350–£2,600</strong> for full roof scaffolding on a standard semi-detached or detached house. Commercial and multi-storey scaffolding is priced individually. Every job is different — the only reliable figure is a quote from a scaffolder who has assessed your specific project.</p>
    <div class="hero-cta-row" style="margin-top:1.5rem;">
      <a class="btn btn-primary" href="tel:{NAP['phone_e164']}">{NAP['phone']}</a>
      <a class="btn btn-outline" href="/quote">Get a Free Quote</a>
    </div>
  </div>
</section>

<section class="section section-dark hex-texture">
  <div class="container">
    <h2>What Affects the Cost of Scaffolding?</h2>
    <div class="decision-grid">
      <div class="decision-card">
        <h3>Size and Height</h3>
        <p>More scaffold tubes, boards and fittings means more cost. A single-storey rear elevation is much cheaper than a full three-storey perimeter scaffold.</p>
      </div>
      <div class="decision-card">
        <h3>Number of Elevations</h3>
        <p>A single front-of-house scaffold is cheaper than wrapping all four sides of a property. Chimney scaffold typically involves only a small working platform.</p>
      </div>
      <div class="decision-card">
        <h3>Duration on Hire</h3>
        <p>Scaffolding is usually priced for a set hire period (often two to four weeks for domestic jobs). Extended hire increases cost — plan your trades to reduce standing time.</p>
      </div>
      <div class="decision-card">
        <h3>Site Access</h3>
        <p>Difficult access — narrow gates, slopes, restricted roads — takes longer to erect and may require specialist equipment or licences, affecting price.</p>
      </div>
      <div class="decision-card">
        <h3>Highway Licence</h3>
        <p>If scaffold extends over a public pavement or road, a Section 169 licence is required from Essex Highways. Licence fees vary by council and add to the overall cost.</p>
      </div>
      <div class="decision-card">
        <h3>Temporary Roofing</h3>
        <p>If your project needs weatherproof cover during works (e.g. roof replacement in autumn or winter), a temporary scaffold roof adds to the overall package cost.</p>
      </div>
    </div>
  </div>
</section>

<section class="section section-light hex-texture">
  <div class="container">
    <h2>Typical Scaffolding Prices — Essex Guide</h2>
    <p style="color:var(--text-muted); margin-bottom:1.5rem;">These are indicative ranges only. Your quote may differ depending on the factors above.</p>
    <div class="decision-grid">
      <div class="decision-card"><h3>Chimney Scaffold</h3><p><strong>£400–£900</strong><br>Single-stack access platform, typically 1–2 week hire.</p></div>
      <div class="decision-card"><h3>Single Elevation Scaffold</h3><p><strong>£650–£1,300</strong><br>One face of a house for rendering, fascias or guttering.</p></div>
      <div class="decision-card"><h3>Full Roof Scaffold</h3><p><strong>£1,350–£2,600</strong><br>Full perimeter scaffold for roof replacement on a standard semi or detached.</p></div>
      <div class="decision-card"><h3>Extension Scaffold</h3><p><strong>£650–£1,300</strong><br>Side or rear scaffold for extension builds; extra weeks typically £50–£150 each.</p></div>
      <div class="decision-card"><h3>Commercial Scaffold</h3><p><strong>Individually quoted</strong><br>Multi-storey, loading bays, complex access and commercial refurbishments.</p></div>
      <div class="decision-card"><h3>Temporary Roofing</h3><p><strong>Additional cost</strong><br>Added to a scaffold package — price depends on span and duration.</p></div>
    </div>
  </div>
</section>

<section class="section section-dark hex-texture">
  <div class="container">
    <h2>How to Get an Accurate Quote</h2>
    <div class="process-steps">
      <div class="process-step"><div class="process-num">1</div><div><h3>Describe Your Project</h3><p>Tell us the job type, property size and approximate height. Photos of the property and access help us prepare a more accurate figure faster.</p></div></div>
      <div class="process-step"><div class="process-num">2</div><div><h3>Site Visit If Needed</h3><p>For complex jobs we will arrange a brief site visit before quoting. For most standard residential jobs, we can quote from photos and a description.</p></div></div>
      <div class="process-step"><div class="process-num">3</div><div><h3>Receive Your Quote</h3><p>We provide clear, itemised quotations. No hidden charges. If a highway licence is required we will include it and advise on the process.</p></div></div>
    </div>
    <div class="hero-cta-row" style="margin-top:2rem;">
      <a class="btn btn-primary" href="/quote">Request a Free Quote</a>
      <a class="btn btn-outline" href="tel:{NAP['phone_e164']}">Call {NAP['phone']}</a>
    </div>
  </div>
</section>
"""
        + guide_closing("scaffolding-cost-essex")
        + related_guides_section("scaffolding-cost-essex")
    )
    write(
        "guides/scaffolding-cost-essex/index.html",
        render_page(
            title="Scaffolding Prices in Essex: 2026 Cost Guide | Axis",
            desc="Scaffolding cost guide for Essex homeowners and contractors — typical price ranges for domestic, roof, chimney and extension jobs. Free quotes.",
            path="/guides/scaffolding-cost-essex",
            body=cost_guide_body,
            breadcrumb_items=[("Home", "/"), ("Guides", "/guides"), ("Scaffolding Cost Essex", "/guides/scaffolding-cost-essex")],
        ),
    )

    need_scaffold_body = (
        inner_hero(
            [("Home", "/"), ("Guides", "/guides"), ("Do I Need Scaffolding?", "/guides/do-i-need-scaffolding")],
            "Do I Need Scaffolding for My Project?",
            "A practical guide to help you work out whether your building or repair project requires scaffold access — and what the alternatives are.",
        )
        + f"""
<section class="section section-light hex-texture">
  <div class="container direct-answer">
    <h2>The Short Answer</h2>
    <p>You almost certainly need scaffolding if trades need to work at height for more than a brief task, if they need both hands free to work safely, or if the job requires materials to be positioned at roof level. A ladder may be sufficient for a single inspection or brief one-handed task. If in doubt, a CISRS-qualified scaffolder can advise — call <a href="tel:{NAP['phone_e164']}">{NAP['phone']}</a> for a no-obligation discussion.</p>
  </div>
</section>

<section class="section section-dark hex-texture">
  <div class="container">
    <h2>Jobs That Typically Require Scaffolding</h2>
    <div class="decision-grid">
      <div class="decision-card"><h3>Roof Replacement</h3><p>Any full or partial roof replacement requires a scaffold to allow roofers to work safely and to land materials at roof level. No reputable roofer will re-roof from a ladder.</p></div>
      <div class="decision-card"><h3>Chimney Repointing or Rebuild</h3><p>Chimney work at or above roof level requires a stable working platform. A chimney scaffold is a small but essential structure for this type of job.</p></div>
      <div class="decision-card"><h3>External Rendering</h3><p>Rendering requires a renderer to work across the full face of a wall at height with both hands. A scaffold provides the working platform and access staging needed.</p></div>
      <div class="decision-card"><h3>Fascia, Soffit and Guttering</h3><p>Replacing guttering or roofline materials around the full perimeter of a property requires access at eaves height — typically a scaffold or tower, depending on height.</p></div>
      <div class="decision-card"><h3>Extensions</h3><p>As an extension rises past ground floor, scaffold access is required for bricklayers and other trades working on upper walls and the roof structure.</p></div>
      <div class="decision-card"><h3>Window and Cladding Work</h3><p>Upper-floor window replacement, cladding installation or external insulation work all typically require scaffold access for safe two-handed working.</p></div>
    </div>
  </div>
</section>

<section class="section section-light hex-texture">
  <div class="container">
    <h2>When a Ladder May Be Sufficient</h2>
    <p>For a licensed tradesperson carrying out a brief task — cleaning a single gutter section, inspecting a roof, replacing a single tile — a ladder used with the correct technique may be appropriate under a risk assessment. This is the roofer's or contractor's decision, not the homeowner's. Where work involves sustained activity, both hands being needed, or working near a roof edge, scaffold is the appropriate solution.</p>
    <h2>Working at Height Regulations</h2>
    <p>The Work at Height Regulations 2005 require that all work at height is properly planned, appropriately supervised and carried out by competent people using appropriate equipment. This applies to all trades working on your property, not just scaffolders. If a tradesperson is proposing to carry out significant work at height without a scaffold or other collective protective measure, it is worth asking how they are meeting this requirement.</p>
    <div class="hero-cta-row" style="margin-top:1.5rem;">
      <a class="btn btn-primary" href="/quote">Get a Free Quote</a>
      <a class="btn btn-outline" href="tel:{NAP['phone_e164']}">Call {NAP['phone']}</a>
    </div>
  </div>
</section>
"""
        + guide_closing("do-i-need-scaffolding")
        + related_guides_section("do-i-need-scaffolding")
    )
    write(
        "guides/do-i-need-scaffolding/index.html",
        render_page(
            title="How to Tell If You Need Scaffolding | Axis Scaffolding",
            desc="Find out whether your building or repair project needs scaffolding. Practical guidance on when scaffold is required and when a ladder may be sufficient.",
            path="/guides/do-i-need-scaffolding",
            body=need_scaffold_body,
            breadcrumb_items=[("Home", "/"), ("Guides", "/guides"), ("Do I Need Scaffolding?", "/guides/do-i-need-scaffolding")],
        ),
    )

    licence_guide_body = (
        inner_hero(
            [("Home", "/"), ("Guides", "/guides"), ("Highway Licence for Scaffolding", "/guides/highway-licence-scaffolding")],
            "Does Scaffolding on a Pavement Need a Licence?",
            "A plain-English guide to Section 169 highway licences for scaffolding over pavements and roads in Essex — when you need one, how to get one, and what it costs.",
        )
        + f"""
<section class="section section-light hex-texture">
  <div class="container direct-answer">
    <h2>Yes — a Licence Is Required</h2>
    <p>If scaffolding overhangs or occupies any part of a public highway — including the pavement in front of your property — a licence under <strong>Section 169 of the Highways Act 1980</strong> is required before erection begins. The licence is applied for by the scaffolding contractor, not the homeowner. Axis Scaffolding identifies the requirement at quotation stage and handles the application for you.</p>
  </div>
</section>

<section class="section section-dark hex-texture">
  <div class="container">
    <h2>What Is a Section 169 Licence?</h2>
    <p>A Section 169 licence (also called a "scaffolding licence" or "highway licence") is a formal permission granted by the highway authority — in most of Essex this is Essex County Council (Essex Highways); in Southend-on-Sea it is Southend-on-Sea City Council — to occupy or overhang the public highway with a scaffold structure. It specifies conditions including the scaffold footprint, lighting and signing requirements, and the permitted duration.</p>
    <h2>When Do You Need One?</h2>
    <div class="decision-grid">
      <div class="decision-card"><h3>Pavement Overhang</h3><p>If any part of the scaffold — including ties, standards or boards — extends over the public footpath, a licence is required even if the scaffold base is on private land.</p></div>
      <div class="decision-card"><h3>Scaffold on the Highway</h3><p>If scaffold base plates or any structure is positioned on the public footpath or road surface, a licence is required.</p></div>
      <div class="decision-card"><h3>Protective Fans or Gantries</h3><p>Covered walkways or protective fans over a pavement also require a licence regardless of whether they touch the ground.</p></div>
      <div class="decision-card decision-card-urgent"><h3>Not Required If Fully On Private Land</h3><p>If the scaffold is entirely within the property boundary, away from the highway, no Section 169 licence is needed — though planning restrictions may still apply.</p></div>
    </div>
    <h2>How Long Does It Take?</h2>
    <p><strong>Essex Highways</strong> states that it processes a scaffold licence application within 15 working days; a licence is valid for two weeks from issue and can be extended up to 26 weeks. <strong>Southend-on-Sea City Council</strong> asks for at least 28 days' notice, and requires a licence for any projection over the highway at any height. Raise the requirement as early as you can &mdash; Axis Scaffolding will flag it at quotation stage.</p>
    <h2>What Does It Cost?</h2>
    <p>Fees are set by the council. The applicant must also hold public liability insurance of at least &pound;10 million. We will confirm the licence cost with your quotation. Official guidance: <a href="https://www.essexhighways.org" rel="noopener">Essex Highways</a> and <a href="https://www.southend.gov.uk" rel="noopener">Southend-on-Sea City Council</a>.</p>
    <div class="hero-cta-row" style="margin-top:2rem;">
      <a class="btn btn-primary" href="/quote">Get a Free Quote</a>
      <a class="btn btn-outline" href="tel:{NAP['phone_e164']}">Call {NAP['phone']}</a>
    </div>
  </div>
</section>
"""
        + guide_closing("highway-licence-scaffolding")
        + related_guides_section("highway-licence-scaffolding")
    )
    write(
        "guides/highway-licence-scaffolding/index.html",
        render_page(
            title="Scaffolding Highway Licence Essex | Section 169 Guide",
            desc="Do you need a licence for scaffolding on a pavement in Essex? Plain-English guide to Section 169 highway licences — when required, how to apply.",
            path="/guides/highway-licence-scaffolding",
            body=licence_guide_body,
            breadcrumb_items=[("Home", "/"), ("Guides", "/guides"), ("Highway Licence", "/guides/highway-licence-scaffolding")],
        ),
    )

    SRC_NOTE = '<p class="source-note">Sources checked October 2026: {links}</p>'
    inspection_guide_body = (
        inner_hero(
            [("Home", "/"), ("Guides", "/guides"), ("Scaffold Inspections", "/guides/scaffold-inspection-requirements")],
            "Scaffold Inspections: What the Law Requires",
            "When a scaffold must be inspected, who is allowed to do it and what to ask your scaffolder for.",
        )
        + f"""
<section class="section section-light hex-texture">
  <div class="container direct-answer">
    <h2>The Short Answer</h2>
    <p>Yes. HSE says the law requires inspection of scaffolding from which a person might fall <strong>2 metres or more</strong>, with a report issued by a competent person <strong>on completion and at least weekly after that</strong>. It may also need inspecting after bad weather, and always after any modification. Scaffold tags are not a legal requirement, but they are a useful visible sign that an inspection has happened.</p>
  </div>
</section>

<section class="section section-dark hex-texture">
  <div class="container">
    <h2>When Is a Scaffold Inspected?</h2>
    <div class="decision-grid">
      <div class="decision-card"><h3>Before First Use</h3><p>A scaffold should be inspected in position after it is built, and before anyone uses it. This is the handover inspection.</p></div>
      <div class="decision-card"><h3>At Least Weekly</h3><p>Where a person might fall 2 metres or more, the scaffold needs a further inspection and report at least weekly while it is up. The regulations say the platform must have been inspected within the previous 7 days.</p></div>
      <div class="decision-card"><h3>After Bad Weather</h3><p>High winds, heavy rain or an impact can affect a scaffold. HSE says inspection may also be required after bad weather.</p></div>
      <div class="decision-card"><h3>After Any Alteration</h3><p>If a scaffold is modified, for example when a lift is added or a board is moved, it must be inspected again before use.</p></div>
    </div>
    <h2>Who Can Inspect a Scaffold?</h2>
    <p>The inspection must be done by a <strong>competent person</strong>: someone whose knowledge, training and experience suit the type and complexity of the scaffold. HSE also says scaffolds should only be designed, erected, altered and dismantled by competent people, under the direction of a competent supervisor. Scaffolders hold a CISRS card as evidence of their training; you can check a card on the <a href="https://cardchecker.nocn.org/" target="_blank" rel="noopener">NOCN card checker</a>.</p>
    <h2>What Is the Inspection Report?</h2>
    <p>The inspection is recorded in a written report, which notes any defect that could create a risk and any action taken. Under the Work at Height Regulations 2005 the report must be provided within 24 hours of completing the inspection. Tags and certificates supplement the report; they do not replace it.</p>
  </div>
</section>

<section class="section section-light hex-texture">
  <div class="container">
    <h2>What to Ask Your Scaffolder For</h2>
    <ul class="usp-list">
      <li>The inspection record or certificate when the scaffold is handed over</li>
      <li>When the next inspection is due</li>
      <li>Evidence that the people building it are CISRS-qualified</li>
      <li>Who to call if the scaffold is damaged or looks wrong. Do not use a scaffold you think is unsafe</li>
    </ul>
    <h2>What You Get From Axis Scaffolding</h2>
    <p>Axis Scaffolding hands over a scaffold inspection certificate on every job, and our CISRS-qualified team checks the scaffold routinely through the hire period. Tell us who needs access (roofer, solar installer, builder) and we will tell you what the scaffold needs.</p>
    <div class="hero-cta-row" style="margin-top:1.5rem;">
      <a class="btn btn-primary" href="/quote">Get a Free Quote</a>
      <a class="btn btn-outline" href="tel:{NAP['phone_e164']}">Call {NAP['phone']}</a>
    </div>
    {SRC_NOTE.format(links='<a href="https://www.hse.gov.uk/construction/faq-scaffold.htm" target="_blank" rel="noopener">HSE &mdash; scaffolding</a> &middot; <a href="https://www.legislation.gov.uk/uksi/2005/735/regulation/12" target="_blank" rel="noopener">Work at Height Regulations 2005, reg. 12</a> &middot; <a href="https://www.hse.gov.uk/work-at-height/the-law.htm" target="_blank" rel="noopener">HSE &mdash; the law</a>')}
  </div>
</section>
"""
        + guide_closing("scaffold-inspection-requirements")
        + related_guides_section("scaffold-inspection-requirements")
    )
    write(
        "guides/scaffold-inspection-requirements/index.html",
        render_page(
            title="Scaffold Inspections: What the Law Requires | Axis",
            desc="How often must a scaffold be inspected? What HSE and the Work at Height Regulations 2005 require, who can inspect, and what to ask your scaffolder.",
            path="/guides/scaffold-inspection-requirements",
            body=inspection_guide_body,
            breadcrumb_items=[("Home", "/"), ("Guides", "/guides"), ("Scaffold Inspections", "/guides/scaffold-inspection-requirements")],
        ),
    )

    roof_solar_guide_body = (
        inner_hero(
            [("Home", "/"), ("Guides", "/guides"), ("Roof and Solar Scaffolding", "/guides/scaffolding-for-roof-and-solar-work")],
            "Scaffolding for Roof and Solar Panel Work",
            "What HSE guidance says about edge protection, fragile roofs and ladders, and what it means when you are having a roof replaced or solar panels installed.",
        )
        + f"""
<section class="section section-light hex-texture">
  <div class="container direct-answer">
    <h2>The Short Answer</h2>
    <p>For a re-roof or a solar install on a pitched roof, yes, you should expect scaffolding. HSE guidance is that <strong>sloping roofs require scaffolding</strong> to prevent people or materials falling from the edge, with edge protection at the eaves. Secured ladders and roof ladders are only for tasks that last minutes, and a roof replacement or solar install takes days.</p>
  </div>
</section>

<section class="section section-dark hex-texture">
  <div class="container">
    <h2>What HSE Guidance Says</h2>
    <div class="decision-grid">
      <div class="decision-card"><h3>Edge Protection</h3><p>Sloping roofs require scaffolding to prevent falls from the edge. Edge protection is needed at the eaves, and on terraced properties at both the front and the rear.</p></div>
      <div class="decision-card"><h3>Ladders Are for Minutes</h3><p>For brief tasks lasting only minutes, properly secured ladders and roof ladders may be used. Anything longer needs a proper platform.</p></div>
      <div class="decision-card"><h3>Treat Every Roof as Fragile</h3><p>HSE says all roofs should be treated as fragile until a competent person has confirmed they are not. Nobody should assume a sheeted roof, ridge or purlin will take their weight.</p></div>
      <div class="decision-card"><h3>Plan the Work</h3><p>Under the Work at Height Regulations 2005, employers and those in control must make sure work at height is properly planned, supervised and carried out by competent people, after assessing the risks.</p></div>
    </div>
    <h2>What This Means for You</h2>
    <p>Your roofer or solar installer plans and carries out the roof work; the scaffold is the access they work from. Ask your contractor how they are meeting these requirements, who is arranging the scaffold, and what dates they need it for. Axis Scaffolding works with homeowners and contractors, and will tell you what the job needs when we assess it.</p>
  </div>
</section>

<section class="section section-light hex-texture">
  <div class="container">
    <h2>Timelines to Plan Around</h2>
    <p>Typical figures, not guarantees: a standard domestic re-roof takes two to five working days on site with the scaffold up for two to four weeks, and a home solar install typically takes one to three days with the scaffold up for days rather than weeks. If the scaffold goes over a pavement, allow for the licence timescale: Essex Highways states 15 working days and Southend-on-Sea City Council asks for at least 28 days' notice. See our <a href="/guides/highway-licence-scaffolding">licence guide</a>.</p>
    <h2>Find Your Job</h2>
    <ul class="area-pills">
      <li><a class="area-pill-link" href="/services/roof-replacement-scaffolding">Roof Replacement Scaffolding</a></li>
      <li><a class="area-pill-link" href="/services/solar-panel-scaffolding">Solar Panel Scaffolding</a></li>
      <li><a class="area-pill-link" href="/services/chimney-scaffolding">Chimney Scaffolding</a></li>
    </ul>
    <div class="hero-cta-row" style="margin-top:1.5rem;">
      <a class="btn btn-primary" href="/quote">Get a Free Quote</a>
      <a class="btn btn-outline" href="tel:{NAP['phone_e164']}">Call {NAP['phone']}</a>
    </div>
    {SRC_NOTE.format(links='<a href="https://www.hse.gov.uk/construction/safetytopics/roofwork.htm" target="_blank" rel="noopener">HSE &mdash; roof work</a> &middot; <a href="https://www.hse.gov.uk/work-at-height/the-law.htm" target="_blank" rel="noopener">HSE &mdash; the law</a>')}
  </div>
</section>
"""
        + guide_closing("scaffolding-for-roof-and-solar-work")
        + related_guides_section("scaffolding-for-roof-and-solar-work")
    )
    write(
        "guides/scaffolding-for-roof-and-solar-work/index.html",
        render_page(
            title="Scaffolding for Roof and Solar Panel Work | Axis",
            desc="Do roof replacements and solar installs need scaffolding? What HSE guidance says about edge protection, fragile roofs and ladders, in plain English.",
            path="/guides/scaffolding-for-roof-and-solar-work",
            body=roof_solar_guide_body,
            breadcrumb_items=[("Home", "/"), ("Guides", "/guides"), ("Roof and Solar Scaffolding", "/guides/scaffolding-for-roof-and-solar-work")],
        ),
    )

    # ── Six further guides: each answers one question a customer actually asks,
    # using only facts already published on the site or verified against HSE /
    # Essex Highways / CISRS pages (see the "Sources" line where one applies).
    def _cta_row() -> str:
        return f"""<div class="hero-cta-row" style="margin-top:1.5rem;">
      <a class="btn btn-primary" href="/quote">Get a Free Quote</a>
      <a class="btn btn-outline" href="tel:{NAP['phone_e164']}">Call {NAP['phone']}</a>
    </div>"""

    def _cards(items: list[tuple[str, str]]) -> str:
        return '<div class="decision-grid">' + "".join(
            f'<div class="decision-card"><h3>{t}</h3><p>{d}</p></div>' for t, d in items
        ) + "</div>"

    def _src(*links: tuple[str, str]) -> str:
        return '<p class="source-note">Sources checked October 2026: ' + " &middot; ".join(
            f'<a href="{u}" target="_blank" rel="noopener">{t}</a>' for t, u in links
        ) + "</p>"

    def _guide(slug: str, crumb: str, h1: str, hero: str, meta_title: str, meta_desc: str, answer: str, dark: str, light: str) -> None:
        body = (
            inner_hero([("Home", "/"), ("Guides", "/guides"), (crumb, f"/guides/{slug}")], h1, hero)
            + f"""
<section class="section section-light hex-texture">
  <div class="container direct-answer">
    <h2>The Short Answer</h2>
    {answer}
  </div>
</section>

<section class="section section-dark hex-texture">
  <div class="container">
    {dark}
  </div>
</section>

<section class="section section-light hex-texture">
  <div class="container">
    {light}
    {_cta_row()}
  </div>
</section>
"""
            + guide_closing(slug)
            + related_guides_section(slug)
        )
        write(
            f"guides/{slug}/index.html",
            render_page(
                title=meta_title, desc=meta_desc, path=f"/guides/{slug}", body=body,
                breadcrumb_items=[("Home", "/"), ("Guides", "/guides"), (crumb, f"/guides/{slug}")],
            ),
        )

    _guide(
        "scaffolding-hire-essex", "Scaffolding Hire in Essex",
        "Scaffolding Hire in Essex: How It Works",
        "What scaffolding hire actually includes, how long a hire period lasts and what to ask before you book.",
        "Scaffolding Hire in Essex: How It Works | Axis",
        "Scaffolding hire in Essex explained: what is included, typical hire periods, extra-week costs and why scaffold is erected by qualified scaffolders.",
        "<p>In Essex, scaffolding hire normally means the scaffold is <strong>supplied, erected, inspected and dismantled for you</strong> by qualified scaffolders, for an agreed hire period. At Axis Scaffolding we hire scaffold as a complete, erected service. We do not generally supply materials for self-erection, because scaffold must be erected, altered and dismantled by competent people.</p>",
        f"""<h2>What Is Included in a Hire?</h2>
    {_cards([
        ("Supply", "The scaffold tube, fittings, boards, guardrails and toe boards for your job, sized to your property."),
        ("Erection", "CISRS-qualified operatives erect it to the agreed specification. A standard house is typically half a day to a full day."),
        ("Inspection", "A scaffold inspection certificate is handed over, with routine checks through the hire period."),
        ("Dismantling", "We return to strike and clear the scaffold when your work is finished, and the dismantle is part of the hire."),
    ])}
    <h2>How Long Is a Hire Period?</h2>
    <p>Hire is usually priced for a set period, often two to four weeks for a domestic job, with longer periods for builds such as extensions. If your job overruns, extra weeks typically cost around &pound;50&ndash;&pound;150 each, so tell us your contractor's dates when you enquire and we will plan the hire around them. See <a href="/guides/how-long-does-scaffolding-stay-up">how long scaffolding stays up for each type of job</a>.</p>""",
        f"""<h2>Can I Hire Scaffold and Put It Up Myself?</h2>
    <p>Not from us. HSE says scaffolds should be designed, erected, altered and dismantled only by competent people, under the direction of a competent supervisor. That is why our hire includes qualified erection and dismantling.</p>
    <h2>What Is Not Included?</h2>
    <p>A highway licence, where scaffold is on or over a pavement, is a separate cost, and the scaffolding contractor applies for it (see our <a href="/guides/highway-licence-scaffolding">licence guide</a>). Extra weeks and alterations during the hire are quoted separately.</p>
    <h2>Scaffolding Hire Near You</h2>
    <p>We are based in Rayleigh and cover <a href="/areas/rayleigh">Rayleigh</a>, <a href="/areas/southend">Southend</a>, <a href="/areas/benfleet">Benfleet</a>, <a href="/areas/basildon">Basildon</a>, <a href="/areas/chelmsford">Chelmsford</a> and the rest of <a href="/areas">South Essex</a>. For typical prices, see the <a href="/guides/scaffolding-cost-essex">scaffolding cost guide</a>.</p>
    {_src(("HSE &mdash; scaffolding", "https://www.hse.gov.uk/construction/faq-scaffold.htm"))}""",
    )

    _guide(
        "choose-a-scaffolding-company", "Choosing a Scaffolding Company",
        "How to Choose a Scaffolding Company: 8 Questions to Ask",
        "A short checklist to separate qualified, insured scaffolders from the rest before you accept a quote.",
        "How to Choose a Scaffolding Company: 8 Questions | Axis",
        "Eight questions to ask any scaffolding company in Essex before you book: qualifications, insurance, inspections, licences, quotes and reviews.",
        "<p>Ask for proof, not promises: <strong>CISRS cards</strong> for the people erecting the scaffold, evidence of <strong>public liability insurance</strong>, a <strong>scaffold inspection certificate</strong> at handover, who will handle any <strong>highway licence</strong>, and a written, itemised quote. A good scaffolder will answer all of it without hesitation.</p>",
        f"""<h2>The 8 Questions</h2>
    {_cards([
        ("1. Are your scaffolders CISRS-qualified?", "CISRS cards show training in scaffolding. You can check a card on the <a href='https://cardchecker.nocn.org/' target='_blank' rel='noopener'>NOCN card checker</a>."),
        ("2. What insurance do you hold?", "Ask to see public liability cover. Essex Highways requires &pound;10 million public liability from anyone applying for a scaffold licence. Axis holds &pound;10 million."),
        ("3. Who inspects the scaffold?", "HSE says a competent person must inspect a scaffold from which a person might fall 2 metres or more, on completion and at least weekly. We hand over an inspection certificate on every job."),
        ("4. Will I need a licence, and who applies?", "If scaffold is on or over a pavement or road, a licence is needed, and the contractor applies. Essex Highways states 15 working days; Southend-on-Sea City Council asks for 28 days' notice."),
        ("5. Is the quote itemised and in writing?", "It should state the scaffold, hire period, extra-week rate, and any licence cost. Ours are clear, itemised and no-obligation."),
        ("6. What happens if the job overruns?", "Ask the weekly rate for extra time before you agree. Typical extra weeks run around &pound;50&ndash;&pound;150."),
        ("7. Who dismantles it, and when?", "Dismantling should be included and scheduled with you. Ours is part of the hire."),
        ("8. What do other customers say?", f"Read recent reviews. Axis has {APPROVED_RATING['ratingValue']} from {APPROVED_RATING['reviewCount']} Google reviews, which you can read on our Google profile."),
    ])}""",
        f"""<h2>Why Local Matters</h2>
    <p>A scaffolder based nearby can respond quickly, knows local access and parking, and is easier to reach if something changes mid-job. We are based in Rayleigh and aim to respond to quote requests within one working day.</p>
    <p>Related: <a href="/guides/scaffold-inspection-requirements">what the law requires for scaffold inspections</a>, <a href="/guides/scaffolding-cost-essex">what scaffolding costs in Essex</a>, and <a href="/about">about Axis Scaffolding</a>.</p>
    {_src(("HSE &mdash; scaffolding", "https://www.hse.gov.uk/construction/faq-scaffold.htm"), ("NOCN card checker", "https://cardchecker.nocn.org/"))}""",
    )

    _guide(
        "commercial-industrial-scaffolding-essex", "Commercial and Industrial Scaffolding",
        "Commercial and Industrial Scaffolding in Essex: What a Contractor Needs",
        "What builders, developers and property managers should expect from a scaffolding contractor on a commercial or industrial job.",
        "Commercial and Industrial Scaffolding Essex | Axis",
        "Commercial and industrial scaffolding in Essex: surveys, RAMS, inspections, loading bays and programme planning for builders, developers and property managers.",
        "<p>A commercial or industrial scaffold should come with a <strong>site survey, risk assessments and method statements (RAMS)</strong>, qualified erection, <strong>inspections and a handover certificate</strong>, and a programme that matches yours. Axis Scaffolding provides RAMS on request and quotes commercial and industrial work individually after a survey.</p>",
        f"""<h2>What a Commercial Job Needs</h2>
    {_cards([
        ("Site survey and design", "Access, scale and loading are assessed before a quotation, so the scaffold is designed for the building, not guessed."),
        ("RAMS", "Risk assessments and method statements are available on request, and can be tailored to your principal contractor's requirements."),
        ("Inspections and handover", "HSE says a scaffold from which a person might fall 2 metres or more needs a competent person's inspection on completion and at least weekly. We hand over an inspection certificate."),
        ("Loading bays and access", "Where materials must reach height, loading bays can be integrated at any stage of the scaffold."),
        ("Programme and hire", "Long-term hire can match your programme, with planned erection and strike dates."),
        ("Licences", "If scaffold is on or over a pavement, a highway licence is needed and the contractor applies for it."),
        ("Bespoke design", "For specialised jobs where a standard scaffold configuration will not do, a bespoke scaffold design can be produced. Standard jobs do not need one."),
    ])}""",
        f"""<h2>Who We Work With</h2>
    <p>Builders, principal contractors, developers, property managers and the owners of offices, retail units, schools and industrial buildings. Commercial and industrial jobs are priced individually after a survey, because size, height, access and duration vary so much.</p>
    <p>See our <a href="/services/commercial-scaffolding">commercial scaffolding</a>, <a href="/services/industrial-scaffolding">industrial scaffolding</a>, <a href="/services/loading-bay-scaffolding">loading bay</a> and <a href="/services/scaffold-supply-erection">supply and erection</a> pages, or our <a href="/contractors">builders and contractors</a> page. We cover <a href="/areas/southend">Southend</a>, <a href="/areas/chelmsford">Chelmsford</a>, <a href="/areas/basildon">Basildon</a>, <a href="/areas/rayleigh">Rayleigh</a> and the rest of <a href="/areas">Essex</a>.</p>
    {_src(("HSE &mdash; scaffolding", "https://www.hse.gov.uk/construction/faq-scaffold.htm"), ("Work at Height Regulations 2005", "https://www.legislation.gov.uk/uksi/2005/735/regulation/12"))}""",
    )

    _guide(
        "emergency-scaffolding-storm-damage", "Emergency Scaffolding",
        "Storm Damage and Emergency Scaffolding: What to Do",
        "If your roof or building has been damaged and needs urgent access, here is what to do first and what to tell us.",
        "Emergency Scaffolding After Storm Damage: What to Do | Axis",
        "Storm-damaged roof or urgent access needed in Essex? What to do first, what to tell a scaffolder, and how Axis Scaffolding handles urgent enquiries.",
        "<p>Stay off the roof, keep people away from the damaged area, and <strong>call a scaffolder as early as you can</strong>. Axis Scaffolding prioritises urgent enquiries and takes emergency calls out of hours. Tell us the address, what needs access, and whether the scaffold will need to go over a pavement, and we will tell you what is possible and how quickly.</p>",
        f"""<h2>What to Do First</h2>
    {_cards([
        ("Keep people clear", "Keep people and pets away from the damaged area and from anything that could fall."),
        ("Stay off the roof", "HSE says all roofs should be treated as fragile until a competent person has confirmed they are not. Do not climb up to look."),
        ("Take photos from the ground", "Photographs of the damage help your roofer, builder and insurer, and help us understand what access is needed."),
        ("Call early", "Urgent access can need planning, especially if it goes over a pavement. The earlier you call, the more options you have."),
    ])}
    <h2>What to Tell Us When You Call</h2>
    <ul class="usp-list">
      <li>The address and a rough idea of the building (house, flat, shop, unit)</li>
      <li>Which part is damaged (roof, chimney, wall, gable) and how high it is</li>
      <li>Whether scaffold will be on or over a pavement or road</li>
      <li>Who is doing the repair, and when they can start</li>
      <li>Any access issues: narrow driveway, gates, parking</li>
    </ul>""",
        f"""<h2>What Happens Next</h2>
    <p>We assess access and the scaffold needed, give you a clear quote, and schedule erection as quickly as the job allows. Out-of-hours and same-day attendance may carry a premium. Once the repair is complete we dismantle and clear the scaffold. If a temporary roof is needed to keep the weather out, see <a href="/services/temporary-roofing">temporary roofing</a>.</p>
    <p>More detail on our <a href="/services/emergency-scaffolding">emergency scaffolding service</a>, or read what <a href="/guides/scaffolding-for-roof-and-solar-work">HSE guidance says about roof work</a>.</p>
    {_src(("HSE &mdash; roof work", "https://www.hse.gov.uk/construction/safetytopics/roofwork.htm"))}""",
    )

    _guide(
        "how-long-does-scaffolding-stay-up", "How Long Scaffolding Stays Up",
        "How Long Does Scaffolding Stay Up? Typical Times by Job",
        "A realistic guide to erection time and hire length for the most common jobs on a home.",
        "How Long Does Scaffolding Stay Up? By Job | Axis",
        "How long does scaffolding stay up? Typical erection and hire times for a re-roof, solar install, chimney, render and extension, and what makes a job run longer.",
        "<p>Most scaffolds go up in <strong>half a day to a day</strong>. How long they stay up depends on the job: a solar install is usually days, a chimney repair one to two weeks, a re-roof or render two to four weeks, and an extension four to eight weeks. These are typical figures, not guarantees; your quote confirms the real ones.</p>",
        f"""<h2>Typical Times by Job</h2>
    {_cards([
        ("Solar panel install", "The install itself typically takes one to three days, so the scaffold is up for days rather than weeks. <a href='/services/solar-panel-scaffolding'>Solar scaffolding</a>."),
        ("Chimney repair", "Repointing typically takes one to three days once access is in place, and the scaffold is usually up for one to two weeks. <a href='/services/chimney-scaffolding'>Chimney scaffolding</a>."),
        ("Roof replacement", "A typical domestic re-roof takes two to five working days on site; the scaffold is normally up for two to four weeks. <a href='/services/roof-replacement-scaffolding'>Roof replacement scaffolding</a>."),
        ("Rendering and painting", "Rendering typically takes four days to three weeks and cement-based render usually needs 7&ndash;14 days to dry before painting. Scaffold is normally up two to four weeks. <a href='/services/render-scaffolding'>Render scaffolding</a>."),
        ("Extension", "Scaffold is typically up for four to eight weeks, and a loft conversion typically takes six to twelve weeks or more. <a href='/services/extension-loft-scaffolding'>Extension and loft scaffolding</a>."),
    ])}""",
        f"""<h2>What Makes a Job Run Longer?</h2>
    <ul class="usp-list">
      <li>Bad weather, which can stop roofing, rendering and brickwork</li>
      <li>Problems found once work starts, such as rotted timbers</li>
      <li>Materials or trades arriving late</li>
      <li>Changes to the scope, such as an extra elevation</li>
    </ul>
    <h2>What Happens If It Overruns?</h2>
    <p>Tell us as early as you can. Extra weeks typically cost around &pound;50&ndash;&pound;150 each, and we will agree how to extend the hire with you before it runs on. For more on hire, see <a href="/guides/scaffolding-hire-essex">scaffolding hire in Essex</a>, and for prices see the <a href="/guides/scaffolding-cost-essex">cost guide</a>.</p>""",
    )

    _guide(
        "safe-scaffold-homeowner-checklist", "Safe Scaffold Checklist",
        "What a Safe Scaffold Looks Like: A Homeowner's Checklist",
        "You are not expected to inspect a scaffold, but you can check the basics and know what to ask for.",
        "What a Safe Scaffold Looks Like: Homeowner Checklist | Axis",
        "A plain-English checklist for homeowners: what a properly built scaffold has, what the law says about inspection, and what to do if something looks wrong.",
        "<p>A properly built scaffold has <strong>guardrails and toe boards, fully boarded platforms, and a record of inspection</strong>, and it has been erected by competent people. HSE says a scaffold from which a person might fall 2 metres or more must be inspected on completion and at least weekly. If something looks wrong, do not use it, and call the scaffolder.</p>",
        f"""<h2>What You Can See</h2>
    {_cards([
        ("Guardrails and toe boards", "Working platforms should have guardrails and toe boards. Our scaffolds are built with scaffold boards, guardrails and toe boards."),
        ("Boarded platforms", "Platforms should be fully boarded, without gaps or loose boards."),
        ("Firm footing", "Base plates and boards spread the load on the ground. On block-paved or resin driveways, tell us when you enquire so we can plan."),
        ("A record of inspection", "You should be given an inspection certificate at handover. A visible tag is useful but is not a legal requirement; the written inspection is."),
    ])}""",
        f"""<h2>What to Do If Something Looks Wrong</h2>
    <p>If a board is loose, a guardrail is missing or the scaffold has been knocked or damaged, do not use it. Keep people away and call the scaffolder. HSE says a scaffold may need inspecting after bad weather and must be inspected after any modification.</p>
    <h2>Please Do Not Alter It Yourself</h2>
    <p>Only competent people should erect, alter or dismantle a scaffold. If a trade needs a change, such as an extra lift or a moved board, ask the scaffolder to make it. Read more in our guide to <a href="/guides/scaffold-inspection-requirements">scaffold inspections</a>, or see <a href="/guides/choose-a-scaffolding-company">how to choose a scaffolding company</a>.</p>
    {_src(("HSE &mdash; scaffolding", "https://www.hse.gov.uk/construction/faq-scaffold.htm"))}""",
    )


    _guide(
        "types-of-scaffolding", "Types of Scaffolding",
        "Types of Scaffolding: Which One Does Your Job Need?",
        "The main types of scaffold used on homes and commercial buildings in Essex, what each is for and how to tell which you need.",
        "Types of Scaffolding Explained: Which Do You Need? | Axis",
        "Independent, chimney, birdcage, loading bay, tower and temporary roof scaffolds explained in plain English, with what each is used for on homes and commercial sites.",
        "<p>Most house jobs use an <strong>independent tied scaffold</strong>, a freestanding frame built against the building. Smaller or specialist jobs use a <strong>chimney scaffold</strong>, a <strong>loading bay</strong>, a <strong>birdcage</strong> for interiors, a <strong>tower</strong> for short tasks, or a <strong>temporary roof</strong> over a roof job. We assess your job and tell you which one it needs.</p>",
        f"""<h2>The Main Types</h2>
    {_cards([
        ("Independent tied scaffold", "A freestanding frame built against the building and tied to it. This is the usual scaffold for houses: roof replacements, rendering, extensions and repairs. <a href='/services/residential-scaffolding'>Residential and domestic scaffolding</a>."),
        ("Chimney scaffold", "A smaller scaffold giving a working platform around a chimney stack for repointing, flashing or rebuilds. <a href='/services/chimney-scaffolding'>Chimney scaffolding</a>."),
        ("Loading bay", "A platform built into the scaffold so materials can be landed at height safely. <a href='/services/loading-bay-scaffolding'>Loading bay scaffolding</a>."),
        ("Birdcage", "A scaffold built inside a building, wide and low, for work on ceilings and high interior spaces."),
        ("Tower", "A freestanding tower for short, light tasks. A tower is not suitable for a roof job or any sustained work at the roof edge."),
        ("Temporary roof", "A scaffold-supported weatherproof roof over a building while its own roof is off. <a href='/services/temporary-roofing'>Temporary roofing</a>."),
    ])}""",
        f"""<h2>How to Tell Which You Need</h2>
    <ul class="usp-list">
      <li>Work on a house roof, walls or an extension: an independent tied scaffold</li>
      <li>Only a chimney stack: a chimney scaffold</li>
      <li>Materials need to reach height on a site: add a loading bay</li>
      <li>The roof is coming off in bad-weather months: ask about a temporary roof</li>
      <li>A short, light task a few metres up: a ladder or tower may do, but HSE says ladders are for tasks lasting minutes</li>
    </ul>
    <p>Awkward or one-off job? See <a href="/services/access-specialist-scaffolding">access and specialist scaffolding</a>. Not sure? Read <a href="/guides/do-i-need-scaffolding">do I need scaffolding?</a>, or describe your job on <a href="tel:{NAP['phone_e164']}">{NAP['phone']}</a> and we will tell you. Types, sizes and loading for tube-and-fitting scaffolds are set out in the NASC's TG20 guidance, which scaffolders work from.</p>
    {_src(("HSE &mdash; roof work", "https://www.hse.gov.uk/construction/safetytopics/roofwork.htm"), ("NASC &mdash; TG20 guide", "https://nasc.org.uk/product/tg20-21-operational-guide-hard-copy.html"))}""",
    )

    # ── Guides hub ───────────────────────────────────────────────────────────
    # Three genuine, differentiated guides (need? / cost? / licence?) with
    # no prior hub or cross-linking — this closes that gap rather than
    # leaving them as sitemap-only orphans.
    guides_cards = "".join(
        f"""
<article class="service-card">
  <h3>{g['title']}</h3>
  <p>{g['summary']}</p>
  <a href="/guides/{g['slug']}">Read Guide &rarr;</a>
</article>
"""
        for g in GUIDES
    )
    guides_index_body = (
        inner_hero(
            [("Home", "/"), ("Guides", "/guides")],
            "Scaffolding Guides",
            "Plain-English answers to the questions people ask before booking scaffolding in Essex — whether you need it, what it costs, and whether a licence is required.",
        )
        + f"""
<section class="section section-light hex-texture">
  <div class="container">
    <h2>Our Guides</h2>
    <div class="services-grid">{guides_cards}</div>
  </div>
</section>

<section class="cta-banner hex-texture">
  <div class="container cta-banner-inner">
    <div>
      <h2>Still not sure what you need?</h2>
      <p>Call us or request a free, no-obligation quote — we'll talk you through it.</p>
    </div>
    <div class="hero-cta-row">
      <a class="btn btn-light" href="tel:{NAP['phone_e164']}">{NAP['phone']}</a>
      <a class="btn btn-dark" href="/quote">Request a Quote</a>
    </div>
  </div>
</section>
"""
    )
    write(
        "guides/index.html",
        render_page(
            title="Scaffolding Guides | Axis Scaffolding Essex",
            desc="Plain-English guides to scaffolding in Essex: do you need it, what it costs, and whether a highway licence is required. From Axis Scaffolding Ltd, Rayleigh.",
            path="/guides",
            body=guides_index_body,
            breadcrumb_items=[("Home", "/"), ("Guides", "/guides")],
        ),
    )

    # ── Contractors / commercial page ─────────────────────────────────────
    contractors_body = (
        inner_hero(
            [("Home", "/"), ("Contractors", "/contractors")],
            "Scaffolding for Builders &amp; Contractors in Essex",
            "Axis Scaffolding Ltd works directly with builders, developers and principal contractors across South Essex. RAMS available. CISRS qualified. Trade enquiries welcome.",
        )
        + f"""
<section class="section section-light hex-texture">
  <div class="container direct-answer">
    <h2>A Reliable Scaffolding Partner for Essex Contractors</h2>
    <p>We work with builders, roofing contractors, developers and property managers across South Essex. Our CISRS-qualified team provides planned scaffold packages with clear communication, RAMS documentation when required, and a commitment to erection and strike timescales that keep your programme on track. Call <a href="tel:{NAP['phone_e164']}">{NAP['phone']}</a> to discuss a trade account or one-off project.</p>
  </div>
</section>

<section class="section section-dark hex-texture">
  <div class="container">
    <h2>What We Offer Contractors</h2>
    <div class="decision-grid">
      <div class="decision-card"><h3>RAMS on Request</h3><p>Risk Assessments and Method Statements available for commercial sites and principal contractors who require them before works begin.</p></div>
      <div class="decision-card"><h3>Planned Erection and Strike</h3><p>We work to agreed dates. If your programme changes, call us early — we will do our best to accommodate. We understand that site programmes flex.</p></div>
      <div class="decision-card"><h3>CISRS Qualified Team</h3><p>All operatives hold valid CISRS cards. You can verify qualifications on request. Full insurance documentation provided on request.</p></div>
      <div class="decision-card"><h3>Trade Enquiries Welcome</h3><p>We work with roofers, builders, developers and property managers on a repeat and one-off basis. Call to discuss your project or set up a trade account.</p></div>
      <div class="decision-card"><h3>Highway Licence Advice</h3><p>We identify licence requirements at the quotation stage and liaise with Essex Highways on your behalf where required.</p></div>
      <div class="decision-card"><h3>Emergency Response</h3><p>Storm-damaged roofs and urgent structural access don't wait. Call us directly for priority attendance on emergency jobs.</p></div>
    </div>
  </div>
</section>

<section class="section section-light hex-texture">
  <div class="container">
    <h2>Services Available to Contractors</h2>
    <p class="section-intro">The services builders, roofers and developers use most. Full list, including homeowner-facing services, on our <a href="/services">Services</a> page.</p>
    <div class="services-grid">
      {"".join(_service_card(SERVICES_BY_SLUG[slug]) for slug in [
          "commercial-scaffolding", "loading-bay-scaffolding", "scaffold-supply-erection",
          "roof-scaffolding", "temporary-roofing", "dismantling-scaffolding", "emergency-scaffolding",
      ])}
    </div>
  </div>
</section>

{review_strip("trade", "Trusted by Trades")}
<section class="cta-banner hex-texture">
  <div class="container cta-banner-inner">
    <div>
      <h2>Trade Enquiries Welcome</h2>
      <p>Call us to discuss your project or request a trade quotation &middot; CISRS qualified &middot; RAMS available</p>
    </div>
    <div class="hero-cta-row">
      <a class="btn btn-primary" href="tel:{NAP['phone_e164']}">{NAP['phone']}</a>
      <a class="btn btn-outline" href="/quote">Send an Enquiry</a>
    </div>
  </div>
</section>
"""
    )
    write(
        "contractors/index.html",
        render_page(
            title="Scaffolding for Builders &amp; Contractors | Axis Scaffolding",
            desc="Axis Scaffolding works with builders, roofers and developers across South Essex. CISRS qualified, RAMS available, trade enquiries welcome. Call 01702 820468.",
            path="/contractors",
            body=contractors_body,
            breadcrumb_items=[("Home", "/"), ("Contractors", "/contractors")],
        ),
    )

    for town, d in MORE_ESSEX_TOWNS.items():
        write(
            f"areas/{d['slug']}/index.html",
            render_page(
                title=area_title(town), desc=area_desc(town), path=f"/areas/{d['slug']}",
                body=essex_town_page_body(town, d),
                breadcrumb_items=[("Home", "/"), ("Areas", "/areas"), (town, f"/areas/{d['slug']}")],
            ),
        )

    # ── Areas hub ────────────────────────────────────────────────────────────
    # Was a hand-authored, frozen-in-time static file using an outdated nav/
    # footer/cookie-bar template (no "For Builders"/"Projects" nav items, a
    # dead "mobile-cta-bar" component, an inline-styled cookie bar) and
    # listing only 6 of the 12 real area pages. Migrated into the generator
    # so it always reflects AREA_DATA and the current site chrome — the same
    # single-source-of-truth principle the rest of the site already follows.
    areas_index_body = (
        inner_hero(
            [("Home", "/"), ("Areas", "/areas")],
            "Areas We Cover",
            "Axis Scaffolding Ltd is based in Rayleigh and provides residential, domestic and commercial scaffolding across South Essex. Find your area below for local details, real projects and a free quote.",
        )
        + f"""
<section class="section section-light hex-texture">
  <div class="container">
    <p class="direct-answer">Axis Scaffolding Ltd works from its base in Rayleigh and covers all of Essex, plus East London. Every job is CISRS-qualified and fully insured, and we aim to respond to every enquiry within one working day. Find your town below, then call {NAP['phone']} or ask for a free quote.</p>
    <h2>Our Core Towns</h2>
    {area_hub_list((n, d, False) for n, d in AREA_DATA.items())}
  </div>
</section>

<section class="section hex-texture">
  <div class="container">
    <h2>Also Serving</h2>
    <p class="section-intro">Beyond our core South Essex coverage above, we also regularly take on work in these areas.</p>
    {area_hub_list((n, d, False) for n, d in EXPANSION_AREA_DATA.items())}
  </div>
</section>

<section class="section section-light hex-texture">
  <div class="container">
    <h2>More Towns Across Essex</h2>
    <p class="section-intro">We work everywhere in Essex. These towns have their own pages too.</p>
    {area_hub_list((n, d, True) for n, d in MORE_ESSEX_TOWNS.items())}
  </div>
</section>

<section class="section section-light hex-texture">
  <div class="container">
    <h2>Not Sure Which Service You Need?</h2>
    <p class="section-intro">See the full range of scaffolding services we provide across these areas.</p>
    <p class="centered"><a class="btn btn-outline-orange" href="/services">View All Services &rarr;</a></p>
  </div>
</section>

<section class="cta-banner hex-texture">
  <div class="container cta-banner-inner">
    <div>
      <h2>Need Scaffolding in Your Area?</h2>
      <p>CISRS qualified &middot; Fully insured &middot; Free quotes &middot; South Essex</p>
    </div>
    <div class="hero-cta-row">
      <a class="btn btn-light" href="tel:{NAP['phone_e164']}">{NAP['phone']}</a>
      <a class="btn btn-dark" href="/quote">Request a Quote</a>
    </div>
  </div>
</section>
"""
    )
    write(
        "areas/index.html",
        render_page(
            title="Areas We Cover | Axis Scaffolding Essex",
            desc="Axis Scaffolding Ltd provides residential, commercial and roof scaffolding across South Essex from our Rayleigh base. Free quotes — call 01702 820468.",
            path="/areas",
            body=areas_index_body,
            breadcrumb_items=[("Home", "/"), ("Areas", "/areas")],
        ),
    )

    for area_name, area_data in AREA_DATA.items():
        write(
            f"areas/{area_data['slug']}/index.html",
            render_page(
                title=area_title(area_name),
                desc=area_desc(area_name),
                path=f"/areas/{area_data['slug']}",
                body=area_page_body(area_name, area_data),
                breadcrumb_items=[("Home", "/"), ("Areas", "/areas"), (area_name, f"/areas/{area_data['slug']}")],
            ),
        )

    # Expansion-tier area pages — previously hand-authored, frozen-in-time
    # files using an outdated nav/footer/cookie-bar template (see
    # PHASE_A_WEBSITE_AUDIT.md §2). Migrated into the generator so they
    # share the same current header/footer/canonical/quote-form/visual
    # system as every other page, same single-source-of-truth principle as
    # the /areas hub migration above.
    for area_name, area_data in EXPANSION_AREA_DATA.items():
        # A custom FAQPage schema built from this page's own real FAQs, not
        # the sitewide generic FAQS list (include_faq_schema=True would
        # render schema that doesn't match this page's visible FAQ content).
        area_faq_schema = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in area_data["faqs"]
            ],
        }
        write(
            f"areas/{area_data['slug']}/index.html",
            render_page(
                title=area_title(area_name),
                desc=area_desc(area_name),
                path=f"/areas/{area_data['slug']}",
                body=expansion_area_page_body(area_name, area_data),
                breadcrumb_items=[("Home", "/"), ("Areas", "/areas"), (area_name, f"/areas/{area_data['slug']}")],
                extra_schemas=[area_faq_schema],
            ),
        )

    thank_you_body = """
<section class="inner-hero hex-texture"><div class="container"><h1>Thank You — We'll Be In Touch!</h1><p>Your enquiry has been received. A member of the Axis Scaffolding team will contact you within 24 hours.</p><p>In the meantime, call us on <a href="tel:+441702820468">01702 820468</a> for urgent enquiries.</p><div class="hero-cta-row"><a class="btn btn-primary" href="/">Back to Home</a><a class="btn btn-outline-orange" href="/services">View Our Services</a></div></div></section>
"""
    write(
        "thank-you/index.html",
        """<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Thank You | Axis Scaffolding Essex – Scaffolding in Rayleigh, Essex</title>
  <meta name="description" content="Thank you for contacting Axis Scaffolding in Rayleigh. We will respond quickly regarding your scaffolding Essex enquiry.">
  <meta name="robots" content="noindex, nofollow">
  <link rel="canonical" href="https://www.axisscaffoldingessex.co.uk/thank-you">
  <link rel="stylesheet" href="/assets/css/style.css">
</head>
<body>
  <div id="mouse-glow" aria-hidden="true"></div>
  <a href="#main-content" class="sr-only focus:not-sr-only">Skip to main content</a>
  """ + nav() + """
  """ + moved_site_banner() + """
  <main id="main-content">""" + thank_you_body + """</main>
  """ + footer() + """
  """ + cookie_ui() + f"""
  {ga_config_script()}
  <script src="/assets/js/main.js" defer></script>
</body>
</html>
""",
    )

    notfound_body = f"""
<section class="inner-hero hex-texture">
  <div class="container">
    <p class="breadcrumb-nav"><a href="/">Home</a> &rsaquo; Page Not Found</p>
    <h1>Page Not Found</h1>
    <p>Sorry, we couldn't find that page. Here's how to get back on track:</p>
    <div class="hero-cta-row">
      <a class="btn btn-primary" href="tel:{NAP['phone_e164']}">{NAP['phone']}</a>
      <a class="btn btn-outline" href="/quote">Get a Free Quote</a>
      <a class="btn btn-outline" href="/">Go Home</a>
    </div>
  </div>
</section>
<section class="section section-dark hex-texture">
  <div class="container">
    <h2>Our Scaffolding Services</h2>
    <div class="services-grid">
      {"".join(_service_card(s) for s in SERVICES[:6])}
    </div>
    <p style="margin-top:2rem;"><a href="/services" class="btn btn-outline">View All Services</a></p>
  </div>
</section>
"""
    write(
        "404.html",
        """<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Page Not Found | Axis Scaffolding Essex</title>
  <meta name="description" content="Page not found on Axis Scaffolding Essex in Rayleigh. Browse scaffolding Essex services and get a free quote today.">
  <link rel="stylesheet" href="/assets/css/style.css">
</head>
<body>
  <div id="mouse-glow" aria-hidden="true"></div>
  <a href="#main-content" class="sr-only focus:not-sr-only">Skip to main content</a>
  """ + moved_site_banner() + """
  """ + nav() + """
  <main id="main-content">""" + notfound_body + """</main>
  """ + footer() + """
  """ + cookie_ui() + f"""
  {ga_config_script()}
  <script src="/assets/js/main.js" defer></script>
</body>
</html>
""",
    )


# Crawlers explicitly welcomed: classic search engines plus the AI search /
# assistant crawlers (so the business can be cited in AI answers). Training-only
# scrapers are left to the default rule.
_ALLOWED_BOTS = [
    "Googlebot", "Bingbot", "DuckDuckBot", "Applebot",
    "OAI-SearchBot", "OAI-AdsBot", "ChatGPT-User", "GPTBot",
    "ClaudeBot", "Claude-SearchBot", "Claude-User", "anthropic-ai",
    "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended",
]


def _git_lastmod(path: str) -> str:
    """Date the page's committed HTML last changed (needs full git history, which
    CI fetches). Empty string when unknown — better to omit lastmod than invent one."""
    import subprocess
    rel = "index.html" if path == "/" else path.strip("/") + "/index.html"
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", rel],
            cwd=ROOT, capture_output=True, text=True, timeout=20,
        ).stdout.strip()
    except Exception:
        return ""
    return out


def generate_llms_txt() -> None:
    svc_lines = "\n".join(
        f"- [{svc['name']}]({SITE}/services/{svc['slug']}): {svc['card_blurb']}" for svc in SERVICES
    )
    area_lines = ", ".join(
        f"[{name}]({SITE}/areas/{d['slug']})"
        for name, d in {**AREA_DATA, **EXPANSION_AREA_DATA}.items()
    )
    guide_lines = "\n".join(
        f"- [{g['title']}]({SITE}/guides/{g['slug']}): {g['summary']}" for g in GUIDES
    )
    text = f"""# Axis Scaffolding Ltd

> Founder-led, CISRS-qualified, fully insured scaffolding company based in Rayleigh, Essex, providing domestic, residential, roof, commercial and emergency scaffolding across South Essex. Free, no-obligation quotes.

## Key facts

- Business: {NAP['name']} (Companies House no. {NAP['company_no']})
- Address: {NAP['address']}
- Phone: {NAP['phone']}
- WhatsApp: {WHATSAPP_DISPLAY}
- Email: {NAP['email']}
- Reviews: {APPROVED_RATING['ratingValue']} from {APPROVED_RATING['reviewCount']} Google reviews ({GOOGLE_BUSINESS_URL})
- Response: we aim to respond to every enquiry within one working day
- Pricing guidance: {FAQS_BY_SLUG['cost'][1].split(' The final price')[0]}
- Highway licence: scaffolding on a pavement or road needs a licence under Section 169 of the Highways Act 1980; we advise on the process.

## Services

{svc_lines}

## Areas covered

{area_lines}. Full list: {SITE}/areas

## Guides

{guide_lines}

## Contact and quotes

- [Get a free quote]({SITE}/quote)
- [Contact]({SITE}/contact)
- [For builders and contractors]({SITE}/contractors)
- [Project gallery]({SITE}/gallery)
- [About]({SITE}/about)
"""
    write("llms.txt", text)


def generate_robots_sitemap() -> None:
    bots = "".join(f"User-agent: {bot}\nAllow: /\n\n" for bot in _ALLOWED_BOTS)
    robots = (
        "# Axis Scaffolding Ltd — robots.txt\n"
        "# https://www.axisscaffoldingessex.co.uk\n"
        "# AI search and assistant crawlers are welcome. See also /llms.txt\n\n"
        + bots
        + "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin/\n"
        "Disallow: /private/\n\n"
        f"Sitemap: {SITE}/sitemap.xml\n"
    )
    write("robots.txt", robots)
    generate_llms_txt()
    # Only include canonical, indexable pages in sitemap — exclude noindex pages
    pages = [
        ("/", "1.0", "weekly"),
        ("/services", "0.8", "monthly"),
        ("/services/residential-scaffolding", "0.8", "monthly"),
        ("/services/commercial-scaffolding", "0.8", "monthly"),
        ("/services/roof-scaffolding", "0.8", "monthly"),
        ("/services/temporary-roofing", "0.8", "monthly"),
        ("/services/emergency-scaffolding", "0.8", "monthly"),
        ("/services/dismantling-scaffolding", "0.7", "monthly"),
        ("/services/loading-bay-scaffolding", "0.7", "monthly"),
        ("/services/scaffold-supply-erection", "0.7", "monthly"),
        ("/services/roof-replacement-scaffolding", "0.8", "monthly"),
        ("/services/solar-panel-scaffolding", "0.8", "monthly"),
        ("/services/chimney-scaffolding", "0.8", "monthly"),
        ("/services/render-scaffolding", "0.7", "monthly"),
        ("/services/extension-loft-scaffolding", "0.7", "monthly"),
        ("/services/industrial-scaffolding", "0.8", "monthly"),
        ("/services/access-specialist-scaffolding", "0.8", "monthly"),
        ("/gallery", "0.7", "monthly"),
        ("/about", "0.7", "monthly"),
        ("/contact", "0.8", "monthly"),
        ("/quote", "0.8", "monthly"),
        ("/contractors", "0.8", "monthly"),
        ("/areas", "0.7", "monthly"),
        ("/guides", "0.7", "monthly"),
        ("/guides/scaffolding-cost-essex", "0.7", "monthly"),
        ("/guides/do-i-need-scaffolding", "0.7", "monthly"),
        ("/guides/highway-licence-scaffolding", "0.7", "monthly"),
        ("/guides/scaffold-inspection-requirements", "0.7", "monthly"),
        ("/guides/scaffolding-for-roof-and-solar-work", "0.7", "monthly"),
        ("/guides/scaffolding-hire-essex", "0.7", "monthly"),
        ("/guides/choose-a-scaffolding-company", "0.7", "monthly"),
        ("/guides/how-long-does-scaffolding-stay-up", "0.7", "monthly"),
        ("/guides/commercial-industrial-scaffolding-essex", "0.7", "monthly"),
        ("/guides/emergency-scaffolding-storm-damage", "0.7", "monthly"),
        ("/guides/safe-scaffold-homeowner-checklist", "0.7", "monthly"),
        ("/guides/types-of-scaffolding", "0.7", "monthly"),
    ] + [(f"/areas/{data['slug']}", "0.7", "monthly") for data in AREA_DATA.values()] + [
        (f"/areas/{data['slug']}", "0.6", "monthly") for data in EXPANSION_AREA_DATA.values()
    ] + [(f"/areas/{data['slug']}", "0.6", "monthly") for data in MORE_ESSEX_TOWNS.values()]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    seen: set[str] = set()
    for path, priority, changefreq in pages:
        if path in seen:
            continue
        seen.add(path)
        lastmod = _git_lastmod(path)
        lastmod_tag = f"<lastmod>{lastmod}</lastmod>" if lastmod else ""
        lines.append(
            f"  <url><loc>{SITE}{path}</loc>{lastmod_tag}<changefreq>{changefreq}</changefreq><priority>{priority}</priority></url>"
        )
    lines.append("</urlset>")
    write("sitemap.xml", "\n".join(lines))


def main() -> None:
    ensure_dirs()
    try:
        generate_media_assets()
    except Exception as exc:
        print(f"Warning: media asset generation skipped — {exc}")
    generate_css()
    generate_js()
    generate_pages()
    generate_robots_sitemap()
    print("Site regeneration completed.")


if __name__ == "__main__":
    main()

