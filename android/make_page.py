"""Turns the web page (pakka-tables.html) into the APK's offline index.html.

- wraps the page body in a full HTML document
- swaps the Google Fonts link for the fonts bundled in assets/fonts
- words the storage message for a phone instead of a browser
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
with open(src, encoding="utf-8") as f:
    lines = f.read().splitlines()

body = [ln for ln in lines if "fonts.googleapis.com" not in ln and "fonts.gstatic.com" not in ln]
page = "\n".join(body)
page = page.replace("Progress is saved in this browser.", "Progress is saved on this phone.")

head = (
    '<!doctype html>\n<html lang="en">\n<head>\n'
    '<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
    '<link rel="stylesheet" href="fonts/fonts.css">\n'
    "<style>body{-webkit-user-select:none;user-select:none}</style>\n"
    "</head>\n<body>\n"
)
with open(dst, "w", encoding="utf-8", newline="\n") as f:
    f.write(head + page + "\n</body>\n</html>\n")
print("wrote", dst)
