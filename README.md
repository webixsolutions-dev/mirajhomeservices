# Miraj Home Services

A static website for home visits across Lahore. The booking popup collects the service, preferred date and Pakistan time, and visit details. Right now / ASAP takes emergency customers directly to their visit details. The popup prepares a WhatsApp message for the customer to send. The team confirms each appointment on WhatsApp.

## Redesign milestones

| Milestone | Pages |
| --- | --- |
| 1. Homepage | PDF design, shared blue and yellow branding, WhatsApp request, service cards, Shakeel Sukhera, coverage and FAQs. |
| 2. Core electrical | Emergency Electrician, Complete House Wiring, DB Board Repair, UPS & Inverter. |
| 3. Coverage and bookings | Areas, Pricing & Warranty, About, Book a Visit, contact inquiry. |
| 4. Additional services and footer | Lighting, Fans, AC, Geyser, Heater, Solar, Services directory, FAQ, Privacy and Terms. |
| 5. Local pages | Eight draft area pages for review. The production build includes approved pages with at least two distinct real job photos. |

## Build and review

- `python3 build.py` writes the ChatGPT review build to `dist/`. All review pages are marked `noindex, nofollow` and its robots.txt disallows crawling.
- `python3 build.py --production` writes the launch build to `dist-production/` for `mirajhomeservices.com`. The Vercel configuration builds the static site into `dist/` and uses `VERCEL_ENV` to choose between production and review output. Keep Vercel system environment variables enabled so production selects the public build.
- The footer links to the visitor sitemap at `/sitemap/`. Production `/robots.txt` points to `/sitemap_index.xml`, which lists the page, service and area sitemaps. `/sitemap.xml` is the flat version of the same canonical URLs. The production build publishes `/llms.txt` with service and contact links.
- Edit approved search titles, descriptions, and quick answers in `src/seo-content.json`. Service scope is in `src/service-details.json`. Canonical routes, area records and redirects are in `src/pages.json`.
- For an area job, add a real photo to `src/media/` and add it to the area's `jobs` array with `photo`, `alt`, and `caption` fields. Use the filename for `photo` and include the actual area and work done in the caption. Once the area-specific content is ready for launch, set `approved_for_launch` on the area to `true`. Drafts stay outside both sitemaps.
- Update Shakeel Sukhera's About portrait at `src/media/shakeel-sukhera.webp`. The homepage entrance image uses the `editorial-home` sizes. To replace service photography, update the 540px and 900px files named for the service keys in `src/media/`.
- The canonical site address is `https://mirajhomeservices.com`. Public profile setup, Search Console and analytics are launch tasks.

The visit fee is Rs 500. Work carries a 15-day warranty. Emergency help is available 24/7 across Lahore. Visits are confirmed by the team.
