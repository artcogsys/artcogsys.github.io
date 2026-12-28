# Website of the Artificial Cognitive Systems lab

Plain HTML, no framework and nothing to install. Open `index.html` in a browser to see the site.

| File | What |
|---|---|
| `index.html` | The homepage: text, styles and simulations |
| `publications.html` | The publications page. Generated, so don't edit it |
| `publications.py` | Builds the publications page from [OpenAlex](https://openalex.org) |
| `publications-overrides.json` | Corrections to the publication list |
| `publications.json` | The cleaned publication list. Generated |
| `marcel.jpg` | Portrait in the contact section |
| `icon.svg`, `preview.png` | Browser tab icon, and the image shown when someone shares a link to the site |

## Change text

Edit `index.html`. The publications page takes its styles, menu and footer from there, so afterwards run:

```sh
python3 publications.py --offline
```

## Refresh the publications

```sh
python3 publications.py
```

Then skim the newest entries: OpenAlex sometimes mixes up authors with similar names. Corrections go in
`publications-overrides.json`, as DOIs starting with `https://doi.org/`:

- `hide`: papers that should not be listed
- `add`: papers that OpenAlex has, but does not link to the author

## Software

The homepage links to the authors' own repositories. The forks in this organisation are a safety net; update them with
`gh repo sync artcogsys/<name>`, and don't change anything in them.

## Old site

The previous Next.js site is kept under the tag `archive/nextjs-site`.
