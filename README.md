# LITMUS

<p align="center">
  <img src="docs/figures/litmus.svg" width="400" alt="A litmus strip turns blue in a base. A DNA duplex opens into a single strand and a quantitative trace.">
</p>

Turn DNA and RNA sequencing reads from FASTQ files into an indexed genome BAM and an interactive QC report. LITMUS (**L**ibrary-aware **I**ntegrated **T**oolkit for RNA **M**odification quantification **U**sing **S**equencing) also quantifies strand-specific signals at individual sites in conversion assays.

![One workflow for conventional RNA-seq and conversion assays](docs/figures/litmus-workflow.svg)

Five examples show how the same workflow handles DNA and RNA, including both forms of UBS-seq. Choose the references, mapping order and conversion rules in one YAML file. For standard RNA-seq, use unconverted reads and stop at the genome BAM.

## Run with one command

### Linux executable

Download [litmus](https://github.com/y9c/litmus/releases/latest/download/litmus) and [SHA256SUMS](https://github.com/y9c/litmus/releases/latest/download/SHA256SUMS) into the same directory. The executable bundles Python, Snakemake and the analysis tools. It runs on x86-64 Linux with AVX2 and uses system Bash, tar, xz and shared libraries including libcurl and libdeflate. It is tested on Ubuntu 24.04. For older systems, use the SIF below. Supply your own references and annotations in [config.yaml](config.yaml).

```bash
sha256sum --ignore-missing -c SHA256SUMS
chmod +x litmus
./litmus -c config.yaml -o results -j 8 --memory-mib 8192 reads_R1.fastq.gz reads_R2.fastq.gz
```

Supply one FASTQ for single-end reads or two for paired-end reads. These replace the reads of a single library and preserve its adapter settings. Omit the FASTQ arguments to run the samples listed in YAML. Paths in YAML resolve relative to that file. Command-line paths resolve from the current directory. Use a separate output directory for each input manifest.

The first run extracts the runtime into `$XDG_CACHE_HOME/litmus` (default `~/.cache/litmus`). Subsequent runs reuse it. Choose a writable cache that allows execution.

### Apptainer

Download the [standalone SIF](https://github.com/y9c/litmus/releases/latest/download/litmus.sif), edit the [paired human CAM-seq](config.yaml) or [bacterial](config_ecoli.yaml) template and save it as `config.yaml`. With Apptainer on x86-64 Linux (AVX2), mount your data directory and run:

```bash
apptainer run -B /data litmus.sif -c config.yaml -j 4 --memory-mib 8192
```

Set `-j` to the total number of cores for the run. Add `--memory-mib N` to share a memory budget across concurrent steps. The scheduler uses estimates. Use a cgroup or Slurm for a hard limit. Omit `mapping.threads` for automatic allocation or set it to limit each mapping job. See the [CPU budget](docs/development.md#cpu-budget).

Open `report.html` offline. The overview shows input size, read retention, mapping and candidate counts. Resources lists elapsed time, CPU use and peak RSS by job. Scroll through read quality, mapping, unmapped reads, genome coverage and candidate sites, or use the section links to jump directly. Paired libraries show R1 and R2 side by side for duplication, quality spread, base composition and adapter signal.

The sequence logo weights each complete 15-mer once and requires at least 20 selected sites. A-based assays use adaptive calls and C-based assays use the q ≤ 0.05 set. The metagene curve shows calls per 100 sites above the depth threshold in at least one sample, restricted to unique coding-transcript assignments. Grey bars give the denominator. Each transcript region is scaled separately. Motif retention includes positive sites and is depth-weighted.

Rerun the same command in the same output directory after an interruption. Snakemake retries incomplete steps. To regenerate the final HTML from complete, current inputs, remove only `report.html` and rerun the command.

## Performance

[![Mapping yield, time, memory and paired mapping accuracy for the latest tested SIF](https://yech.xyz/litmus/performance.svg)](https://yech.xyz/litmus/)

The [release benchmark](https://yech.xyz/litmus/) runs five experimental libraries and one paired simulation on four cores with the archived data-v1 configurations. The figure updates after the published SIF completes all six runs. Mapping yield measures the fraction of clean reads reaching the target. The simulation tests both mates against known coordinates.

[Site precision and recall by depth and modification level](docs/figures/performance.svg) come from a separate [archived replay](docs/data/README.md#independent-chr22-replay) of 263,626 pairs from 100 genes. [Download data-v1](https://github.com/y9c/litmus/releases/download/data-v1/litmus-data-v1.tar.xz) · [Scoring](docs/development.md#release-benchmark)

### Site confidence

`report_sites/filtered.tsv` gives the observed fraction, motif and GC background, fit status, one-sided [beta-binomial P](docs/site-model.md) and BH-adjusted q per library. `filtered.q05.tsv` retains sites passing q ≤ 0.05 in at least one library. Correction covers all positions with depth >10 per library. Screened-out sites count as P = 1 and fallback fits have no q. These model-based estimates depend on background calibration.

For **high-confidence m⁶A calls**, use `report_sites/filtered.adaptive.tsv`. A-based workflows produce it automatically. The [model](docs/site-model.md) learns motif weights from other genomic blocks and selects weighted BH q ≤ 0.01. This rule can miss low-occupancy sites and can recover sites outside the discovery set. The threshold does not guarantee 99% precision. For broader discovery, use `filtered.q05.tsv`.
