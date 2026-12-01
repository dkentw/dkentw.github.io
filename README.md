# Kent Stack — AI Engineering Blog

Astro-based technical blog for GitHub Pages. The previous resume website is preserved at branch `backup/pre-astro-2026-12-01`.

## Local development

```sh
npm ci
npm run dev
npm run build
```

## Editorial workflow

1. Add an article to `src/content/blog/` as Markdown, including `title`, `description`, `pubDate`, and optionally `tags` and `cover`.
2. Use `draft: true` to keep it out of the built site and RSS.
3. Open a PR for Kent to review. Only merge approved articles into `master`.
4. GitHub Actions builds and deploys the website after merging.

Configure **Settings → Pages → Build and deployment → GitHub Actions** when the new site is ready to go live.

## Features

- Responsive design and fast light/dark toggle stored in `localStorage`.
- Markdown with Shiki syntax highlighting, and Mermaid in HTML `.mermaid` blocks.
- RSS feed, sitemap, canonical URLs, metadata, and Open Graph tags.

## Mermaid diagrams

Add an HTML block to Markdown. The Mermaid client bundle only loads on pages containing a diagram.

```html
<div class="mermaid">
flowchart TD
  A[Draft] --> B[Review]
  B --> C[Publish]
</div>
```

## Rollback

Original source is retained in `backup/pre-astro-2026-12-01`. Restore by reverting the Astro merge and, if needed, switching GitHub Pages back to the original branch publishing source.
