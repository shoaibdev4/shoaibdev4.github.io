# Shoaib Ahmad — portfolio

Personal portfolio of Shoaib Ahmad, a frontend, WordPress, and Oracle APEX developer in Lahore, Pakistan.

- Website: https://shoaibdev4.github.io/
- Source: https://github.com/shoaibdev4/shoaibdev4.github.io

## Build and preview

```sh
npm ci
npm run build      # python3 src/complete_site.py, then the Tailwind CLI compiles src/input.css
npm run preview    # serves dist/ at http://localhost:4173
```

On Windows, if `python3` opens the Microsoft Store, run `python src/complete_site.py` followed by
`npx tailwindcss -i ./src/input.css -o ./dist/assets/styles.css --minify`.

## Where things live

| Path | What it is |
| --- | --- |
| `src/content.py` | All page content: profile, 28 projects, 10 skill pages, process, experience. Edit text here. |
| `src/complete_site.py` | Page templates and the build. Deletes and regenerates `dist/` on every run. |
| `src/input.css` | The design system: tokens (colour, type, spacing), components, and responsive rules. |
| `src/static/` | Logo, favicon, icon sprite, `site.js`, and optimized images. Copied to `dist/assets/`. |
| `dist/` | Generated output. Do not edit by hand; changes are overwritten by the next build. |

The build is deterministic: running it twice produces identical files. Bump `V` in `src/complete_site.py`
to cache-bust CSS, JS, icons, and favicon after changing them.

GitHub Actions (`.github/workflows/publish.yml`) runs the build on every push to `main` and deploys `dist/`
to GitHub Pages.

## Pages

Home, About, Skills, Experience, Projects, Contact, Remote services, 28 project pages (`project-1.html` … `project-28.html`),
10 skill pages (`skill-*.html`), and a 404 page.

## Content rules

- Claims come from the CV, public GitHub repositories, and the live client websites.
- Skill pages separate **demonstrated work** from **capabilities offered**. Power BI and Laravel are marked
  "Listed on CV" because no public project shows them yet.
- Employer names and dates are not in the source CV, so they are not shown.
- Screenshots of Zahida Medical Complex, AD-WISE, and the hall booking site were captured from the live
  websites on 5 December 2026 and are captioned as such. The Oracle APEX screenshots come from the
  project's GitHub repository. Projects without public screenshots use small CSS illustrations labelled
  "Illustration · not a screenshot".
- The Oracle APEX department/employee example uses Oracle's classic EMP/DEPT demo data and is labelled as
  illustrative.

## Contact form

The contact form opens the visitor's email app with a pre-filled draft. Nothing is sent from the site, and no
form data is added to the page address. Without JavaScript the form is hidden and a direct email link is shown.

## Credits

Interface icons are original line icons; the GitHub and LinkedIn outlines are adapted from Feather Icons (MIT).
