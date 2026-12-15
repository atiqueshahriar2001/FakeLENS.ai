<<<<<<< HEAD
=======
"""Tests for compact checkpoints. The pure-logic tests need nothing; the round-trip test needs torch,
transformers and safetensors (it builds a tiny random BERT, so no download is needed)."""
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
import json
import tempfile
import unittest
from pathlib import Path
<<<<<<< HEAD
from ai_engine import compact_ckpt as cc

=======

from ai_engine import compact_ckpt as cc


>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class PureLogic(unittest.TestCase):
    def test_shards_respect_limit_and_keep_order(self):
        sizes = {f"t{i}": 10 for i in range(10)}
        shards = cc.plan_shards(sizes, 35)
        self.assertEqual([len(s) for s in shards], [3, 3, 3, 1])
        self.assertEqual([n for s in shards for n in s], list(sizes))

    def test_oversized_tensor_gets_own_shard(self):
        shards = cc.plan_shards({"a": 5, "big": 100, "b": 5}, 40)
        self.assertEqual(shards, [["a"], ["big"], ["b"]])

    def test_trained_name_rule_matches_notebook(self):
        self.assertFalse(cc.is_trained_name("roberta.embeddings.word_embeddings.weight", 6))
        self.assertFalse(cc.is_trained_name("roberta.encoder.layer.5.attention.self.query.weight", 6))
        self.assertTrue(cc.is_trained_name("roberta.encoder.layer.6.attention.self.query.weight", 6))
        self.assertTrue(cc.is_trained_name("classifier.out_proj.bias", 6))
        self.assertTrue(cc.is_trained_name("bert.pooler.dense.weight", 6))
        self.assertTrue(cc.is_trained_name("distilbert.transformer.layer.3.ffn.lin1.weight", 3))

    def test_folder_checks(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            self.assertFalse(cc.is_loadable(p))
            (p / "config.json").write_text("{}")
<<<<<<< HEAD
            self.assertFalse(cc.is_loadable(p))
            (p / "model.safetensors").write_bytes(b"x")
            self.assertTrue(cc.is_loadable(p))
=======
            self.assertFalse(cc.is_loadable(p))                      # no weights
            (p / "model.safetensors").write_bytes(b"x")
            self.assertTrue(cc.is_loadable(p))                       # old full checkpoint still accepted
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
            (p / "model.safetensors").unlink()
            shard = p / "delta-00001-of-00001.safetensors"
            shard.write_bytes(b"abc")
            man = {"format": cc.FORMAT, "base_model": "x/y", "weight_map": {"w": shard.name},
                   "files": {shard.name: {"sha256": cc.sha256_file(shard), "bytes": 3}}}
            (p / cc.MANIFEST).write_text(json.dumps(man))
            self.assertTrue(cc.is_compact(p) and cc.is_loadable(p))
            cc.check_files(p)
<<<<<<< HEAD
            shard.write_bytes(b"abd")
            with self.assertRaises(ValueError):
                cc.check_files(p)
            shard.write_bytes(b"ab")
=======
            shard.write_bytes(b"abd")                                # same size, different content
            with self.assertRaises(ValueError):
                cc.check_files(p)
            shard.write_bytes(b"ab")                                 # truncated copy
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
            with self.assertRaises(ValueError):
                cc.check_files(p)
            shard.unlink()
            self.assertFalse(cc.is_loadable(p))

<<<<<<< HEAD
try:
    import torch, transformers, safetensors
=======

try:
    import torch, transformers, safetensors  # noqa: F401
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    HAVE_ML = True
except ImportError:
    HAVE_ML = False

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
@unittest.skipUnless(HAVE_ML, "torch/transformers/safetensors not installed")
class RoundTrip(unittest.TestCase):
    def test_compact_equals_full(self):
        from transformers import BertConfig, BertForSequenceClassification
        torch.manual_seed(0)
        cfg = BertConfig(vocab_size=50, hidden_size=32, num_hidden_layers=4, num_attention_heads=2,
                         intermediate_size=64, num_labels=2)
        with tempfile.TemporaryDirectory() as d:
            base_dir, full_dir, compact_dir = (Path(d) / n for n in ("base", "full", "compact"))
            base = BertForSequenceClassification(cfg)
            base.save_pretrained(base_dir)

            model = BertForSequenceClassification.from_pretrained(base_dir)
<<<<<<< HEAD
            for n, p in model.named_parameters():
                p.requires_grad = cc.is_trained_name(n, 2)
            with torch.no_grad():
=======
            for n, p in model.named_parameters():                    # freeze like the notebook (freeze=2)
                p.requires_grad = cc.is_trained_name(n, 2)
            with torch.no_grad():                                    # "train": change only trainable weights
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
                for p in model.parameters():
                    if p.requires_grad:
                        p.add_(0.05 * torch.randn_like(p))
            model.save_pretrained(full_dir)
            cc.save_compact(model, None, compact_dir, str(base_dir), shard_mb=0.01)

            man = cc.read_manifest(compact_dir)
<<<<<<< HEAD
            self.assertGreater(len(set(man["weight_map"].values())), 1)
=======
            self.assertGreater(len(set(man["weight_map"].values())), 1)          # really sharded
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
            self.assertNotIn("bert.embeddings.word_embeddings.weight", man["weight_map"])
            loaded = cc.load_classifier(compact_dir, base=str(base_dir))
            x = torch.randint(0, 50, (3, 9))
            with torch.no_grad():
                a = model(input_ids=x).logits
                b = loaded(input_ids=x).logits
            self.assertTrue(torch.allclose(a, b, atol=2e-2), (a - b).abs().max())

<<<<<<< HEAD
=======
            # re-saving into the same folder must not leave stale shards behind
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
            cc.save_compact(model, None, compact_dir, str(base_dir), shard_mb=1)
            self.assertEqual(len(list(compact_dir.glob("delta-*.safetensors"))), 1)


if __name__ == "__main__":
    unittest.main()
