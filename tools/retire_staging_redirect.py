#!/usr/bin/env python3
"""Turn Halley's old staging site into forwarding pages (Halley's go, 5 Dec 2026, 1:38 pm).

Her family's links point at halleyarchives.github.io/familyimages/. Every page there
becomes a small page that opens the same page on fourfrogs.family/georgeson-hiam/,
keeping the rest of the address (?person=, #stop) so a saved Wheel card or Calendar
date still lands in the same place. 404.html forwards any other old address the same way.

Pictures, data files, web/ and tools/ are left exactly as they are, so the Master Sheet's
"Public image URL" formula and the ArcGIS pop-ups keep working.

Run from the root of a checkout of halleyarchives/familyimages:
    python3 tools/retire_staging_redirect.py          # writes the stubs
    python3 tools/retire_staging_redirect.py --check  # lists what it would change
"""
import html, pathlib, sys

LIVE = 'https://fourfrogs.family/georgeson-hiam/'
# Root pages only. tools/*.html are internal helpers, not family pages: left alone.
SKIP = {'404.html'}

STYLE = ("body{margin:0;background:#f1e7cf;color:#2a1a2c;font:20px/1.55 Georgia,'Times New Roman',serif}"
         "main{max-width:36rem;margin:4rem auto;padding:0 1.25rem}"
         "h1{font-size:1.6rem;line-height:1.25;margin:0 0 1rem}"
         "a.go{display:inline-block;margin-top:1rem;padding:.8rem 1.4rem;border-radius:.6rem;"
         "background:#5b2a6e;color:#fff;text-decoration:none;font-weight:bold}"
         "a.go:focus-visible{outline:3px solid #2a1a2c;outline-offset:3px}")

def page(target_js, target_href):
    t = html.escape(target_href, quote=True)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>This family archive has moved</title>
<link rel="canonical" href="{t}">
<script>
// Forwarding page (5 Dec 2026). The archive now lives at fourfrogs.family/georgeson-hiam/.
// Keeps ?query and #hash so a saved link opens the same person, date or stop.
(function(){{var u={target_js};try{{location.replace(u+location.search+location.hash);}}catch(e){{location.href=u;}}}})();
</script>
<meta http-equiv="refresh" content="2; url={t}">
<style>{STYLE}</style>
</head>
<body>
<main>
  <h1>This family archive has moved</h1>
  <p>It now lives at fourfrogs.family. It should open on its own in a moment.</p>
  <a class="go" id="go" href="{t}">Open the family archive</a>
</main>
<script>try{{document.getElementById('go').href={target_js}+location.search+location.hash;}}catch(e){{}}</script>
</body>
</html>
"""

def stub_for(name):
    target = LIVE if name == 'index.html' else LIVE + name
    return page(repr(target).replace("'", '"'), target)

def stub_404():
    # Any old address under /familyimages/ goes to the same place under /georgeson-hiam/.
    js = ('(function(){var p=location.pathname,i=p.indexOf("/familyimages/");'
          f'return "{LIVE}"+(i<0?"":p.slice(i+14));}})()')
    return page(js, LIVE)

def main():
    root = pathlib.Path('.')
    assert (root / 'wheel.html').exists() and (root / 'site.json').exists(), 'run from the staging repo root'
    pages = sorted(p.name for p in root.glob('*.html') if p.name not in SKIP)
    changes = {name: stub_for(name) for name in pages}
    changes['404.html'] = stub_404()
    if '--check' in sys.argv:
        for n in sorted(changes):
            print('would replace', n)
        return
    for n, body in changes.items():
        (root / n).write_text(body, encoding='utf-8')
        print('replaced', n)

if __name__ == '__main__':
    main()
