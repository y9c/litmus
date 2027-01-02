from pathlib import Path

import numpy as np
import polars as pl
from scipy.stats import binomtest

from src.ubs_compat import replay


def archive(path, sample, entries, ref="genome"):
    frame = pl.DataFrame(
        entries, schema=["pos", "strand", "u", "d", "multi", "lost"], orient="row"
    )
    cols = {"ref": pl.lit("22")}
    for view in ["filtered", "unfiltered"]:
        for kind in ["uniq", "multi"]:
            for state in ["converted", "unconverted"]:
                v = pl.col("multi") if kind == "multi" else pl.col("d") - pl.col("u")
                if state == "unconverted":
                    v = pl.col("u") if kind == "uniq" else pl.lit(0)
                elif view == "unfiltered" and kind == "uniq":
                    v += pl.col("lost")
                cols[f"{state}BaseCount_{view}_{kind}"] = v
    frame.select("pos", "strand", **cols).write_ipc(path / f"{sample}.{ref}.arrow")


def test_group_and_control(tmp_path: Path):
    data = [
        (1, "+", 1, 100, 0, 0),
        (2, "+", 2, 10, 0, 0),
        (2, "-", 4, 20, 5, 0),
        (3, "+", 3, 20, 0, 20),
    ]
    archive(tmp_path, "a", data)
    archive(tmp_path, "b", [(1, "+", 0, 100, 0, 0), (2, "+", 1, 10, 0, 0)])
    archive(tmp_path, "ctrl", [(1, "+", 10, 20, 0, 0)])
    samples = {"a": {"group": "g"}, "b": {"group": "g"}, "ctrl": {"treated": False}}
    dest = tmp_path / "out"
    replay(samples, tmp_path, dest, ["genome"])
    assert (dest / "prefilter/genome.tsv").read_text() == "22\t2\t+\n"
    bg = (0.01 + 0.2 + 0.15) / 3
    np.testing.assert_allclose(
        float((dest / "background/a.genome.tsv").read_text()), bg
    )

    def row(name):
        return pl.read_csv(dest / f"filtered/{name}.genome.tsv", separator="\t").row(
            0, named=True
        )

    np.testing.assert_allclose(
        row("a")["pval"], binomtest(2, 10, bg, alternative="greater").pvalue
    )
    assert row("ctrl")["pval"] == 1 and not row("ctrl")["passed"]
    with np.testing.assert_raises(FileExistsError):
        replay(samples, tmp_path, dest, ["genome"])


def test_empty_mask_and_no_background(tmp_path):
    dest = tmp_path / "out"
    archive(tmp_path, "a", [(1, "+", 0, 30, 0, 0)])
    replay({"a": {}}, tmp_path, dest, ["genome"])
    assert pl.read_csv(dest / "filtered/a.genome.tsv", separator="\t").is_empty()
    archive(tmp_path, "a", [(1, "+", 3, 30, 0, 0)])
    with np.testing.assert_raises_regex(ValueError, "outside"):
        replay({"a": {}}, tmp_path, tmp_path / "missing", ["genome"])
    assert not (tmp_path / "missing").exists()


def test_group_union_by_reference(tmp_path):
    samples = {"a": {"group": "one"}, "b": {"group": "two"}}
    # Position 1 would qualify only if distinct groups were pooled.
    shared = [(1, "+", 2, 10, 0, 0), (2, "-", 8, 20, 0, 0)]
    for sample, pos in [("a", 3), ("b", 4)]:
        archive(tmp_path, sample, shared + [(pos, "+", 10, 20, 0, 0)], "genes")
        archive(tmp_path, sample, [(1, "+", 0, 20, 0, 0), (5, "+", 4, 20, 0, 0)])

    dest = tmp_path / "out"
    replay(samples, tmp_path, dest, ["genes", "genome"])
    assert (
        dest / "prefilter/genes.tsv"
    ).read_text() == "22\t2\t-\n22\t3\t+\n22\t4\t+\n"
    assert (dest / "prefilter/genome.tsv").read_text() == "22\t5\t+\n"
    for sample, support in [("a", [8, 10, 0]), ("b", [8, 0, 10])]:
        assert float((dest / f"background/{sample}.genes.tsv").read_text()) == 0.2
        assert float((dest / f"background/{sample}.genome.tsv").read_text()) == 0
        genes = pl.read_csv(dest / f"filtered/{sample}.genes.tsv", separator="\t")
        assert genes["u"].to_list() == support
        genome = pl.read_csv(dest / f"filtered/{sample}.genome.tsv", separator="\t")
        assert genome["passed"].to_list() == [True]
