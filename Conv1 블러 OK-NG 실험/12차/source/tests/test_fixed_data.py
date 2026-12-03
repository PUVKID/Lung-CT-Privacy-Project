"""Actual PNG fixtures: fixed counts, independent blur, lineage and recovery."""
from collections import Counter
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np
from PIL import Image
from scipy.fft import dctn, idctn

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import fixed_data as data


class InterruptedForTest(Exception):
    pass


class FixedDataTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.original = self.base / "원본"
        self.root = self.base / "11차"
        self.root.mkdir()
        rng = np.random.default_rng(2019)
        # Distinct low/high frequency detail, and unequal OK source class sizes.
        self.source_counts = {"Normal cases": 5, "Bengin cases": 3, "Malignant cases": 8}
        for folder, count in self.source_counts.items():
            target = self.original / folder
            target.mkdir(parents=True)
            for index in range(count):
                pixels = rng.integers(0, 256, (27, 35), dtype=np.uint8)
                pixels[8:19, 8:19] = (index * 31 + len(folder)) % 256
                Image.fromarray(pixels).save(target / f"source-{index}.png")
        self.before = {str(p.relative_to(self.original)): (data.file_sha256(p), p.stat().st_mtime_ns)
                       for p in self.original.rglob("*.png")}
        self.config = {"dataset_root": str(self.original), "image_size": 32,
                       "samples_per_class": 24, "seed": 42,
                       "validation_ratio": .15, "test_ratio": .15,
                       "expected_source_counts": self.source_counts.copy(),
                       "similarity_rmse_threshold": 0.}
        data._SOURCE_CACHE.clear()
        data._resized_source.cache_clear()

    def rows(self, manifest):
        return [row for split in data.SPLITS for row in manifest["splits"][split]]

    def assert_original_unchanged(self):
        after = {str(p.relative_to(self.original)): (data.file_sha256(p), p.stat().st_mtime_ns)
                 for p in self.original.rglob("*.png")}
        self.assertEqual(after, self.before)

    def read_pixels(self, path):
        with Image.open(path) as image:
            return np.asarray(image).copy()

    def test_real_fixed_files_counts_unaugmented_canonical_and_original_untouched(self):
        summary = data.prepare_source(self.config, self.root)
        self.assertEqual(summary["source_counts"], self.source_counts)
        self.assertEqual(summary["original_total"], 16)
        self.assertEqual(summary["source_inventory"], summary["records"])
        self.assertFalse(summary["patient_id_used"])
        self.assertEqual(summary["counts"], {"OK": 24, "NG": 24, "total": 48})
        for source in summary["records"]:
            copied = Path(source["copied_path"])
            self.assertEqual(copied.parent.name, data.LABELS[source["label"]])
            self.assertEqual(data.file_sha256(copied), source["byte_sha256"])
        zero = data.prepare_condition(self.config, self.root, 0)
        rows = self.rows(zero)
        self.assertEqual(len(list((self.root / "학습데이터").rglob("*.png"))), 48)
        self.assertEqual(zero["counts"], {"OK": 24, "NG": 24, "total": 48})
        self.assertTrue(zero["input_audit"]["sigma0_pixel_identity"])
        self.assertEqual(zero["input_audit"]["changed_images_vs_sigma0"], 0)
        canonical = [row for row in rows if row["canonical"]]
        self.assertEqual(len(canonical), 16)
        by_source = {row["source_id"]: row for row in summary["records"]}
        for row in canonical:
            source = by_source[row["source_id"]]
            with Image.open(source["original_path"]) as image:
                expected = np.asarray(image.convert("L").resize((32, 32), Image.Resampling.BILINEAR))
            np.testing.assert_array_equal(self.read_pixels(row["path"]), expected)
            self.assertEqual(row["unblurred_sha256"], row["byte_sha256"])
        self.assertNotEqual(Counter(row["source_class"] for row in rows)["Normal cases"],
                            Counter(row["source_class"] for row in rows)["Bengin cases"])
        for key in ("source_id", "source_group"):
            owner = {}
            for row in rows:
                self.assertEqual(owner.setdefault(row[key], row["split"]), row["split"])
        self.assertEqual(summary["split_sha256"], zero["split_sha256"])
        self.assert_original_unchanged()

    def test_each_sigma_reads_actual_sigma0_png_not_source_or_previous_blur(self):
        zero = data.prepare_condition(self.config, self.root, 0)
        with mock.patch.object(data, "sample_pixels", side_effect=AssertionError("Nonzero blur must read sigma0 PNG, not oversample again")):
            one = data.prepare_condition(self.config, self.root, 1)
            two = data.prepare_condition(self.config, self.root, 2)
        stages = [{row["id"]: row for row in self.rows(stage)} for stage in (zero, one, two)]
        self.assertEqual({stage["plan_sha256"] for stage in (zero, one, two)}, {zero["plan_sha256"]})
        noncumulative_difference = 0
        for sample_id, base_row in stages[0].items():
            first, second = stages[1][sample_id], stages[2][sample_id]
            for field in ("source_id", "source_group", "split", "canonical", "label"):
                self.assertEqual(base_row[field], first[field])
                self.assertEqual(first[field], second[field])
            raw = self.read_pixels(base_row["path"])
            # Independent mathematical reference, without calling the generation blur helper.
            k = np.arange(32, dtype=np.float64) * np.pi / 32
            transfer = np.exp(-.5 * 2. ** 2 * (k[:, None] ** 2 + k[None, :] ** 2))
            expected = np.rint(np.clip(idctn(dctn(raw / 255., type=2, norm="ortho") * transfer,
                                            type=2, norm="ortho"), 0, 1) * 255).astype(np.uint8)
            actual = self.read_pixels(second["path"])
            np.testing.assert_array_equal(actual, expected)
            cumulative_wrong = data.gaussian_blur_pixels(self.read_pixels(first["path"]), 2)
            noncumulative_difference += int(not np.array_equal(actual, cumulative_wrong))
            self.assertEqual(second["unblurred_sha256"], base_row["byte_sha256"])
        self.assertGreater(noncumulative_difference, 0)
        self.assertEqual(two["input_audit"]["changed_images_vs_sigma0"], 48)
        self.assertTrue(two["input_audit"]["base_png_used"])
        self.assertTrue(two["input_audit"]["base_png_byte_and_pixel_hashes_verified"])
        self.assertGreater(two["input_audit"]["representatives"]["OK"]["raw_to_blur_rmse_8bit"], 0)
        self.assert_original_unchanged()

    def test_stop_then_resume_preserves_completed_pngs_and_plan(self):
        data.prepare_source(self.config, self.root)

        def stop_after_nine_files():
            if len(list((self.root / "학습데이터").rglob("*.png"))) >= 9:
                raise InterruptedForTest()

        with self.assertRaises(InterruptedForTest):
            data.prepare_condition(self.config, self.root, 0, stop_check=stop_after_nine_files)
        saved = {p: (data.file_sha256(p), p.stat().st_mtime_ns)
                 for p in (self.root / "학습데이터").rglob("*.png")}
        self.assertEqual(len(saved), 9)
        self.assertFalse((self.root / "work/data/condition_sigma_000.json").exists())
        partial = json.loads((self.root / "work/data/progress_sigma_000.json").read_text())
        self.assertEqual(len(partial["rows"]), 9)
        ready = data.prepare_condition(self.config, self.root, 0)
        self.assertTrue(ready["ready"])
        for path, before in saved.items():
            self.assertEqual((data.file_sha256(path), path.stat().st_mtime_ns), before)
        self.assertFalse((self.root / "work/data/progress_sigma_000.json").exists())
        self.assertEqual(ready["manifest_sha256"], data.prepare_condition(self.config, self.root, 0)["manifest_sha256"])
        self.assert_original_unchanged()

    def test_corrupt_completed_stage_is_rejected_not_overwritten(self):
        stage = data.prepare_condition(self.config, self.root, 0)
        target = Path(self.rows(stage)[0]["path"])
        target.write_bytes(b"corrupted PNG for test")
        with self.assertRaisesRegex(ValueError, "변경"):
            data.load_condition(self.root, 0)
        with self.assertRaises(ValueError):
            data.prepare_condition(self.config, self.root, 0)
        self.assertEqual(target.read_bytes(), b"corrupted PNG for test")

    def test_unblurred_reconstruction_target_corruption_is_detected(self):
        stage = data.prepare_condition(self.config, self.root, 2)
        raw = Path(self.rows(stage)[0]["unblurred_path"])
        raw.write_bytes(b"corrupted reconstruction target")
        with self.assertRaisesRegex(ValueError, "블러0"):
            data.load_condition(self.root, 2)

    def test_corrupt_source_copy_rejected_and_originals_not_reloaded(self):
        summary = data.prepare_source(self.config, self.root)
        self.original.rename(self.base / "original-now-offline")
        stage = data.prepare_condition(self.config, self.root, 1)
        self.assertEqual(stage["total"], 48)
        data._resized_source.cache_clear()
        Path(summary["records"][0]["copied_path"]).write_bytes(b"corrupt source copy")
        # Later blur levels use the saved sigma0 corpus, never reread this copy.
        self.assertTrue(data.prepare_condition(self.config, self.root, 4)["ready"])
        with self.assertRaisesRegex(ValueError, "원본"):
            data.prepare_source(self.config, self.root)

    def test_exact_duplicates_share_group_and_never_cross_split(self):
        source = next((self.original / "Normal cases").glob("*.png"))
        shutil.copyfile(source, self.original / "Bengin cases" / "same-image.png")
        self.config["expected_source_counts"]["Bengin cases"] += 1
        stage = data.prepare_condition(self.config, self.root, 0)
        summary = data.prepare_source(self.config, self.root)
        paired_sources = [row for row in summary["records"] if row["byte_sha256"] == data.file_sha256(source)]
        self.assertEqual(len(paired_sources), 2)
        self.assertEqual(len({row["source_group"] for row in paired_sources}), 1)
        group = paired_sources[0]["source_group"]
        generated = [row for row in self.rows(stage) if row["source_group"] == group]
        self.assertEqual(len({row["split"] for row in generated}), 1)

    def test_conflicting_duplicate_labels_fail_before_source_copy(self):
        source = next((self.original / "Normal cases").glob("*.png"))
        shutil.copyfile(source, self.original / "Malignant cases" / "conflict.png")
        with self.assertRaisesRegex(ValueError, "라벨 충돌"):
            data.prepare_source(self.config, self.root)
        self.assertFalse((self.root / "work/data/source_inventory.json").exists())

    def test_orphan_png_from_interrupted_write_is_verified(self):
        data.prepare_source(self.config, self.root)
        inventory, plan = data._SOURCE_CACHE[str(self.root)]
        sample = plan["samples"][0]
        source = next(row for row in inventory["records"] if row["source_id"] == sample["source_id"])
        path = data._image_path(self.root, 0, sample)
        pixels = data.sample_pixels(source, sample, 32)
        data._save_png(path, pixels)
        before = path.stat().st_mtime_ns
        ready = data.prepare_condition(self.config, self.root, 0)
        self.assertTrue(ready["ready"])
        self.assertEqual(path.stat().st_mtime_ns, before)

    def test_corrupt_orphan_png_is_rejected(self):
        data.prepare_source(self.config, self.root)
        _, plan = data._SOURCE_CACHE[str(self.root)]
        path = data._image_path(self.root, 0, plan["samples"][0])
        path.parent.mkdir(parents=True)
        path.write_bytes(b"bad orphan")
        with self.assertRaisesRegex(ValueError, "고정 생성 계획"):
            data.prepare_condition(self.config, self.root, 0)
        self.assertEqual(path.read_bytes(), b"bad orphan")

    def test_unlisted_extra_png_and_manifest_tamper_fail(self):
        stage = data.prepare_condition(self.config, self.root, 0)
        extra = Path(stage["folder"]) / "train/OK/EXTRA.PNG"
        Image.new("L", (32, 32)).save(extra)
        with self.assertRaisesRegex(ValueError, "목록"):
            data.load_condition(self.root, 0)
        extra.unlink()
        manifest_path = self.root / "work/data/condition_sigma_000.json"
        stored = json.loads(manifest_path.read_text())
        stored["sigma"] = 99
        manifest_path.write_text(json.dumps(stored))
        with self.assertRaisesRegex(ValueError, "해시"):
            data.load_condition(self.root, 0)

    def test_report_pngs_under_stage_do_not_change_dataset_cardinality(self):
        stage = data.prepare_condition(self.config, self.root, 0)
        report = Path(stage["folder"]) / "그래프/split_trainable/정확도.png"
        report.parent.mkdir(parents=True)
        Image.new("RGB", (96, 64), "white").save(report)
        restored = data.load_condition(self.root, 0)
        self.assertEqual(restored["total"], 48)
        self.assertEqual(restored["manifest_sha256"], stage["manifest_sha256"])
        self.assertEqual(data.prepare_condition(self.config, self.root, 0)["total"], 48)
        # Graphs do not weaken the strict check within the six actual input dirs.
        extra = Path(stage["folder"]) / "test/NG/not-in-manifest.png"
        Image.new("L", (32, 32)).save(extra)
        with self.assertRaisesRegex(ValueError, "목록"):
            data.load_condition(self.root, 0)

    def test_reference_legacy_sha_alias_matches_actual_source_bytes(self):
        summary = data.prepare_source(self.config, self.root)
        reference = self.root / "work/reference/original.json"
        reference.parent.mkdir(parents=True)
        records = [{key: row[key] for key in ("relative_path", "source_class", "label", "pixel_sha256", "width", "height")}
                   | {"sha256": row["byte_sha256"]} for row in summary["records"]]
        records_sha = data.hashlib.sha256(json.dumps(records, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        reference.write_text(json.dumps({"records": records, "manifest_sha256": records_sha}))
        self.config.update(expected_reference_manifest="work/reference/original.json",
                           expected_reference_manifest_sha256=data.file_sha256(reference),
                           expected_reference_records_sha256=records_sha)
        self.assertEqual(data.prepare_source(self.config, self.root)["original_total"], 16)

    def test_zero_identity_and_large_sigma_are_well_defined(self):
        impulse = np.zeros((32, 32), dtype=np.uint8)
        impulse[16, 16] = 255
        np.testing.assert_array_equal(data.gaussian_blur_pixels(impulse, 0), impulse)
        strong = data.gaussian_blur_pixels(impulse, 256)
        self.assertEqual(strong.dtype, np.uint8)
        self.assertEqual(strong.shape, impulse.shape)
        self.assertLess(float(strong.std()), float(impulse.std()))
        constant = np.full((32, 32), 128, dtype=np.uint8)
        np.testing.assert_array_equal(data.gaussian_blur_pixels(constant, 256), constant)
        with self.assertRaises(ValueError):
            data.gaussian_blur_pixels(impulse, float("nan"))


if __name__ == "__main__":
    unittest.main()
