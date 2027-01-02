"""Offline, run-level summary. Keep mapping decisions separate from BAM record counts."""

import csv
import os

if __package__:
    from . import report_nav
    from .diagnostics import (
        assignment,
        composition,
        depth_curve,
        evidence_grid,
        flanks,
        footprint,
        retention,
    )
    from .figures import figures, site_charts
else:
    import report_nav
    from diagnostics import (
        assignment,
        composition,
        depth_curve,
        evidence_grid,
        flanks,
        footprint,
        retention,
    )
    from figures import figures, site_charts
import json
import math
import re
from collections import Counter
from html import escape
from pathlib import Path


def rows(path):
    if path.exists():
        with path.open() as f:
            yield from csv.DictReader(
                (line for line in f if not line.startswith("#")), delimiter="\t"
            )


def percent(n, d):
    if not d:
        return "—"
    if 0 < n / d < 0.00005:
        return "&lt;0.01%"
    if 0.99995 <= n / d < 1:
        return "&gt;99.99%"
    return f"{100 * n / d:.2f}%"


def qc_rate(value):
    try:
        rate = float(value)
    except (ValueError, TypeError):
        return "—"
    return percent(rate, 1) if math.isfinite(rate) else "—"


def screen_plot(values):
    """Counts on a shared log1p scale, including zero."""
    peak = max((n for _, n in values), default=0)
    points = []
    labels = []
    for i, (label, n) in enumerate(values):
        x = 124 + 146 * math.log1p(n) / (math.log1p(peak) or 1)
        y = 14 + 22 * i
        points.append(f"{x:.2f},{y}")
        labels.append(
            f'<text x="1" y="{y + 4}">{escape(label)}</text>'
            f'<path d="M124 {y}H270" stroke="#dae6ec"/>'
            f'<circle cx="{x:.2f}" cy="{y}" r="4" fill="#00796e"/>'
            f'<text x="353" y="{y + 4}" text-anchor="end">{n:,}</text>'
        )
    return f"""<figure class="diagnostic"><h3>Candidate screen · loci</h3>
<svg role="img" aria-label="Locus count per filter" viewBox="0 0 356 {22 * len(values) + 6}">
<polyline points="{" ".join(points)}" stroke="#00796e" stroke-width="1.6" fill="none"/>
{"".join(labels)}</svg><figcaption>log(1 + count) · union across libraries · BH per library</figcaption></figure>"""


def resource_panel(jobs):
    if not jobs:
        return ""

    def value(raw):
        try:
            number = float(raw)
        except (TypeError, ValueError):
            return None
        return number if math.isfinite(number) and number >= 0 else None

    def cell(number, scale):
        if number is None:
            return "<td>—</td>"
        width = 100 * number / scale if scale else 0
        return f'<td style="--fill:{width:.2f}%">{number:,.2f}</td>'

    data = []
    for seconds, name, rss, cpu in jobs:
        cpu = value(cpu)
        active = cpu / seconds if seconds and cpu is not None else None
        data.append((name, seconds, active, value(rss)))
    maxima = [max(row[i] or 0 for row in data) for i in (1, 2, 3)]
    records = "".join(
        f"<tr><td>{escape(name)}</td>"
        + "".join(cell(x, scale) for x, scale in zip(metrics, maxima, strict=True))
        + "</tr>"
        for name, *metrics in sorted(data, key=lambda row: (-row[1], row[0]))
    )
    caps = []
    for key, unit in (("LITMUS_CORES", "cores"), ("LITMUS_MEMORY_MIB", "MiB")):
        raw = os.getenv(key, "")
        if raw.isdecimal():
            caps.append(f"{raw} {unit}")
    budget = " · ".join(caps)
    return f"""<article class="job-view">
<div class="job-heading"><h2>Job resources</h2><span>{len(data)} jobs · {budget or "Recorded benchmarks"}</span>
<input type="search" aria-label="Filter jobs" placeholder="Filter jobs"></div>
<div class="job-scroll data-pane"><table><thead><tr><th>Job</th><th>Time (s)</th><th>Mean cores</th><th>Peak RSS (MiB)</th></tr></thead>
<tbody>{records}</tbody></table></div>
<p class="note">Recorded jobs in this output directory, longest first. Mean cores = CPU seconds / elapsed seconds. Shading scales to each column maximum. Jobs may overlap. Missing values are shown as —.</p></article>"""


def build(root, base, runs, panels=None):
    internal = root / "internal_files"
    stats = internal / "stats"
    clean = mapped = raw = target = retained = 0
    mapping_rows = []
    checks = []
    layers, modes, captures = Counter(), set(), set()
    assay = {"A": "A → G", "C": "C → T"}.get(base, base)
    for run in runs:
        f = stats / "map" / (run + ".summary")
        text = f.read_text()
        total = re.search(r"Total (reads|pairs):\s*(\d+)", text)
        missed = re.search(r"Aligned [^\n]*?0 time:\s*(\d+)", text)
        if not total or not missed:
            raise ValueError(f"Missing mapping counts in {f}")
        n = int(total[2])
        modes.add(total[1])
        mapping_rows.append((run, n, n - int(missed[1])))
        clean += n
        mapped += n - int(missed[1])
        for key, count in re.findall(
            r"^\s*([^:\n]+):\s*(\d+)\s*$",
            text.partition("Per-layer claimed reads:")[2],
            re.MULTILINE,
        ):
            layers[key.strip()] += int(count)
        f = internal / "qc/trimming" / (run + "_mqc.tsv")
        data = json.loads(f.read_text())
        raw += data["read_counts"]["input"]
        if data["read_counts"].get("output", n) != n:
            checks.append(escape(run) + " · trim output and mapping input differ")
        if n and int(missed[1]) > n / 2:
            checks.append(
                escape(run)
                + " · more than half of mapping inputs are unmapped. Check library orientation and reference."
            )
        captures.update(
            str(x["value"])
            for x in (data.get("barcode") or {}).get("parts", [])
            if x["kind"] == "capture"
        )
    outcomes = []
    samples = []
    for name in sorted(set(runs.values())):
        f = stats / "count" / (name + ".tsv")
        with f.open() as stream:
            counts = {k: int(v) for k, v in csv.reader(stream, delimiter="\t") if v}
        target += sum(counts.get(k + "_Passed", 0) for k in ("Transcript", "Genome"))
        retained += sum(counts.get(k + "_Dedup", 0) for k in ("Transcript", "Genome"))
        outcomes.append(composition(name, counts))
        samples.append(f.stem)
    if not samples:
        return ""
    unit = next(iter(modes)) if len(modes) == 1 else "fragments"
    hist, motifs = Counter(), Counter()
    grid = Counter()
    calls = 0
    examples = []
    support, coverage, evidence = Counter(), Counter(), Counter()
    filtered = root / "report_sites/filtered.tsv"
    if not filtered.exists():
        raise FileNotFoundError(filtered)

    def count(value):
        return 0 if value in (None, "", "NA", "NaN", ".") else int(float(value))

    with filtered.open() as file:
        data = csv.reader(file, delimiter="\t")
        header = next(data, [])
        if header:
            site_samples = [
                k[6:]
                for k in header
                if k.startswith("Depth_") and "Uncon_" + k[6:] in header
            ]
            indices = [
                (
                    sample,
                    header.index("Depth_" + sample),
                    header.index("Uncon_" + sample),
                )
                for sample in site_samples
            ]
            motif_idx = header.index("Motif3") if "Motif3" in header else None
            location = [
                header.index(k) for k in ("Chrom", "Pos", "Strand") if k in header
            ]
            for row in data:
                if not row:
                    continue
                calls += 1
                depth = unconverted = 0
                for sample, di, ui in indices:
                    n = count(row[di])
                    if n > 0:
                        depth += n
                        support[sample] += 1
                        coverage[sample] += n
                        u = count(row[ui])
                        unconverted += u
                        evidence[sample] += u
                band = (depth >= 20) + (depth >= 50) + (depth >= 100) + (depth >= 500)
                hist[min(depth, 1000)] += 1
                if depth and 0 <= unconverted <= depth:
                    grid[band, min(9, 10 * unconverted // depth)] += 1
                motif = (row[motif_idx] if motif_idx is not None else "") or "Unknown"
                motifs[motif] += 1
                if calls <= 8:
                    locus = " · ".join(escape(row[i]) for i in location) or "—"
                    examples.append(
                        f"<tr><td>{locus}</td><td>{escape(motif)}</td>"
                        f"<td>{depth:,}</td><td>{unconverted:,}</td>"
                        f"<td>{percent(unconverted, depth)}</td></tr>"
                    )
    if header and site_samples:
        result_names = site_samples
    else:
        result_names = samples
    results = "".join(
        f"<tr><td>{escape(s)}</td><td>{support[s]:,}</td><td>{coverage[s]:,}</td><td>{evidence[s]:,}</td><td>{percent(evidence[s], coverage[s])}</td></tr>"
        for s in result_names
    )
    qc = []
    for name in samples:
        f = internal / "qc/rnaseq" / (name + ".metrics.tsv")
        if not f.exists():
            continue
        with f.open() as stream:
            metrics = dict(
                r[:2] for r in csv.reader(stream, delimiter="\t") if len(r) >= 2
            )
        qc.append(
            "<tr><td>"
            + escape(metrics.get("Sample", f.stem))
            + "</td>"
            + "".join(
                "<td>" + qc_rate(metrics.get(k)) + "</td>"
                for k in (
                    "High Quality Rate",
                    "Exonic Rate",
                    "Intronic Rate",
                    "Intergenic Rate",
                    "Base Mismatch",
                )
            )
            + "</tr>"
        )
    stages = []
    for f in (root / ".snakemake/benchmarks").glob("*.benchmark.txt"):
        if f.name.startswith(("all.", "final_report.")):
            continue
        for r in rows(f):
            if r.get("s", "").replace(".", "", 1).isdigit():
                rss = r.get("max_rss", "")
                stages.append(
                    (
                        float(r["s"]),
                        f.name.split(".benchmark")[0],
                        rss,
                        r.get("cpu_time"),
                    )
                )
    config = root / "mapping.generated.yaml"
    pipeline = ""
    if config.exists():
        import yaml

        cfg = yaml.safe_load(config.read_text())
        pipeline = "  →  ".join(
            escape(str(x["key"])) + " <b>" + escape(str(x.get("scheme", ""))) + "</b>"
            for x in cfg.get("layers", [])
        )
        pipeline += " &nbsp; / &nbsp; Library " + escape(str(cfg.get("library", "—")))
    if captures:
        pipeline += (
            " &nbsp; / &nbsp; Capture " + escape(", ".join(sorted(captures))) + " nt"
        )

    def compact(v):
        return (
            f"{v / 1e6:.2f}M"
            if v >= 1e6
            else f"{v / 1000:.1f}k"
            if v >= 1000
            else str(v)
        )

    selected = root / "report_sites" / (
        "filtered.adaptive.tsv" if base == "A" else "filtered.q05.tsv"
    )
    result = ("Candidate sites", compact(calls), f"{calls:,} filtered loci")
    if selected.is_file():
        with selected.open() as fh:
            next(fh, None)
            called = sum(1 for row in fh if row.strip())
        result = ("Called sites", f"{called:,}", f"{called:,} calls · {calls:,} candidates")
    cards = [
        (f"Input {unit}", compact(raw), f"{raw:,} raw"),
        ("Trim retention", percent(clean, raw), f"{clean:,} / {raw:,}"),
        ("Mapping rate", percent(mapped, clean), f"{mapped:,} / {clean:,} trimmed"),
        (
            "Target retention",
            percent(retained, raw),
            f"{retained:,} after dedup / {raw:,} raw",
        ),
        result,
    ]
    header = "".join(
        f'<div title="{d}"><span>{k}</span><strong>{v}</strong></div>'
        for k, v, d in cards
    )
    flow = retention([raw, clean, mapped, target, retained])
    layer = assignment(layers, clean, mapped)
    perf = resource_panel(stages)
    sample_table = f"""<article><h2>Filtered candidates by sample</h2>
<table><thead><tr><th>Sample</th><th>Covered loci</th><th>Depth</th><th>Unconverted</th><th>Fraction</th></tr></thead><tbody>{results}</tbody></table></article>"""
    candidate_summary = ""
    if 0 < calls <= 8:
        candidate_summary = f"""<article><h2>Filtered loci · pooled across samples</h2>
<table><thead><tr><th>Locus</th><th>Motif</th><th>Depth</th><th>Unconverted</th><th>Fraction</th></tr></thead><tbody>{"".join(examples)}</tbody></table></article>"""
    elif calls:
        candidate_summary = (
            '<div class="candidate-plots">'
            + depth_curve(hist)
            + flanks(motifs)
            + evidence_grid(grid)
            + "</div>"
        )
    if len(result_names) > 1 or not 0 < calls <= 8:
        candidate_summary += sample_table
    if panels is not None:
        run_table = ""
        if len(mapping_rows) > 1:
            records = "".join(
                f"<tr><td>{escape(r)}</td><td>{n:,}</td><td>{m:,}</td><td>{percent(m, n)}</td></tr>"
                for r, n, m in mapping_rows
            )
            run_table = f"<article><table><thead><tr><th>Run</th><th>Trimmed</th><th>Mapped</th><th>Rate</th></tr></thead><tbody>{records}</tbody></table></article>"
        panels["mapping"] = (
            '<div class="mapping-plots">'
            + flow
            + layer
            + "".join(outcomes)
            + "</div>"
            + run_table
        )
        panels["sites"] = candidate_summary
        panels["bam"] = (
            (
                "<article><table><thead><tr><th>Sample</th><th>High quality</th><th>Exonic</th><th>Intronic</th><th>Intergenic</th><th>Mismatch</th></tr></thead><tbody>"
                + "".join(qc)
                + "</tbody></table></article>"
            )
            if qc
            else ""
        )
        if stages:
            panels["resources"] = (
                '<div class="resource-grid">'
                + footprint([job[:3] for job in stages])
                + perf
                + "</div>"
            )
    if not calls:
        checks.append(
            "No candidates passed. Check covered sites and depth in Sites &amp; motifs."
        )
    notices = "".join(f'<p class="note warn">{msg}</p>' for msg in checks)
    return f"""<div class="context">{escape(assay)} &nbsp; / &nbsp; {escape(", ".join(samples))} &nbsp; · &nbsp; {pipeline}</div>
<div class="stats">{header}</div>{notices}""" + (
        candidate_summary if panels is None else ""
    )


STYLE = """
:root{color-scheme:light;--bg:#fff;--fg:#142e43;--muted:#50697c;--line:#cfdee6;--line2:#e2ebef;--head:#f2f7f9;--zebra:#f8fbfc;--chip:#e6f4f4;--accent:#00796f;--pass:#087453;--warn:#955b00;--fail:#bb3741}
body{font-variant-numeric:tabular-nums;max-width:1440px;margin:auto}
header{background:white;color:var(--fg);padding:18px 3% 8px;border-top:4px solid var(--accent)}
header b,.context b{color:var(--accent)}
header b{letter-spacing:2px;margin-right:18px}
header .meta,.context,.note,small{color:var(--muted)}
nav{background:white;padding:0 3%;overflow:auto;flex-wrap:nowrap;gap:22px}
nav a{border:none;border-radius:0;padding:9px 0;white-space:nowrap;font-weight:600;border-bottom:3px solid transparent}
nav a[aria-current]{border-color:var(--accent);color:var(--accent)}
main{max-width:none;padding:14px 3%}
.context{font-size:13px;overflow-wrap:anywhere}
.stats,.spread{display:grid;gap:12px 3%}
.stats{grid-template-columns:repeat(5,1fr);padding:14px 0;border-bottom:1px solid var(--line)}
.stats span{font-size:13px;font-weight:600}
.stats strong{display:block;font-size:clamp(20px,2vw,30px);line-height:1.25;letter-spacing:-.5px}
.stats div:nth-child(3) strong,.stats div:last-child strong{color:var(--accent)}
.stats small,.note,small{font-size:12px}
.spread{grid-template-columns:repeat(2,minmax(0,1fr))}
article,.panel{overflow-x:auto}
summary{cursor:pointer;color:var(--accent);font-weight:600;padding:4px 0}
article h2,.panel h2{margin:15px 0 8px;font-size:16px;border-bottom:1px solid var(--line)}
.meter{display:grid;grid-template-columns:23% 1fr 18% 15%;gap:2%;align-items:center;font-size:13px;line-height:1.95;text-align:right}
.meter span{text-align:left;overflow-wrap:anywhere}
.meter i,.meter b{display:block;height:8px;background:#edf3f5;border-radius:2px}
.meter b{background:#06887b}.blue .meter b{background:#4474b4}
.note{margin:8px 0 0;padding:6px 0;border-bottom:1px solid var(--line2)}
th,td{border-width:0 0 1px;padding:5px 7px}th{top:0}
.panel>section{overflow:auto}
.plots,.flags{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 2.4%}
.plots article h2,figure h3{font-size:14px;margin:12px 0 5px;letter-spacing:.1px}
figure{margin:0;min-width:0;break-inside:avoid}
figure svg{width:100%;display:block;max-height:175px;overflow:visible}
figure text{font:11px Arial;fill:#435b71}
figcaption,.flags{font-size:12px}
figcaption span{margin-right:8px;display:inline-block}
.flags div{padding:4px 0;border-bottom:1px solid var(--line2)}
.flags span{float:right;margin-left:5px}
select{margin-top:8px}
.meter{grid-template-columns:31% 1fr 19%;line-height:1.8;font-size:12px}
.meter strong{display:none}
.stats{padding:8px 0}
.stats strong{font-size:24px}
details{margin:7px 0}
.slice{fill:transparent;cursor:crosshair}
.slice:hover,.slice.selected{fill:#00847524}
figure{position:relative}
figure svg{max-height:205px}
figure h3{color:#17394c}
figcaption{color:var(--muted);line-height:1.45}
.plots{row-gap:10px;margin:8px 0 14px}
.plots>*{min-width:0}
.plots article h2,figure h3{font-size:14px;line-height:1.4;padding:5px 0;border:0;margin:0}
.plots>article,.plots>figure{border-top:1px solid var(--line);padding-top:5px}
.stats{border:0;gap:12px;padding:14px 0}
.stats>div{background:#f1f6f7;padding:9px 12px;border-radius:5px}
.stats span{color:var(--muted);font-size:12px}
.stats strong{font-size:clamp(19px,2vw,27px)}
.stats div:nth-child(3),.stats div:last-child{background:#e7f5f2}
.flags{gap:4px 16px;margin:8px 0 16px}
.flags span{padding:0 5px;border-radius:3px;font-size:11px;font-weight:600}
.flags .pass{background:#e5f4ef;color:#05634f}
.flags .warn{background:#fff0d7;color:#874b0e}
.flags .fail{background:#fbe7e1;color:#a53b20}
.panel{overflow:visible}
.panel>section,.panel>details,.panel>table,article{overflow-x:auto}
.panel>table{display:block}
.note{line-height:1.55}
#probe{position:fixed;z-index:30;max-width:min(350px,92vw);background:#132f43;color:white;padding:7px 11px;font-size:12px;line-height:1.5;border-radius:4px;pointer-events:none}
nav a:focus-visible,figure:focus-visible{outline:2px solid var(--accent);outline-offset:-2px}
nav a{padding:11px 0}
@media(max-width:640px){header{padding-top:10px;gap:3px}nav{gap:16px}main{padding-top:9px}.stats{gap:6px}.stats>div{padding:7px}figure svg{max-height:none}.context{font-size:12px}}
@media print{#probe{display:none}.stats>div{padding:4px}}
@media(max-width:1030px){.plots,.flags{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:640px){.plots,.flags{grid-template-columns:100%}}
@media(max-width:900px){.spread{grid-template-columns:100%}.stats{grid-template-columns:repeat(3,1fr)}}
@media(max-width:570px){.stats{grid-template-columns:repeat(2,1fr)}.meter{font-size:12px;grid-template-columns:26% 1fr 19% 17%}header h1{font-size:17px}}
@media print{.panel[hidden]{display:block}.panel{break-before:page;overflow:visible}.panel:first-child{break-before:auto}article,svg,tr{break-inside:avoid}*{print-color-adjust:exact}nav{display:none}th,td{white-space:normal;overflow-wrap:anywhere;font-size:9px}}
"""

NAV = """<script>
const probe=document.createElement('output');
probe.id='probe';probe.hidden=true;document.body.append(probe);
function hideProbe(){
 probe.hidden=true;document.querySelector('.slice.selected')?.classList.remove('selected');
}
function readPoint(el,x,y){
 hideProbe();
 if(el.matches('.slice'))el.classList.add('selected');
 probe.textContent=el.dataset.tip;probe.hidden=false;
 probe.style.left=Math.max(4,Math.min(innerWidth-probe.offsetWidth-6,x+10))+'px';
 probe.style.top=(y>probe.offsetHeight+14?y-probe.offsetHeight-10:y+14)+'px';
}
document.querySelectorAll('figure svg,.site-rate svg,.site-bits svg').forEach(svg=>{
 const points=Array.from(svg.querySelectorAll('title'),title=>{
  const el=title.parentElement;el.dataset.tip=title.textContent;title.remove();return el;
 });
 if(!points.length)return;
 svg.setAttribute('tabindex','0');
 svg.setAttribute('aria-description','Use left and right arrows to inspect values.');
 let i=-1;
 svg.addEventListener('keydown',e=>{
  if(e.key==='Escape')return hideProbe();
  if(!['ArrowLeft','ArrowRight'].includes(e.key))return;
  e.preventDefault();i=(i+(e.key==='ArrowRight'?1:-1)+points.length)%points.length;
  const r=points[i].getBoundingClientRect();readPoint(points[i],r.left+r.width/2,r.top);
 });
 svg.addEventListener('blur',hideProbe);
});
document.querySelectorAll('.motif-cells span[title]').forEach(cell=>{
 cell.dataset.tip=cell.title;cell.setAttribute('aria-label',cell.title);cell.removeAttribute('title');
 cell.tabIndex=0;
 cell.addEventListener('focus',()=>{const r=cell.getBoundingClientRect();readPoint(cell,r.left,r.top)});
 cell.addEventListener('blur',hideProbe);
});
document.addEventListener('keydown',e=>{if(e.key==='Escape')hideProbe()});
document.addEventListener('pointermove',e=>{
 const el=e.target.closest('[data-tip]');
 if(el)readPoint(el,e.clientX,e.clientY);else if(!probe.hidden)hideProbe();
});
document.addEventListener('pointerdown',e=>{
 const el=e.target.closest('[data-tip]');
 if(el)readPoint(el,e.clientX,e.clientY);else hideProbe();
});
window.addEventListener('scroll',hideProbe,true);
</script>"""


def render(root, base, runs, bodies, styles, script, stamp):
    version = (Path(__file__).resolve().parents[1] / "VERSION").read_text().strip()
    if len(bodies) != 5:
        raise ValueError("Expected five report sections")
    trim, unmapped, rna = figures(root, runs)
    supplemental = {}
    panels = [build(root, base, runs, supplemental), *bodies]
    for i, plots in [(1, trim), (2, unmapped), (5, rna)]:
        if plots:
            # Preserve the raw overview and sequence tables. The same QC
            # curves are already drawn above with both mates aligned.
            if i in (1, 2):
                # Older archived QC sections predate the plot markers.
                panels[i] = re.sub(
                    r"<!--qc-plots-->.*?<!--/qc-plots-->|"
                    r"<h3[^>]*>(?:Per base sequence quality|Per sequence quality scores|"
                    r"Per sequence GC content|Per base sequence content|Adapter Content)</h3>"
                    r'<div class="svgwrap"><div style="overflow-x:auto"><svg[^<]*>.*?</svg>'
                    r"(?:(?!</section>|<h3|<table).)*?</div></div></div>",
                    "",
                    panels[i],
                    flags=re.DOTALL,
                )
            panels[i] = plots + panels[i]
    diagnostics = []
    audit = root / "report_sites/filtered.tsv.audit.json"
    if audit.exists():
        a = json.loads(audit.read_text())
        labels = {"cam": "CAM-seq", "glori": "GLORI", "etam": "eTAM-seq"}
        profiles = []
        for name, spec in a.get("site_models", {}).items():
            if spec["assay"] not in labels:
                continue
            control = " · IVT " + escape(spec["ivt"]) if "ivt" in spec else ""
            profiles.append(
                f"<b>{escape(name)}</b> · {labels[spec['assay']]}{control}"
                f" · {a.get('bh_by_library', {}).get(name, 0):,} calls at q ≤ 0.05"
            )
        if profiles:
            diagnostics.append(
                '<div class="model-note">' + "<br>".join(profiles) + "</div>"
            )
        diagnostics.append(
            screen_plot(
                [
                    ("Eligible", a["eligible"]),
                    (f"Depth >{a['min_depth']}", a["depth"]),
                    (
                        f"Unconverted ≥{a['min_support']}"
                        if "min_support" in a
                        else f"Fraction ≥{a['min_ratio']:.0%}",
                        a["fraction"],
                    ),
                    ("Retained", a["kept"]),
                    *(
                        [("BH q ≤ 0.05", a["significant"])]
                        if "significant" in a
                        else []
                    ),
                ],
            )
        )
    if __package__:
        from .site_logo import refresh_context
    else:
        from site_logo import refresh_context
    panels[4] = refresh_context(root, base, set(runs.values()), panels[4])
    panels[4] = (
        '<div class="site-lead">'
        + "".join(diagnostics)
        + supplemental.get("sites", "")
        + "</div>"
        + site_charts(root)
        + panels[4]
    )
    layouts = {run.split("/")[0] for run in runs}
    layout = (
        {"SE": "Single-end", "PE": "Paired-end"}.get(next(iter(layouts)), "Mixed")
        if len(layouts) == 1
        else "Mixed"
    )
    note = (
        "Mapping includes mask hits. Target counts use single reads."
        if layouts == {"SE"}
        else "Mapping includes mask hits and R2-only pairs. Target counts use R1 or single reads."
    )
    panels[3] = (
        f'<p class="note">{note} Deduplication logs count reads.</p>'
        + supplemental.get("mapping", "")
        + panels[3]
    )
    panels[-1] = (
        '<p class="note">Final genomic BAM · upstream discards excluded.</p>'
        + supplemental.get("bam", "")
        + panels[-1]
    )
    content = []
    for i in (0, 1, 3, 2, 5, 4):
        body = panels[i]
        key = ["summary", "trim", "unmapped", "mapping", "sites", "rna"][i]
        body = re.sub(
            r'(?<![-\w])(id="|href="#)', lambda m, key=key: m[1] + key + "-", body
        )
        title = report_nav.MAIN.get(key) or report_nav.SUB[key]
        heading = f'<h2 class="chapter">{title}</h2>' if i else ""
        content.append(f'<div class="panel" id="{key}">{heading}{body}</div>')
    if supplemental.get("resources"):
        content.append(
            '<div class="panel" id="resources"><h2 class="chapter">Resources</h2>'
            + supplemental["resources"]
            + "</div>"
        )
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>LITMUS · Sequencing report</title>
<style>{styles}{STYLE}</style>{report_nav.STYLE}</head><body><header><h1><svg class="mark" aria-hidden="true" viewBox="0 0 36 36"><g transform="rotate(24 18 18)"><rect x="11" y="1" width="14" height="10" rx="2" fill="#c56582"/><path fill="#9267a6" d="M11 12h14v10H11z"/><rect x="11" y="23" width="14" height="12" rx="2" fill="#4a74c1"/><path stroke="white" d="M11 5h5M11 9h3M11 15h5M11 19h3M11 26h5M11 30h3"/></g></svg><b>LITMUS</b>Sequencing report <span class="layout-kind">{layout}</span></h1>
<div class="meta">Report v{escape(version)} &nbsp; · &nbsp; {stamp}</div></header>
{report_nav.navigation(resources=bool(supplemental.get("resources")))}<main>{"".join(content)}</main>{script}{NAV}{report_nav.SCRIPT}</body></html>"""
