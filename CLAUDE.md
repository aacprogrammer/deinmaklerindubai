# deinmaklerindubai (brand: Ihr Makler in Dubai)

German-language site about Dubai property for buyers from Germany, Austria and Switzerland. Same concept and build approach as The Dubai Agent (thedubaiagent): one licensed agent in the agent box, articles in "Sie" form, a journey page at /reise/.

- Content source: Google Drive, My Drive / Clients / deinmaklerindubai (02-content/articles, index). Concept: 01-concept/CONCEPT.md.
- Output folder: `site/` (Cloudflare Pages project `deinmaklerindubai-git`). Until the domain is live, every page is `noindex`.
- Language: German (de), with `hreflang` set to de-DE, de-AT and de-CH on the same URL (one site for all three).
- Article URLs: /ratgeber/NNN-slug/; journey: /reise/; agent box placeholder {{AGENT_BOX}}.
- Rules: no names of brokers, developers, banks, law firms or notaries; no yields or predictions; never block AI crawlers.
- Before every push or merge: show Daniel a one-line summary and wait for his OK.
- Log every change in docs/log.md.

- Generator: `CONTACT_EMAIL=... python3 build.py` → site/. Same style family as The Dubai Agent, logo C2 Skyline-M (src/logo-mark.svg), shelf icons in icons.json. Newsletter: shared Brevo form, Deutsch pre-selected; Turnstile only once turnstile_sitekey.txt exists and the Pages project has TURNSTILE_SECRET + BREVO_FORM_URL.

- Brand (Daniel, 18 Dec 2026): "Ihr Makler in Dubai", main domain ihrmaklerindubai.com, maklerindubai.com redirects to it. Text always in "Sie" (direct, no flattery). Repo and Pages project keep the old name deinmaklerindubai(-git).
