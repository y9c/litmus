"""Check the single-library interface without starting the workflow."""

import unittest
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory

from run import prepare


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
