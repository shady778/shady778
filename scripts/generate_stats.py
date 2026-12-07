import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_USER", "shady778")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

LANG_COLORS = {
    "Swift": "#F05138",
    "Objective-C": "#438EFF",
    "Kotlin": "#A97BFF",
    "Dart": "#00B4AB",
    "Java": "#B07219",
    "Python": "#3572A5",
    "JavaScript": "#F1E05A",
    "TypeScript": "#3178C6",
}


def fetch_json(url: str):
    headers = {"User-Agent": "shady-profile-generator"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    user = fetch_json(f"https://api.github.com/users/{USERNAME}")
    repos = fetch_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")

    public_repos = user.get("public_repos", len(repos))
    followers = user.get("followers", 0)
    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    total_forks = sum(r.get("forks_count", 0) for r in repos)

    lang_counts = {}
    for r in repos:
        lang = r.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1

    total_lang_repos = max(sum(lang_counts.values()), 1)
    top_langs = sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:4]

    # Build stacked bar segments (width = 516px inside right panel)
    bar_x = 0
    bar_segments = []
    legend_items = []
    for idx, (lang, count) in enumerate(top_langs):
        pct = (count / total_lang_repos) * 100
        seg_w = max(int(round((count / total_lang_repos) * 516)), 12)
        if idx == len(top_langs) - 1:
            seg_w = max(516 - bar_x, 8)
        color = LANG_COLORS.get(lang, "#71717A")
        bar_segments.append(
            f'<rect x="{bar_x}" y="0" width="{seg_w}" height="10" fill="{color}" />'
        )
        bar_x += seg_w

        col = idx % 2
        row = idx // 2
        lx = col * 260
        ly = row * 28
        legend_items.append(
            f'<g transform="translate({lx}, {ly})">'
            f'<circle cx="6" cy="8" r="5" fill="{color}" />'
            f'<text x="20" y="12" fill="#E4E4E7" font-family="ui-monospace, monospace" font-size="12.5" font-weight="600">{lang}</text>'
            f'<text x="150" y="12" fill="#71717A" font-family="ui-monospace, monospace" font-size="12">{pct:.0f}% ({count})</text>'
            f'</g>'
        )

    updated_str = datetime.now(timezone.utc).strftime("%b %d, %Y")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="200" viewBox="0 0 1200 200" fill="none">
  <rect width="1200" height="200" rx="16" fill="#111215" />
  <rect x="0.75" y="0.75" width="1198.5" height="198.5" rx="15.25" stroke="#27272A" stroke-width="1.5" />

  <!-- Left Panel: Live Account Metrics -->
  <g transform="translate(24, 24)">
    <rect width="560" height="152" rx="12" fill="#18191D" stroke="#27272A" />
    <text x="22" y="30" fill="#FAFAFA" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="14" font-weight="700">
      GitHub Telemetry · @{USERNAME}
    </text>
    <text x="538" y="30" text-anchor="end" fill="#71717A" font-family="ui-monospace, monospace" font-size="11">
      Updated {updated_str}
    </text>
    <line x1="20" y1="44" x2="540" y2="44" stroke="#27272A" />

    <!-- 4 Metric Columns -->
    <g transform="translate(24, 72)">
      <text x="0" y="22" fill="#F05138" font-family="-apple-system, BlinkMacSystemFont, sans-serif" font-size="30" font-weight="800">{public_repos}</text>
      <text x="0" y="46" fill="#A1A1AA" font-family="ui-monospace, monospace" font-size="11.5">Public Repos</text>
    </g>
    <g transform="translate(158, 72)">
      <text x="0" y="22" fill="#FAFAFA" font-family="-apple-system, BlinkMacSystemFont, sans-serif" font-size="30" font-weight="800">{total_stars}</text>
      <text x="0" y="46" fill="#A1A1AA" font-family="ui-monospace, monospace" font-size="11.5">Total Stars</text>
    </g>
    <g transform="translate(292, 72)">
      <text x="0" y="22" fill="#FAFAFA" font-family="-apple-system, BlinkMacSystemFont, sans-serif" font-size="30" font-weight="800">{followers}</text>
      <text x="0" y="46" fill="#A1A1AA" font-family="ui-monospace, monospace" font-size="11.5">Followers</text>
    </g>
    <g transform="translate(424, 72)">
      <text x="0" y="22" fill="#FAFAFA" font-family="-apple-system, BlinkMacSystemFont, sans-serif" font-size="30" font-weight="800">{total_forks}</text>
      <text x="0" y="46" fill="#A1A1AA" font-family="ui-monospace, monospace" font-size="11.5">Forks</text>
    </g>
  </g>

  <!-- Right Panel: Language Distribution -->
  <g transform="translate(604, 24)">
    <rect width="572" height="152" rx="12" fill="#18191D" stroke="#27272A" />
    <text x="24" y="30" fill="#FAFAFA" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif" font-size="14" font-weight="700">
      Primary Languages
    </text>
    <text x="548" y="30" text-anchor="end" fill="#71717A" font-family="ui-monospace, monospace" font-size="11">
      SELF-HOSTED SVG
    </text>
    <line x1="24" y1="44" x2="548" y2="44" stroke="#27272A" />

    <g transform="translate(28, 62)">
      <clipPath id="barClip">
        <rect width="516" height="10" rx="5" />
      </clipPath>
      <g clip-path="url(#barClip)">
        {''.join(bar_segments)}
      </g>
    </g>

    <g transform="translate(28, 92)">
      {''.join(legend_items)}
    </g>
  </g>
</svg>
"""

    os.makedirs("assets", exist_ok=True)
    with open("assets/stats.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    main()

