"""Publish a static production site and retain existing preview bookmarks."""
from pathlib import Path
import re
from shutil import copyfile
from subprocess import check_output

out = Path("_site")
preview = out / "final-preview"
preview.mkdir(parents=True, exist_ok=True)
copyfile(".nojekyll", out / ".nojekyll")
src = Path("final-preview")
for name in ("styles.css", "favicon.png", "favicon.ico", "share.jpg"):
    for folder in (out, preview):
        copyfile(src / name, folder / name)

urls = []
for page in sorted(src.glob("*.html")):
    html = check_output(["node", "tools/render.cjs", page], text=True)
    for path in set(re.findall(r'"\.\./(assets/[^"]+)"', html)):
        if ".." in Path(path).parts:
            raise ValueError(path)
        (out / path).parent.mkdir(parents=True, exist_ok=True)
        copyfile(path, out / path)
    (out / page.name).write_text(html.replace('"../assets/', '"./assets/'))
    (preview / page.name).write_text(html)
    urls.append(re.search(r'rel="canonical" href="([^"]+)"', html)[1])

(out / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://carrtoons.org/sitemap.xml\n")
(out / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{url}</loc></url>\n" for url in urls)
    + "</urlset>\n"
)
