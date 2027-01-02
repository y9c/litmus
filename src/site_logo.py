"""Site-level sequence information and independent coverage summaries."""

import csv
import math
from collections import Counter
from pathlib import Path

if __package__:
    from .report_html import logo_letter, _LOGO_COLORS
else:
    from report_html import logo_letter, _LOGO_COLORS


def site_logo(path, base, sources):
    """One centered window per selected locus, independent of read depth."""
    base = base.upper()
    alphabet = "ACGU" if base == "A" else "ACGT"
    positions = [Counter() for _ in range(15)]
    calls = Counter()
    total = 0
    with open(path) as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            total += 1
            seq = row["Motif"].upper().replace("U", "T")
            mid = len(seq) // 2
            if mid < 7 or len(seq) % 2 == 0 or seq[mid] != base:
                continue
            window = seq[mid - 7 : mid + 8]
            if base == "A":
                window = window.replace("T", "U")
            if not set(window) <= set(alphabet):
                continue
            calls[window[6:9]] += 1
            for counter, letter in zip(positions, window):
                counter[letter] += 1
    n = sum(calls.values())
    cohort = {
        "filtered.adaptive.tsv": "Adaptive calls",
        "filtered.q05.tsv": "q ≤ 0.05",
    }.get(Path(path).name, "Filtered candidates")
    parts = [
        f'<section id="logo"><h2>Sequence context · {cohort} · {total:,} sites</h2>'
    ]
    if n < 20:
        parts.append(
            f"<p>{n:,} complete windows. Sequence logo requires at least 20.</p>"
        )
    else:
        parts.append(
            '<div class="site-bits"><svg role="img" aria-label="Sequence information in bits" viewBox="0 0 504 145">'
        )
        for bit in range(3):
            y = 118 - 52 * bit
            parts.append(
                f'<path d="M23 {y}H500" stroke="#dae5e9"/><text x="6" y="{y + 4}">{bit}</text>'
            )
        for i, column in enumerate(positions):
            x = 24 + 32 * i
            bits = 2 + sum(v / n * math.log2(v / n) for v in column.values())
            y = 118
            detail = " · ".join(
                f"{letter} {column[letter] / n:.2%}" for letter in alphabet
            )
            parts.append(
                f'<g><title>{i - 7:+d} · {detail}</title><rect x="{x}" y="10" width="32" height="108" fill="transparent"/>'
            )
            for letter, count in sorted(column.items(), key=lambda kv: (kv[1], kv[0])):
                height = 52 * bits * count / n
                y -= height
                if height >= 0.1:
                    parts.append(logo_letter(letter, x + 2, y, 28, height))
            parts.append(
                f'</g><text x="{x + 16}" y="136" text-anchor="middle">{i - 7}</text>'
            )
        parts.append("</svg></div>")
        key = " ".join(f'<b style="color:{_LOGO_COLORS[b]}">{b}</b>' for b in alphabet)
        parts.append(
            f"<p>{key} · {n:,} complete 15-mers · 2 − H (bits) · position 0 fixed by assay</p>"
        )
    parts.append("</section>")
    if len(sources) != 1:
        return "".join(parts)
    with open(sources[0]) as fh:
        records = {
            r["Motif"].replace("U", "T"): r for r in csv.DictReader(fh, delimiter="\t")
        }
    if not records:
        return "".join(parts)
    parts.append('<section class="motif-matrices">')
    for rates, title in [
        (True, "All covered sites · unconverted"),
        (False, f"{cohort} · sites by motif"),
    ]:
        parts.append(
            f'<div><h2>{title}</h2><div class="motif-cells"><strong>−1 / +1</strong>'
        )
        parts.extend(f"<strong>{b}</strong>" for b in alphabet)
        for left in alphabet:
            parts.append(f"<strong>{left}</strong>")
            for right in alphabet:
                motif = left + base + right
                r = records.get(motif.replace("U", "T"))
                num, den = (
                    (int(r["Unconverted"]), int(r["Depth"]))
                    if rates and r
                    else ((0, 0) if rates else (calls[motif], n))
                )
                value = num / den if den else 0
                text = (f"{value:.2%}" if rates else f"{num:,}") if den else "—"
                intensity = min(0.42, 0.42 * math.sqrt(value / (0.1 if rates else 1)))
                rgb = "39,115,164" if rates else "0,139,117"
                tip = f"{motif} · {num:,} / {den:,}" if den else f"{motif} · no data"
                parts.append(
                    f'<span title="{tip}" style="background:rgba({rgb},{intensity:.3f})">{text}</span>'
                )
        caption = (
            "Σ unconverted / Σ depth · group 1 · includes positive sites"
            if rates
            else f"{n:,} complete windows · one vote per site"
        )
        parts.append(f"</div><p>{caption}</p></div>")
    return "".join(parts) + "</section>"


def refresh_context(root, base, samples, body):
    """Rebuild the final report even if an older sites.html has a coverage logo."""
    import re

    selected = "filtered.adaptive.tsv" if base == "A" else "filtered.q05.tsv"
    path = root / "report_sites" / selected
    body = re.sub(r'<section id="logo".*?</section>', "", body, flags=re.S)
    if not path.exists():
        return body
    sources = []
    if len(samples) == 1:
        sample = next(iter(samples))
        table = root / "internal_files/stats/ratio/by_motif" / f"{sample}.genome.tsv"
        if table.is_file():
            sources.append(table)
    panel = site_logo(path, base, sources)
    marker = '<section id="motifconv"'
    if marker in body:
        return body.replace(marker, panel + marker, 1)
    return body + panel
