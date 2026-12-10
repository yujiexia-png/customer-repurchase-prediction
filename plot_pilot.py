"""Draw the June validation figure from the pilot JSON."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("figure", type=Path)
    args = parser.parse_args()
    data = json.loads(args.results.read_text(encoding="utf-8-sig"))
    groups = data["groups"]
    width, height = 680, 350
    top, bottom = 66, 274
    left, right = 56, 658
    max_rate = max(0.5, max(group["rate"] for group in groups) + 0.05)
    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">',
        '<title>30-day repurchase rate by recency, June 2011 validation cohort</title>',
        f'<rect width="{width}" height="{height}" fill="white"/>',
        '<g font-family="sans-serif" fill="#182b3b" font-size="12">',
        '<text x="22" y="28" font-size="19" font-weight="bold">Who repurchased within 30 days?</text>',
        '<text x="22" y="49">June 1, 2011 validation cohort | UCI Online Retail</text>',
    ]
    for percent in range(0, int(max_rate * 100) + 1, 10):
        y = bottom - (bottom - top) * percent / (100 * max_rate)
        elements.append(f'<line x1="{left}" x2="{right}" y1="{y}" y2="{y}" stroke="#e3ebee"/>')
        elements.append(f'<text x="{left - 7}" y="{y + 4}" text-anchor="end">{percent}%</text>')
    step = (right - left) / len(groups)
    for i, group in enumerate(groups):
        low, high = map(int, group["bin"].strip("()[]").split(","))
        x = left + (i + 0.5) * step
        bar = (bottom - top) * group["rate"] / max_rate
        y = bottom - bar
        elements.append(f'<rect x="{x - 39}" y="{y}" width="78" height="{bar}" fill="#216779"/>')
        elements.append(f'<text x="{x}" y="{y - 7}" text-anchor="middle" font-weight="bold">{group["rate"]:.1%}</text>')
        elements.append(f'<text x="{x}" y="{bottom + 21}" text-anchor="middle">{low + 1}-{high} days (n={group["n"]})</text>')
    elements.extend([
        '<text x="357" y="329" text-anchor="middle">Days since the last eligible order</text>',
        '</g></svg>',
    ])
    args.figure.write_text("\n".join(elements) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
