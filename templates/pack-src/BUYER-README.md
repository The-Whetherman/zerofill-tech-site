# One-Page Business Site Template

A fast, mobile-ready one-page website for small businesses — built from a
single JSON file. No page-builder bloat, no monthly platform fee, no JavaScript
framework. Just clean HTML + CSS you own.

## What's in here

| File | What it is |
|------|------------|
| `newsite.py` | The generator. Reads a client JSON + `base.html`, writes a finished page. |
| `base.html` | The template (layout + styles). Both a light and a dark theme live here. |
| `sample-client.json` | A complete example client (Brightpoint Dental). Copy + edit this. |
| `demo-hair-of-the-dog.json` | A second filled example (pet grooming, light theme). |
| `demo-the-spa.json` | A third filled example (massage spa, dark theme). |
| `example-output.html` | What `sample-client.json` renders to — open it in a browser to see the result. |

## How to use it

1. **Copy `sample-client.json`** and rename it to your client, e.g. `my-client.json`.
2. **Edit the JSON** — business name, tagline, phone, email, address, services,
   hours, theme (`"light"` or `"dark"`) and an accent colour (any hex, e.g. `#e8833a`).
3. **Run the generator:**
   ```
   python newsite.py my-client.json
   ```
4. **Open the result:** `out/my-client/index.html`. That's the finished page.

That's it. One command, one folder, one page.

## The JSON fields

```json
{
  "business_name": "Brightpoint Dental",     // required
  "tagline": "…",                            // required — the hero headline
  "phone": "+1 702-555-0134",                // required — becomes a tap-to-call button
  "email": "hello@example.com",              // required
  "address": "3400 W Warm Springs Rd, …",    // required — shown on the map block
  "hours": "Mon–Fri 9–5",                    // required
  "theme": "light",                          // "light" or "dark"
  "accent": "#e8833a",                       // hex accent colour
  "services": [ { "name": "…", "desc": "…", "icon": "🦷" }, … ],
  "about": "…"                               // optional — the "about" paragraph
}
```

`business_name`, `tagline`, `phone`, `email`, `address`, `services` and `hours`
are required — the generator stops with a clear error if one is missing.

## Notes

- **You own everything.** The output is plain HTML/CSS — host it anywhere
  (GitHub Pages, Netlify, your own domain) or hand it to the client as-is.
- **No build step, no dependencies.** `newsite.py` is Python 3, standard library
  only. Run it anywhere Python runs.
- **Two themes** ship in `base.html`. Pick one per client via the `theme` field.
- **Icons** are emoji in the JSON (`"icon": "🦷"`). Swap for any emoji, or set
  `"icon": ""` to hide the icon block.

## Questions?

Built by ZeroFill Tech (Las Vegas). `hello@zerofill.tech` · (702) 760-5037