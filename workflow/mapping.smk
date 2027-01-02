rule map_cascade:
    input:
        pipeline=PIPELINE_PATH,
        fq1=lambda wildcards: (
            TEMPDIR / f"trim/{get_lib_subdir(wildcards.sample, wildcards.rn)}/{wildcards.sample}_{wildcards.rn}_R1.fq.gz"
        ),
        fq2=lambda wildcards: (
            TEMPDIR / f"trim/{get_lib_subdir(wildcards.sample, wildcards.rn)}/{wildcards.sample}_{wildcards.rn}_R2.fq.gz"
            if is_pe(wildcards.sample, wildcards.rn)
            else []
        ),
        # Reference FASTA for each active layer (from the mapping block).
        refs=lambda wildcards: [REF_BY_LAYER[k] for k in LAYER_KEYS],
    output:
        contam=temp(TEMPDIR / "map/{libmode}/{sample}_{rn}.contam.bam") if has_layer("contamination") else [],
        genes=temp(TEMPDIR / "map/{libmode}/{sample}_{rn}.genes.bam") if has_layer("genes") else [],
        tx=temp(TEMPDIR / "map/{libmode}/{sample}_{rn}.transcript.bam") if has_layer("transcript") else [],
        genome=temp(TEMPDIR / "map/{libmode}/{sample}_{rn}.genome.bam"),
        unmap=temp(TEMPDIR / "map/{libmode}/{sample}_{rn}.final_unmap.bam"),
        summary=INTERNALDIR / "stats/map/{libmode}/{sample}_{rn}.summary",
    threads: _budget.workers(int(_mapping_cfg.get("threads", workflow.cores)), 640, 128)
    resources:
        mem_mb=lambda w, threads: _budget.reserve(threads, 640, 128)
    benchmark:
        BENCHDIR / "map_cascade_{libmode}_{sample}_{rn}.benchmark.txt"
    params:
        lanes=lambda w, threads: 2 if (
            threads == 4 and is_pe(w.sample, w.rn)
            and _pipeline_layers[0].get("scheme") == "MK"
            and _pipeline_layers[-1].get("engine") == "hisat3n"
            and all(l.get("engine") == "bwamem3" for l in _pipeline_layers[:-1])
        ) else 1,
        mismatch_args=MISMATCH_ARGS,
        min_mapping_ratio=MIN_MAPPING_RATIO,
        # Build the -r key=path bindings from the active layers.  The genome
        # hisat-3n index prefix is a directory-style prefix (not a single file)
        # so it is appended after the FASTA; the contamination hisat-3n index
        # is likewise referenced by prefix.
        ref_bindings=lambda wildcards: [
            arg for k in LAYER_KEYS for arg in ("-r", f"{k}={_layer_ref_binding(k)}")
        ],
        out_bindings=lambda wildcards, output: [
            arg for k in LAYER_KEYS for arg in ("-o", f"{k}={getattr(output, _out_attr(k))}")
        ],
        r2=lambda wildcards, input: ["-2", str(input.fq2)] if input.fq2 else [],
    shell:
        """
        set -eo pipefail
        {PATH.prismalign} -p {input.pipeline:q} \
            {params.ref_bindings:q} \
            -1 {input.fq1:q} {params.r2:q} \
            {params.out_bindings:q} \
            -u {output.unmap:q} -R {output.summary:q} \
            -t {threads} --processes {params.lanes} {params.mismatch_args:q} \
            --min-mapping-ratio {params.min_mapping_ratio}
        """


# Map each active layer's BAM to a per-run file in internal_files/bam/per_run/.
# The layer key -> output filename mapping is derived from the mapping block
# (contamination -> contamination, genes -> genes, transcript -> transcript,
# genome -> genome).  prismalign outputs unsorted BAMs, so we sort here.
rule finalize_map_bam:
    input:
        lambda wildcards: (
            TEMPDIR
            / f"map/{get_lib_subdir(wildcards.sample, wildcards.rn)}/{wildcards.sample}_{wildcards.rn}.{_bam_suffix(wildcards.reftype)}.bam"
        ),
    output:
        INTERNALDIR / "bam/per_run/{sample}_{rn}.{reftype}.bam",
    threads: _budget.workers(max(4, min(8, workflow.cores // 2)), 160, 96)
    resources:
        mem_mb=lambda w, threads: _budget.reserve(threads, 160, 96)
    params:
        memory=lambda w, threads: str(_budget.sort_mib(min(96, 384 // threads), threads)) + "M",
    priority: 4
    benchmark:
        BENCHDIR / "finalize_map_bam_{sample}_{rn}_{reftype}.benchmark.txt"
    shell:
        "{PATH.samtools} sort -@ {threads} -m {params.memory} -O BAM -o {output:q} {input:q}"


def _unmapped_units(paired):
    import re
    units = [re.escape(f"{s}_{r}") for s, runs in SAMPLE2DATA.items()
             for r in runs if is_pe(s, r) == paired]
    return "(?:" + "|".join(units) + ")" if units else "(?!)"


rule finalize_unmapped_fq:
    """Decode the interleaved paired BAM once and write both mate streams."""
    wildcard_constraints:
        unit=_unmapped_units(True),
    input:
        TEMPDIR / "map/PE/{unit}.final_unmap.bam",
    output:
        r1=INTERNALDIR / "fastq/unmapped/{unit}_R1.fq.gz",
        r2=INTERNALDIR / "fastq/unmapped/{unit}_R2.fq.gz",
    benchmark:
        BENCHDIR / "finalize_unmapped_fq_PE_{unit}.benchmark.txt"
    shell:
        "{PATH.samtools} fastq -F 0x900 -1 {output.r1:q} -2 {output.r2:q} "
        "-0 /dev/null -s /dev/null -n {input:q}"


rule finalize_unmapped_se:
    """Unpaired reads have neither mate flag and are written through -0."""
    wildcard_constraints:
        unit=_unmapped_units(False),
    input:
        TEMPDIR / "map/SE/{unit}.final_unmap.bam",
    output:
        INTERNALDIR / "fastq/unmapped/{unit}_R1.fq.gz",
    benchmark:
        BENCHDIR / "finalize_unmapped_fq_SE_{unit}.benchmark.txt"
    shell:
        "{PATH.samtools} fastq -F 0x900 -0 {output:q} -s /dev/null -n {input:q}"


rule qc_unmapped:
    input:
        INTERNALDIR / "fastq/unmapped/{sample}_{rn}_{rd}.fq.gz",
    output:
        html=INTERNALDIR / "qc/unmapped/{sample}_{rn}_{rd}/fastqc_report.html",
        text=INTERNALDIR / "qc/unmapped/{sample}_{rn}_{rd}/fastqc_data.txt",
        summary=INTERNALDIR / "qc/unmapped/{sample}_{rn}_{rd}/summary.txt",
    params:
        # falco >= 2.0 creates a subdir named after the input basename inside -o,
        # so point -o at the parent dir (falco makes the {sample}_{rn}_{rd} dir).
        lambda wildcards: INTERNALDIR / "qc/unmapped",
    benchmark:
        BENCHDIR / "qc_unmapped_{sample}_{rn}_{rd}.benchmark.txt"
    shell:
        """
        tmp=$(mktemp -d)
        trap 'rm -rf "$tmp"' EXIT
        fq="$tmp/$(basename {input:q} .gz)"
        gzip -dc {input:q} > "$fq"
        if [ -s "$fq" ]; then
            {PATH.falco} -o {params:q} "$fq"
        else
            mkdir -p "$(dirname {output.html:q})"
            touch {output:q}
        fi
        """


rule unmapped_report:
    input:
        [
            INTERNALDIR / f"qc/unmapped/{s}_{r}_{i}/fastqc_data.txt"
            for s, v in SAMPLE2DATA.items()
            for r, v2 in v.items()
            for i in ["R1", "R2"]
            if i in v2 or (i == "R2" and len(v2) == 2)
        ],
    output:
        "report_reads/unmapped.html",
    benchmark:
        BENCHDIR / "unmapped_report.benchmark.txt"
    shell:
        "{PATH.report_html} qc {output} {input}"
