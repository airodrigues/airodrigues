"""Share of bytes reported by GitHub Linguist across public, non-fork repositories."""
import json
import subprocess
from collections import Counter
from html import escape
from pathlib import Path

query = """
query($endCursor:String) {
  user(login:"airodrigues") {
    repositories(first:50, after:$endCursor, ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false) {
      pageInfo { hasNextPage endCursor }
      nodes { languages(first:100) { totalSize edges { size node { name } } } }
    }
  }
}
"""
pages = json.loads(subprocess.check_output([
    "gh", "api", "graphql", "--paginate", "--slurp", "-f", "query=" + query
]))
sizes = Counter()
total = 0
for page in pages:
    for repo in page["data"]["user"]["repositories"]["nodes"]:
        langs = repo["languages"]
        total += langs["totalSize"]
        for edge in langs["edges"]:
            sizes[edge["node"]["name"]] += edge["size"]
if not total or not sizes:
    raise ValueError("Sem dados de linguagens")

rows = sizes.most_common(5)
other = total - sum(size for _, size in rows)
if other > 0:
    rows.append(("Outras", other))
colors = ["#70a5fd", "#ff9c73", "#bb97fa", "#4bdec2", "#f4c36b", "#8894b7"]
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="340" height="200" viewBox="0 0 340 200" font-family="Segoe UI,Arial,sans-serif">
<title>Volume por linguagem em bytes nos repositórios públicos próprios, sem forks</title>
<rect width="340" height="200" rx="5" fill="#1a1b27"/>
<text x="20" y="37" font-size="20" fill="#70a5fd">Linguagens por volume</text>''']
start = 0
for i, (name, size) in enumerate(rows):
    part = 100 * size / total
    label = f"{part:.2f}%".replace(".", ",")
    y = 65 + 23 * i
    color = colors[i]
    svg.append(f"""<circle cx="25" cy="{y-5}" r="5" fill="{color}"/>
<text x="38" y="{y}" fill="#d3dcfc" font-size="14">{escape(name)}</text>
<text x="175" y="{y}" text-anchor="end" font-size="14" fill="#58d1bf">{label}</text>
<circle cx="254" cy="117" r="50" fill="none" stroke="{color}" stroke-width="21" pathLength="100" stroke-dasharray="{part:.6f} 100" stroke-dashoffset="{-start:.6f}" transform="rotate(-90 254 117)"/>""")
    start += part
    print(name, label)
svg.append('<text x="254" y="122" text-anchor="middle" fill="#a9b1d6" font-size="14">bytes</text></svg>')
Path("linguagens.svg").write_bytes(("\n".join(svg)+"\n").encode())
