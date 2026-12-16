import json
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch
from django.conf import settings
from django.test import TestCase, override_settings
from . import generation, loader
from .exceptions import ModelUnavailable
from .registry import ID2LABEL, LABEL2ID, MODELS, supports_language


class RegistryTests(TestCase):
    def test_label_mapping_matches_the_notebook(self):
        self.assertEqual(LABEL2ID, {"Fake": 0, "Real": 1})
        self.assertEqual(ID2LABEL, {0: "Fake", 1: "Real"})

    def test_all_four_models_are_registered_with_notebook_checkpoints(self):
        self.assertEqual(set(MODELS), {"mbert", "xlmr_base", "distilbert", "banglabert"})
        self.assertEqual(MODELS["banglabert"]["hf"], "csebuetnlp/banglabert")
        self.assertEqual(MODELS["xlmr_base"]["hf"], "FacebookAI/xlm-roberta-base")

    def test_banglabert_is_bangla_only(self):
        self.assertTrue(supports_language("banglabert", "Bangla"))
        self.assertFalse(supports_language("banglabert", "English"))
        self.assertTrue(supports_language("xlmr_base", "English"))


class CheckpointInspectionTests(TestCase):
    def test_missing_folder_is_reported_not_hidden(self):
        with tempfile.TemporaryDirectory() as tmp:
            conf = {**settings.FAKELENS, "MODEL_DIR": Path(tmp)}
            with override_settings(FAKELENS=conf):
                info = loader.inspect_checkpoint("mbert")
                self.assertFalse(info["available"])
                self.assertEqual(loader.available_models(), [])
                with self.assertRaises(ModelUnavailable) as ctx:
                    loader.load("mbert")
                self.assertIn(tmp, str(ctx.exception))

    def test_incomplete_folder_lists_what_is_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "mbert").mkdir()
            (Path(tmp) / "mbert" / "config.json").write_text("{}")
            conf = {**settings.FAKELENS, "MODEL_DIR": Path(tmp)}
            with override_settings(FAKELENS=conf):
                info = loader.inspect_checkpoint("mbert")
                self.assertFalse(info["available"])
                self.assertTrue(any("safetensors" in m for m in info["missing"]))

    def test_sharded_checkpoint_reports_missing_weight_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            model_path = Path(tmp) / "mbert"
            model_path.mkdir()
            (model_path / "config.json").write_text("{}")
            (model_path / "tokenizer_config.json").write_text("{}")
            (model_path / "model.safetensors.index.json").write_text(json.dumps({
                "weight_map": {"weight": "model-00001.safetensors"},
            }))
            conf = {**settings.FAKELENS, "MODEL_DIR": Path(tmp)}
            with override_settings(FAKELENS=conf):
                info = loader.inspect_checkpoint("mbert")
            self.assertFalse(info["available"])
            self.assertIn("model-00001.safetensors", info["missing"])

    def test_unreadable_folder_is_reported_instead_of_raising(self):
        path = Path("unreadable-model-folder")
        with patch("ai_engine.loader.model_dir", return_value=path), \
             patch.object(Path, "is_dir", return_value=True), \
             patch.object(Path, "iterdir", side_effect=PermissionError("access denied")):
            info = loader.inspect_checkpoint("mbert")
        self.assertFalse(info["available"])
        self.assertEqual(info["path"], str(path))
        self.assertIn("access denied", info["missing"][0])

    def test_unknown_key_rejected(self):
        with self.assertRaises(ModelUnavailable):
            loader.load("not-a-model")

    def test_invalid_device_setting_returns_actionable_model_error(self):
        torch_module = Mock()
        torch_module.device.side_effect = RuntimeError("invalid device")
        with patch.object(loader, "_device", None), patch.object(loader, "_torch", return_value=torch_module):
            conf = {**settings.FAKELENS, "DEVICE": "cuda:invalid"}
            with override_settings(FAKELENS=conf):
                with self.assertRaises(ModelUnavailable) as ctx:
                    loader.get_device()
        self.assertIn("FAKELENS_DEVICE", str(ctx.exception))


class GenerationTests(TestCase):
    CONTEXT = {
        "original_text": "The ministry confirmed the policy on Tuesday.",
        "detected_language": "English",
        "predicted_label": "Fake",
        "fake_probability": 0.88,
        "real_probability": 0.12,
        "confidence": 0.88,
        "model_name": "xlmr_base",
        "explanation": {"lime": [["ministry", -0.4], ["confirmed", 0.2]], "shap": []},
    }

    def test_template_states_the_real_numbers_and_the_caveat(self):
        text = generation._template_explanation(self.CONTEXT)
        self.assertIn("Likely Fake", text)
        self.assertIn("88%", text)
        self.assertIn("not an independent fact check", text)

    def test_bangla_context_gets_a_bangla_template(self):
        text = generation._template_explanation({**self.CONTEXT, "detected_language": "Bangla"})
        self.assertIn("ভুয়া", text)

    def test_flan_failure_degrades_to_template_not_to_a_new_verdict(self):
        with patch("ai_engine.generation._flan_generate", side_effect=RuntimeError("no network")):
            with self.assertLogs("fakelens.generation", level="WARNING"):
                text, source = generation.explain_prediction(self.CONTEXT)
        self.assertEqual(source, "template")
        self.assertIn("Likely Fake", text)

    def test_english_followup_uses_flan_t5(self):
        with patch("ai_engine.generation._flan_generate", return_value="The evidence supports this answer.") as generate:
            text, source = generation.answer_followup("Why?", self.CONTEXT)
        self.assertEqual(source, "FLAN-T5")
        self.assertEqual(text, "The evidence supports this answer.")
        self.assertIn("User question: Why?", generate.call_args.args[0])

    def test_bangla_followup_uses_evidence_template(self):
        context = {**self.CONTEXT, "detected_language": "Bangla"}
        with patch("ai_engine.generation._flan_generate") as generate:
            text, source = generation.answer_followup("কেন?", context)
        self.assertEqual(source, "template")
        self.assertIn("FLAN-T5 বাংলা সমর্থন না করায়", text)
        generate.assert_not_called()

    def test_evidence_sign_convention_follows_the_predicted_class(self):
        evidence = [("ministry", -0.4), ("confirmed", 0.2)]
        self.assertEqual(generation._words_for(evidence, "Fake", True, 5), ["ministry"])
        self.assertEqual(generation._words_for(evidence, "Fake", False, 5), ["confirmed"])
        self.assertEqual(generation._words_for(evidence, "Real", True, 5), ["confirmed"])
