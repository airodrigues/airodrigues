"""Render the public contribution calendar without profile contact details."""
from datetime import date
from pathlib import Path
import re
from urllib.request import Request, urlopen

url = "https://github.com/users/airodrigues/contributions"
with urlopen(Request(url, headers={"Accept-Language": "en-US"}), timeout=20) as response:
    html = response.read().decode()
days = re.findall(r'data-date="([0-9-]+)"[^>]* id="(contribution-day-component-[0-9-]+)"', html)
counts = dict(re.findall(r'for="(contribution-day-component-[0-9-]+)"[^>]*>(No|[0-9,]+) contributions? on', html))
if len(days) < 365 or len(counts) != len(days):
    raise ValueError("Calendário incompleto")
series = [(date.fromisoformat(d), int(counts[k].replace(",", "").replace("No", "0"))) for d,k in sorted(days)[-365:]]
weeks = [series[:1]] + [series[i:i+7] for i in range(1,365,7)]
totals = [sum(v for d,v in w) for w in weeks]
peak = max(max(totals), 1)
months = "jan fev mar abr mai jun jul ago set out nov dez".split()
total = f"{sum(totals):,}".replace(",", ".")
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 190" width="700" height="190" font-family="Segoe UI,Arial,sans-serif">
<title>{total} contribuições nos últimos 365 dias</title>
<rect width="700" height="190" rx="6" fill="#1a1b27"/>
<text x="24" y="35" font-size="21" fill="#70a5fd">Contribuições por semana</text>
<text x="676" y="34" text-anchor="end" font-size="15" fill="#38bdae">{total} nos últimos 365 dias</text>"""]
for y in (62,106,150):
    svg.append(f'<path d="M24 {y}H676" stroke="#32374e"/>')
for i,value in enumerate(totals):
    x = 24+i*12.35
    h = max(2, round(88*value/peak))
    color = "#bf91f3" if value else "#414966"
    svg.append(f'<rect x="{x:.1f}" y="{150-h}" width="9" height="{h}" rx="2" fill="{color}"/>')
    if i % 5 == 1:
        d = weeks[i][-1][0]
        svg.append(f'<text x="{x:.1f}" y="173" text-anchor="middle" font-size="12" fill="#a9b1d6">{d.day:02} {months[d.month-1]}</text>')
svg.append("</svg>")
Path("contribuicoes.svg").write_bytes(("\n".join(svg)+"\n").encode())
