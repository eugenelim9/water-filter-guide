# Plain Water Guide: research-based water-filter buyer guide (static site)

10 pages of plain HTML/CSS, no JS, no frameworks. Built by `build.py`, checked by `verify.py`.
NOT pushed or published. Nothing here has spent money.

## Files
- `build.py`: all content, sources (URL + retrieval date), cost model. Edit here, then rebuild.
- `verify.py`: checks banner, FTC disclosure, canonical, schema types (Article/FAQPage/BreadcrumbList only), no "we tested" wording, cites resolve, `$` only with "as of", sitemap/robots. Exit 1 on failure.
- `AFFILIATE-LINKS.json`: TODO map. Set `affiliate_url` per product after approval, rebuild; links then render with `rel="sponsored nofollow"` and "(affiliate link)". Until then plain manufacturer links.
- `sitemap.xml`, `robots.txt`, `.nojekyll`, `style.css`, and the 10 `*.html` pages.

## Before publishing (Eugene)
1. Pick the final URL. Canonical/sitemap currently use a placeholder `https://YOUR-GITHUB-USER.github.io/water-filter-guide`.
2. Rebuild with it: `python build.py --base https://<user>.github.io/<repo>` then `python verify.py` (must print 0 failures).
3. The About page says a human figure-check is *pending*. After you or the interrogator card verify figures against the cited sources, edit that sentence in `build.py` (per LEGAL-TOS.md wording) and rebuild.
4. Re-check prices and listings (retrieval date 2026-12-08); prices are ranges "as of" that date. Update `RET` in `build.py` if you refresh.

## Publish on GitHub Pages (exact steps; run when approved)
The site folder is the repo root. `gh` is not installed on this PC, so use git + the web UI.
```
cd C:/Users/eugli/OneDrive/Desktop/Coding/ventures/affiliate/site
git init -b main
git add .
git commit -m "Initial site"
```
1. On github.com: New repository, name `water-filter-guide` (or your repo name), Public, no README/license.
2. `git remote add origin https://github.com/<user>/<repo>.git`
3. `git push -u origin main`
4. Repo Settings, Pages, Source: "Deploy from a branch", Branch `main`, folder `/ (root)`, Save.
5. Wait ~1 minute; site is at `https://<user>.github.io/<repo>/`.
6. Optional: submit `https://<user>.github.io/<repo>/sitemap.xml` in Google Search Console.
(Classic `gh-pages` branch alternative: `git branch gh-pages && git push origin gh-pages`, then set Pages source to `gh-pages`.)

## Known limits
- Several figures come from third-party aggregators (labeled in Sources); manufacturer or listing pages are preferred where reachable. Verify before launch.
- P473 status is described inconsistently across sources; the site says so and tells readers to check the live listing.
- Aquasana EQ-600 may be discontinued per a third-party note; consider swapping it for a current Aquasana model.
- No Amazon links, so no Amazon Associates statement is included. Add it if Amazon links are ever used (see ../LEGAL-TOS.md).

## License
Text: CC BY 4.0. Code: MIT. See LICENSE.
