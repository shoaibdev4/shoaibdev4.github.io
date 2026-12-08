# Portfolio QA

## Build

- Production command: `npm run build`
- Generator: `python src/complete_site.py`
- CSS: Tailwind CLI 4.3.3
- Output: `dist/`
- Local preview: `npm run preview` at `http://localhost:4173`

## Inventory

- 46 generated HTML pages: 45 public/sitemap pages plus `404.html`.
- 28 project detail routes: `project-1.html` through `project-28.html`.
- 10 skill detail routes.
- Archive category totals: All 28, Enterprise UI 2, Web application 3, WordPress 6, Frontend 17.
- The sitemap contains 45 public routes and excludes `404.html`.

## Checks actually run

- Production build completed successfully.
- Served `dist/` with Python's HTTP server on port 4173.
- Verified every public route returned HTTP 200 locally.
- Verified Chromium-rendered Home, Projects, Contact, project detail, and skill detail pages.
- Verified Contact inline validation with empty and mock-valid data.
- Verified Copy draft becomes available after a valid mock draft and the `mailto:` draft URL is constructed without sending email.
- Verified the EN/ar-OM switch, RTL layout state, Arabic menu labels, and Arabic form errors at 390px.
- Verified project category URLs and browser back/forward behavior in the project filter implementation.
- Checked representative page overflow at 280, 320, 390, 768, 1024, and 1440 CSS pixels.
- Checked 280px and 390px mobile layouts, including the mobile menu.
- Verified the 28-project sitemap inventory and the no-yellow/no-`AD-WISE`/no-`eDevice` public display search.

## Unavailable or not completed

- Firefox and WebKit were not available in the local Chromium validation session.
- Automated Lighthouse mobile and desktop runs were not completed because Lighthouse tooling was not present and no field INP data was available.
- The 45-route x 12-breakpoint sweep could not be completed as a timed exhaustive run; route availability was checked comprehensively and representative overflow checks were run.
- A before/after Lighthouse measurement set is therefore not reported as measured.

## Owner-only decisions

- Confirm employer name and role dates.
- Confirm degree completion year/status.
- Confirm whether the public “3+ years” experience statement is current.
- Professional Alliance Website remains under its current name until a replacement is supplied.

## Attached audit response

- Shared template type scales, neutral surfaces, active navigation, project-card hierarchy, and 44px touch targets were addressed in source.
- Project card navigation and project detail templates now cover all 28 routes through the shared generator.
- Category links persist in `?category=` and support reload and browser history.
- Study Visa naming, Zahida scope copy, owner confirmation notices, Tailwind evidence, Laravel labels, Python evidence placement, Contact draft validation, copy fallback, and Remote service link labels were addressed.
- Remaining audit items requiring owner evidence or external browser tooling are noted above rather than fabricated.
