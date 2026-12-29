"""Stage the public site in a fresh directory, retaining legacy preview links."""
from pathlib import Path
import re
from shutil import copyfile
from urllib.parse import unquote

out = Path("_site")
preview = out / "final-preview"
preview.mkdir(parents=True)
copyfile(".nojekyll", out / ".nojekyll")
for source in Path("final-preview").iterdir():
    if source.suffix not in {".html", ".js", ".css"}:
        continue
    text = source.read_text()
    for url in re.findall(r'\.\./([^"\s]+\.(?:png|pdf|webp|jpg|svg))', text):
        asset = Path(unquote(url))
        if asset.is_absolute() or ".." in asset.parts:
            raise ValueError(url)
        (out / asset).parent.mkdir(parents=True, exist_ok=True)
        copyfile(asset, out / asset)
    (out / source.name).write_text(text.replace('"../', '"./'))
    (preview / source.name).write_text(text)
