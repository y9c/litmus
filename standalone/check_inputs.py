"""Check the single-library interface without starting the workflow."""

import os
import shlex
import shutil
import subprocess
import sys
import unittest
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from run import prepare

ROOT = Path(__file__).resolve().parents[1]


class TestInputs(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.cfg = self.root / "config.yaml"
        self.cfg.write_text(
            "samples: {a: {adapter: ECLIP10, data: [{R1: x, R2: y}]}}\n"
            "reference: [{key: genome, fa: g.fa}]\n"
        )
        self.reads = [self.root / x for x in ("first.fq", "second.fq")]
        for f in self.reads:
            f.touch()

    def config(self, *reads):
        return prepare(Namespace(config=self.cfg, fastq=reads, sample=None))

    def launch(self, digest, *reads):
        home = self.root / "cache with spaces" / "litmus" / (digest * 64) / "pipeline"
        home.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / "standalone/run.py", home)
        shutil.copy(ROOT / "default.yaml", home)
        shutil.copy(ROOT / "docker/entrypoint", home)
        stub = home / "snakemake"
        stub.write_text("#!/bin/sh\nexit 0\n")
        stub.chmod(0o755)
        return subprocess.run(
            [
                sys.executable,
                home / "run.py",
                "-j",
                "1",
                "-c",
                self.cfg,
                "-o",
                self.root,
                *reads,
            ],
            check=False,
            capture_output=True,
            text=True,
            env=dict(os.environ, PATH=str(home) + os.pathsep + os.environ["PATH"]),
        )

    def test_cache_move(self):
        (self.root / "g.fa").touch()
        with self.cfg.open("a") as f:
            f.write("path: {report_html: '/custom/python /custom/report.py'}\n")
        target = self.root / "litmus.inputs.yaml"
        first = self.launch("a", *self.reads)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertNotIn("Accessibility Warning", first.stdout)
        self.assertEqual(yaml.safe_load(target.read_text()), self.config(*self.reads))
        inode = target.stat().st_ino
        self.assertEqual(self.launch("b", *self.reads).returncode, 0)
        self.assertEqual(target.stat().st_ino, inode)
        self.assertEqual(self.launch("b", self.reads[0]).returncode, 2)
        with self.cfg.open("a") as f:
            f.write("min_len: 37\n")
        self.assertEqual(self.launch("b", *self.reads).returncode, 2)
        self.assertEqual(target.stat().st_ino, inode)

    def test_legacy_cache(self):
        cfg = self.config(self.reads[0])
        cache = self.root / "old cache"
        cache.symlink_to(self.root, target_is_directory=True)
        runtime = cache / "litmus" / ("a" * 64)
        paths = {}
        for key, value in yaml.safe_load((ROOT / "default.yaml").read_text())[
            "path"
        ].items():
            if "/pipeline/src/" in value:
                paths[key] = shlex.join(
                    [
                        str(runtime / "bin/python3"),
                        str(runtime.resolve() / "pipeline/src" / Path(value).name),
                    ]
                )
        target = self.root / "litmus.inputs.yaml"
        old = yaml.safe_dump({**cfg, "path": paths}, sort_keys=False)
        altered = old.replace("filter_sites.py", "custom.py")
        target.write_text(altered)
        self.assertEqual(self.launch("b", self.reads[0]).returncode, 2)
        self.assertEqual(target.read_text(), altered)
        target.write_text(old)
        self.assertEqual(self.launch("b", *self.reads).returncode, 2)
        self.assertEqual(target.read_text(), old)
        resumed = self.launch("b", self.reads[0])
        self.assertEqual(resumed.returncode, 0, resumed.stderr)
        self.assertIn(str(self.root / "g.fa"), resumed.stdout)
        self.assertNotIn("python3 ", resumed.stdout)
        self.assertEqual(yaml.safe_load(target.read_text()), cfg)

    def test_yaml(self):
        cfg = self.config()
        self.assertEqual(cfg["reference"][0]["fa"], str(self.root / "g.fa"))
        self.assertEqual(cfg["samples"]["a"]["data"][0]["R2"], str(self.root / "y"))

    def test_single(self):
        sample = self.config(self.reads[0])["samples"]["a"]
        self.assertEqual(sample["data"], [{"R1": str(self.reads[0])}])
        self.assertEqual(sample["adapter"], "ECLIP10")

    def test_pair(self):
        run = self.config(*self.reads)["samples"]["a"]["data"][0]
        self.assertEqual([run["R1"], run["R2"]], list(map(str, self.reads)))

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            self.config(self.reads[0], self.reads[0])

    def test_multiple(self):
        self.cfg.write_text("samples: {a: {}, b: {}}")
        with self.assertRaises(ValueError):
            self.config(*self.reads)


if __name__ == "__main__":
    unittest.main()
