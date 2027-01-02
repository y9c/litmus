"""Bin selected sites and their depth-matched opportunity set together."""

import math
from pathlib import Path


def profile(annotations, selected, minimum):
    import polars as pl

    rows = pl.scan_csv(annotations, separator="\t", infer_schema=False)
    names = rows.collect_schema().names()
    depths = [k for k in names if k.startswith("Depth_")]
    pos, start, stop, length = (
        pl.col(k).cast(pl.Int64, strict=False)
        for k in (
            "transcript_start",
            "start_codon_pos",
            "stop_codon_pos",
            "transcript_length",
        )
    )
    end = stop + 3
    valid = (pos >= 0) & (pos < length) & (start >= 0) & (end > start) & (end <= length)
    deep = pl.any_horizontal(
        [pl.col(k).cast(pl.Float64, strict=False) > minimum for k in depths]
    )
    index = (
        pl.when(pos < start)
        .then(5 * pos // start.clip(1))
        .when(pos < end)
        .then(5 + 20 * (pos - start) // (end - start).clip(1))
        .otherwise(25 + 20 * (pos - end) // (length - end).clip(1))
    )
    keys = ["Chromosome", "End", "Strand"]
    sites = (
        rows.filter(deep & valid)
        .select(*keys, index.alias("bin"))
        .filter(pl.len().over(keys) == 1)
    )
    hits = (
        pl.scan_csv(selected, separator="\t", infer_schema=False)
        .select(
            pl.col("Chrom").alias("Chromosome"), pl.col("Pos").alias("End"), "Strand"
        )
        .unique()
        .with_columns(hit=pl.lit(1))
    )
    groups = (
        sites.join(hits, on=keys, how="left")
        .group_by("bin")
        .agg(pl.len(), pl.col("hit").sum())
        .collect()
    )
    bins = [(0, 0)] * 45
    for i, n, k in groups.iter_rows():
        bins[i] = k, n
    return bins


def draw(bins, minimum, adaptive):
    hit, total = map(sum, zip(*bins))
    cohort = "Adaptive calls" if adaptive else "q ≤ 0.05"
    title = f"{cohort} per 100 covered sites"
    out = [f'<section id="metagene" class="site-rate"><h2>{title}</h2>']
    if not total:
        return (
            out[0]
            + "<p>No unique coding-transcript assignments at this depth.</p></section>"
        )
    ceiling = max(1, math.ceil(max(100 * k / n for k, n in bins if n)))
    out.append(
        '<svg viewBox="0 0 510 160" role="img" aria-label="Site call rate by transcript region">'
    )
    for t in (0, 0.5, 1):
        y = 118 - 90 * t
        out.append(
            f'<path d="M42 {y}H492" stroke="#dbe5ea"/><text x="36" y="{y + 4}" text-anchor="end">{ceiling * t:g}%</text>'
        )
    prev = None
    for name, lo, hi in [("5′ UTR", 0, 5), ("CDS", 5, 25), ("3′ UTR", 25, 45)]:
        out.append(
            f'<text x="{42 + 5 * (lo + hi)}" y="16" text-anchor="middle">{name}</text>'
        )
        if lo:
            out.append(
                f'<path d="M{42 + 10 * lo} 22V151" stroke="#7c93a3" stroke-dasharray="3 3"/>'
            )
        for i in range(lo, hi):
            k, n = bins[i]
            x = 47 + 10 * i
            if not n:
                prev = None
                continue
            y = 118 - 90 * 100 * k / n / ceiling
            h = 21 * n / max(z for _, z in bins)
            if prev:
                out.append(
                    f'<path d="M{prev}L{x} {y:.2f}" stroke="#00776c" stroke-width="2"/>'
                )
            prev = f"{x} {y:.2f}"
            tip = f"{name} · bin {i - lo + 1}/{hi - lo} · {k:,} / {n:,} ({k / n:.2%})"
            out.append(
                f'<g><title>{tip}</title><rect x="{x - 4}" y="{151 - h:.2f}" width="8" height="{h:.2f}" fill="#98adbe"/><circle cx="{x}" cy="{y:.2f}" r="2.6" fill="#00776c"/><rect x="{x - 5}" y="23" width="10" height="130" fill="transparent"/></g>'
            )
    out.append(
        f"</svg><p>{hit:,} / {total:,} · depth &gt;{minimum} in ≥1 sample · unique coding assignment<br>Grey bars show covered sites per bin · each region scaled separately</p></section>"
    )
    return "".join(out)


def render(annotation, selected, audit):
    import json

    minimum = int(json.loads(Path(audit).read_text())["min_depth"])
    return draw(
        profile(annotation, selected, minimum),
        minimum,
        Path(selected).name == "filtered.adaptive.tsv",
    )
