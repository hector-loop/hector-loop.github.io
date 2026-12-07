# Hector’s Loop

A personal portfolio, in English and Traditional Chinese (繁體中文).

The site is plain static files in `dist/`, with no build step.

## Preview locally

```sh
python3 -m http.server 8000 -d dist
```

Then open http://localhost:8000.

## Edit content

- English chapters: `dist/chapters-en.js`
- Chinese chapters and interface text: `dist/zh-Hant.js`
- English interface text: `dist/content.js`
- Styles: `dist/styles.css`

## Publish

Pushing to `main` deploys `dist/` to GitHub Pages through `.github/workflows/pages.yml`.
In the repository's Settings → Pages, set Source to "GitHub Actions" once.
