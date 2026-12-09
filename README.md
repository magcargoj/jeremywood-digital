# jeremywood.digital

Personal site for Jeremy Wood. A static HTML site served by GitHub Pages (`main` branch, root) at https://jeremywood.digital. There is no build step.

## Purpose
This is a personal learning project. It also acts as a small real-data testbed (GA4, Search Console, PostHog) for practicing marketing data workflows. It is not monetized and carries no client or employer data. Views are my own.

## Layout
- `index.html`: home card
- `notes/`: short posts (`notes/<slug>/index.html`), index page and `feed.xml`
- `assets/site.css`: shared styles
- `assets/track.js`: GA4 (consent mode v2), PostHog, first-touch UTMs, custom events (`generate_lead`, `click` for outbound links, `sign_up`), consent banner
- `sitemap.xml`, `robots.txt`, `404.html`
- `img/`: avatar, favicon, Open Graph image
- `CNAME`: custom domain for GitHub Pages

## Tracking conventions
- Events: `generate_lead` (mailto click), `click` (outbound link, PostHog only; GA4 Enhanced measurement records it there), `sign_up` (newsletter form submit).
- GA4 and PostHog stay off until the visitor accepts the consent banner.
- UTM values are lowercased and the first-touch set is saved as `first_utm_*` PostHog properties.
- Convention for tagged links: lowercase, hyphens; `utm_source` = platform, `utm_medium` = `social` / `email`, `utm_campaign` = name plus month.

## Newsletter
The subscribe forms post to Buttondown. Account: https://buttondown.com/jeremywood. The API key is never stored in this repo.

## Deploying
Push to `main`. GitHub Pages publishes the root automatically. Do not add secrets or customer data to this repo, because it is public.
