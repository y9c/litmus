"""Run the bundled workflow with an optional single FASTQ library."""

import argparse
import os
import re
import shlex
import sys
import tempfile
from pathlib import Path

import yaml


def prepare(args):
    config = Path(args.config).resolve(strict=True)
    cfg = yaml.safe_load(config.read_text())
    if not isinstance(cfg, dict):
        raise TypeError("Expected a YAML mapping")
    if len(args.fastq) > 2:
        raise ValueError("Supply one FASTQ or a pair")
    samples = (
        cfg.get("samples")
        or cfg.get("samples_" + str(cfg.get("batch", "litmus_run")))
        or {}
    )
    if args.fastq:
        if len(samples) > 1:
            raise ValueError("For multiple samples, supply the YAML alone")
        existing = next(iter(samples), None)
        name = args.sample or (str(existing) if existing is not None else "sample")
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
            raise ValueError(
                "Use letters, digits, underscores and hyphens in the sample name"
            )
        reads = [Path(f).resolve(strict=True) for f in args.fastq]
        if not all(f.is_file() for f in reads) or len(set(reads)) != len(reads):
            raise ValueError("Expected distinct FASTQ files")
        meta = dict(samples.get(existing, {}))
        if len(meta.get("data", [])) > 1:
            raise ValueError("For multiple runs, supply the YAML alone")
        meta["data"] = [{f"R{i}": str(f) for i, f in enumerate(reads, 1)}]
        samples = {name: meta}
    elif args.sample or not samples:
        raise ValueError("Supply FASTQ input with --sample or define samples in YAML")
    cfg["samples"] = samples

    def absolute(value):
        if isinstance(value, list):
            return [absolute(item) for item in value]
        if not value:
            return value
        return str((config.parent / Path(value).expanduser()).resolve())

    for sample in samples.values():
        for run in sample["data"]:
            for key in run:
                run[key] = absolute(run[key])
    refs = cfg.get("reference", [])
    for ref in refs.values() if isinstance(refs, dict) else refs:
        if isinstance(ref, dict):
            for field in ("fa", "gtf", "hisat3n", "bwamem3", "index"):
                if field in ref:
                    ref[field] = absolute(ref[field])
    cfg.pop("container", None)
    return cfg


def matches_legacy_manifest(text, cfg, home):
    """Reconstruct the 0.8.0 manifest, including its old digest-specific commands."""
    previous = yaml.safe_load(text)
    paths = previous.get("path") if isinstance(previous, dict) else None
    if not isinstance(paths, dict):
        return False
    defaults = yaml.safe_load((home / "default.yaml").read_text())["path"]
    expected = dict(cfg.get("path", {}))
    runtime = None
    for key, value in defaults.items():
        if key in expected or "/pipeline/src/" not in value:
            continue
        if runtime is None:
            cmd = paths.get(key)
            words = shlex.split(cmd) if isinstance(cmd, str) else []
            if len(words) != 2 or not re.fullmatch(
                r"/.*/litmus/[0-9a-f]{64}/bin/python3", words[0]
            ):
                return False
            runtime = Path(words[0]).parents[1]
            # Legacy run.py resolved __file__, but kept sys.executable as invoked.
            source = runtime.resolve() / "pipeline/src"
        expected[key] = shlex.join(
            [
                str(runtime / "bin/python3"),
                str(source / Path(value).name),
            ]
        )
    return runtime is not None and text == yaml.safe_dump(
        {**cfg, "path": expected}, sort_keys=False
    )


def main():
    p = argparse.ArgumentParser(prog="litmus", description=__doc__)
    p.add_argument("-c", "--config", required=True, help="Library and reference YAML")
    p.add_argument("-o", "--outdir", default=".", help="Results directory")
    p.add_argument("-j", "--cores", "--jobs", type=int, help="Total CPU budget")
    p.add_argument(
        "--memory-mib", type=int, help="Total scheduling budget in MiB (minimum 2048)"
    )
    p.add_argument("--sample", help="Name for the supplied reads")
    p.add_argument("fastq", nargs="*", metavar="FASTQ")
    args = p.parse_intermixed_args()
    if args.memory_mib is not None and args.memory_mib < 2048:
        p.error("Specify at least 2048 MiB")
    if args.cores is not None and args.cores < 1:
        p.error("Core count must be positive")
    home = Path(__file__).resolve().parent
    try:
        cfg = prepare(args)
        out = Path(args.outdir).resolve()
        out.mkdir(parents=True, exist_ok=True)
        target = out / "litmus.inputs.yaml"
        if target == Path(args.config).resolve():
            p.error("Choose an output directory separate from the input manifest")
        manifest = yaml.safe_dump(cfg, sort_keys=False)
        with tempfile.TemporaryDirectory(dir=out) as staging:
            tmp = Path(staging) / target.name
            tmp.write_text(manifest)
            try:
                os.link(tmp, target)
            except FileExistsError:
                conflict = (
                    "Output directory already contains a different input manifest"
                )
                if target.is_symlink() or not target.is_file():
                    p.error(conflict)
                previous = target.read_text()
                if previous != manifest:
                    if not matches_legacy_manifest(previous, cfg, home):
                        p.error(conflict)
                    os.replace(tmp, target)
    except (ValueError, KeyError, TypeError, OSError, yaml.YAMLError) as exc:
        p.error(str(exc))
    os.chdir(out)
    os.environ.update(PIPELINE_HOME=str(home), LITMUS_PYTHON=sys.executable)
    command = ["bash", str(home / "entrypoint"), "-c", target.name]
    if args.cores:
        command.extend(["-j", str(args.cores)])
    if args.memory_mib:
        command.extend(["--memory-mib", str(args.memory_mib)])
    os.execv("/bin/bash", command)


if __name__ == "__main__":
    main()
