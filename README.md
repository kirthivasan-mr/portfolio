# Kirthivasan M R · Engineering portfolio

Open `index.html` in a browser, or run `python -B serve.py` and visit `http://127.0.0.1:8000/`. The prebuilt pages work on a static host. The local server also supports the contact form.

## Editing the portfolio

- `project-data.js` contains the original project names, descriptions, links and media paths. `portfolio/content.py` adds the case studies, skill guides, certificates and profile information.
- `portfolio/templates/` contains the page templates. `tokens.css` and `style.css` define the typography, paper surfaces, layouts and responsive behavior.
- `assets/sumi/` contains the layered paintings and reveal masks. `motion.js` in that folder handles parallax, pendulums, birds, petals, project reveals and lake reflections.
- After editing templates or content, run `python -B portfolio/build.py` with Jinja2 and Pillow installed. It rebuilds the pages under `en/`, the root homepage, the 404 page, sitemap, embedded masks and sharing previews. Existing `project.html?id=…` links resolve to the corresponding story or archive entry.

## Contact

The form posts to `/api/contact` on the Python server. Email delivery uses `PORTFOLIO_SMTP_HOST` and `PORTFOLIO_MAIL_FROM`, plus `PORTFOLIO_SMTP_USER` and `PORTFOLIO_SMTP_PASSWORD` if the mail service requires authentication. The contact page includes a direct email link for static hosting or unconfigured delivery.
