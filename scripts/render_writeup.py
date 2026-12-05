"""Export the Markdown writeup as a Times New Roman HTML reading copy.

Run from the project root. The competition Markdown stays portable; this local
copy controls body, caption and table typography without adding markup to it.
"""
from pathlib import Path
import html
import mistune
import re

root = Path(__file__).resolve().parents[1]
source = root / "writeup" / "writeup.md"
markdown = mistune.create_markdown(plugins=["table"])
body = markdown(source.read_text(encoding="utf-8"))
# Local reading copies reload changed images rather than retaining stale renders.
def image_version(match):
    relative = match.group(1)
    image = source.parent / relative
    return 'src="' + relative + '?v=' + str(image.stat().st_mtime_ns) + '"'
body = re.sub(r'src="([^"?]+)"', image_version, body)
title = source.read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")
page = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>""" + html.escape(title) + """</title>
<style>
:root { color-scheme: light; }
html, body, h1, h2, h3, p, a, li, table, th, td, strong, em, code {
  font-family: "Times New Roman", Times, serif;
}
body { max-width: 1080px; margin: 48px auto; padding: 0 28px;
  color: #202020; background: white; font-size: 19px; line-height: 1.5; }
h1 { font-size: 36px; line-height: 1.12; margin: 0 0 32px; }
h2 { font-size: 27px; line-height: 1.2; margin-top: 38px; }
h3 { font-size: 23px; line-height: 1.25; margin-top: 32px; }
p { margin: 14px 0; } a { color: #214976; }
img { width: 100%; height: auto; display: block; margin: 24px 0 8px; }
p:has(> em:only-child) { font-size: 17px; line-height: 1.35; margin-bottom: 28px; }
table { width: 100%; border-collapse: collapse; font-size: 17px; margin: 24px 0; }
th, td { text-align: left; padding: 10px 12px; border-bottom: 1px solid #d8d8d8; }
th { border-top: 1px solid #333; border-bottom: 1px solid #333; }
li { margin: 10px 0; }
@media print { body { margin: 0; max-width: none; font-size: 12pt; padding: 0; }
  h1 { font-size: 24pt; } h2 { font-size: 18pt; } h3 { font-size: 15pt; }
  table, p:has(> em:only-child) { font-size: 10pt; }
  img, table { break-inside: avoid; } h2, h3 { break-after: avoid; }
}
</style></head><body>
""" + body + "\n</body></html>\n"
output = source.with_suffix(".html")
output.write_text(page, encoding="utf-8")
print(f"Saved {output}")
