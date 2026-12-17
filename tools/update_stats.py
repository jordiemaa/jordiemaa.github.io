"""Rewrite the media kit numbers in index.html from stats.json.

Usage: python3 tools/update_stats.py
stats.json holds raw numbers; this script formats them (42311 -> 42.3K)
and replaces the text of every element marked data-stat="<key>".
"""
import json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def short(n, keep_decimal=True):
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K" if keep_decimal else f"{int(n // 1000)}K"
    return str(int(n))


def main():
    st = json.loads((ROOT / "stats.json").read_text())
    values = {
        "period": st["period"],
        "ig_followers": short(st["ig_followers_raw"]),
        "ig_views": short(st["ig_views_raw"]),
        "ig_engagement": f'{100 * st["ig_engagements_raw"] / st["ig_views_raw"]:.1f}%',
        "tt_followers": short(st["tt_followers_raw"]),
        # headline rounds down to a clean number, e.g. 80,811 -> 80K
        "total_followers": short(st["ig_followers_raw"] + st["tt_followers_raw"], keep_decimal=False),
    }
    path = ROOT / "index.html"
    html = path.read_text()
    for key, val in values.items():
        pattern = re.compile(r'(<(\w+)[^>]*\bdata-stat="%s"[^>]*>)(.*?)(</\2>)' % re.escape(key), re.S)
        html, n = pattern.subn(lambda m: m.group(1) + val + m.group(4), html)
        print(f"{key:16} -> {val:45} ({n} spot{'s' if n != 1 else ''})")
    path.write_text(html)


if __name__ == "__main__":
    main()
