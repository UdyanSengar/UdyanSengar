"""Draw the last 30 days of public GitHub contributions as a small bar chart."""
import re
import sys
import urllib.request
from datetime import date

USER = "UdyanSengar"
DAYS = 30
THEMES = {
    "light": {"ink": "#14181f", "sub": "#57606a", "bar": "#1a8f3c", "base": "#c3cad3"},
    "dark": {"ink": "#f2f5f9", "sub": "#9aa5b1", "bar": "#33cc5c", "base": "#414b57"},
}
FONT = "font-family=\"'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif\""


def fetch():
    url = f"https://github.com/users/{USER}/contributions"
    with urllib.request.urlopen(url, timeout=30) as reply:
        page = reply.read().decode()
    ids = {}
    for cell in re.findall(r"<td[^>]*data-date[^>]*>", page):
        day = re.search(r'data-date="([\d-]+)"', cell).group(1)
        ids[re.search(r'\bid="([^"]+)"', cell).group(1)] = day
    counts = {}
    for target, text in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]+)<', page):
        number = re.match(r"\s*([\d,]+) contribution", text)
        if target in ids:
            counts[ids[target]] = int(number.group(1).replace(",", "")) if number else 0
    if len(counts) < DAYS:
        sys.exit("Could not read the contribution calendar; keeping the old picture.")
    return sorted(counts.items())[-DAYS:]


def label(day):
    d = date.fromisoformat(day)
    return f"{d.day} {d:%b}"


def draw(days, c):
    top, base, step = 60, 220, 1000 / DAYS
    peak = max(n for _, n in days)
    out = [f'<text x="0" y="26" font-size="25" font-weight="600" fill="{c["ink"]}">GitHub contributions per day, last {DAYS} days</text>']
    marked = False
    for i, (day, n) in enumerate(days):
        x, h = i * step + 3, (base - top - 14) * n / peak if n else 0
        out.append(f'<rect x="{x:.1f}" y="{base}" width="{step - 6:.1f}" height="4" fill="{c["base"]}"/>')
        if n:
            out.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{step - 6:.1f}" height="{h:.1f}" fill="{c["bar"]}"/>')
        if n and n == peak and not marked:
            out.append(f'<text x="{x + step / 2 - 3:.1f}" y="{base - h - 9:.1f}" font-size="21" text-anchor="middle" fill="{c["ink"]}">{n}</text>')
            marked = True
    for i, anchor, x in ((0, "start", 3), (DAYS // 2, "middle", 500 + step / 2), (DAYS - 1, "end", 997)):
        out.append(f'<text x="{x:.1f}" y="254" font-size="21" text-anchor="{anchor}" fill="{c["sub"]}">{label(days[i][0])}</text>')
    alt = f"GitHub contributions per day from {label(days[0][0])} to {label(days[-1][0])}"
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 264" role="img" aria-label="{alt}" {FONT}>{"".join(out)}</svg>\n'


days = fetch()
for name, colours in THEMES.items():
    with open(f"assets/activity-{name}.svg", "w", encoding="utf-8", newline="\n") as f:
        f.write(draw(days, colours))
