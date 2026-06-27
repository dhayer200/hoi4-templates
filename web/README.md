# HOI4 Meta Atlas — web

Static browser for `data/derived/land_matrix.json`. Built with Vite + React.

## Commands

From repo root:

```bash
make web-dev      # http://localhost:5173
make web-build    # output → web/dist/
```

Or from this directory:

```bash
npm install
npm run dev
npm run build
```

The dev server reads the matrix JSON from `../data/derived/land_matrix.json` via a Vite alias — re-run `make data` after optimizer changes, then refresh.

## Deploy

`web/dist/` is a static export suitable for GitHub Pages, Netlify, or Vercel (static).
