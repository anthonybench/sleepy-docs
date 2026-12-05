# Web app

`sleepydocs/static/` holds the whole front end: `index.html`, `app.css`,
`app.js`. No framework, no build, no external requests.

## Screen

- **Sidebar:** file tree (folders collapse; open state is kept in
  `localStorage`) and a search box.
- **Header:** folder breadcrumb, then the file name with its extension
  (extension coloured by kind), kind, size, age, and buttons for the original
  file and the EPUB.
- **Viewer:** the rendered document (see [web-rendering.md](web-rendering.md)).

## Routing

The URL hash is the route: `#/` is the welcome screen, `#/doc/<path>` a
document (path segments URL-encoded). Links between Markdown documents use the
same form, so the back button works.

## Live updates

Every 4 s (only while the tab is visible) the app fetches `/api/version`. When
it changes it reloads `/api/library`, rebuilds the tree, and re-renders the open
document if its size or mtime changed (keeping the scroll position).

## Keyboard

| Key       | Action                          |
| --------- | ------------------------------- |
| `/`       | Focus search                    |
| `↑` / `↓` | Move through search results     |
| `Enter`   | Open the selected result        |
| `Esc`     | Clear search                    |

## Theme

Catppuccin Mocha. The palette is declared once as CSS variables at the top of
`app.css`; each kind has a colour (`--kind-md`, `--kind-pdf`, …) used for tree
dots, the extension in the header and the kind pill.

## Mobile

Below 860 px the sidebar becomes a drawer opened with the ☰ button.
