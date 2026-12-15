<<<<<<< HEAD
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import override_settings
from django.urls import reverse
from rest_framework.test import APITestCase
from ai_engine.exceptions import ModelUnavailable
from chatbot.models import Conversation, Message
=======
"""
Tests that do not need the trained weights.

Inference is patched where a prediction is required, so the routing,
permissions and persistence logic can be checked on any machine. Anything
that would need a real forward pass is marked and skipped instead of being
faked into a pass.
"""
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from ai_engine.exceptions import ModelUnavailable
from chatbot.models import Conversation, Message

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from .language import bangla_ratio, detect_language
from .models import DetectionResult
from .preprocessing import build_content, truncate_for_xai
from .selection import select_model

User = get_user_model()

BANGLA = "ঢাকায় আজ একটি বড় সংবাদ সম্মেলন অনুষ্ঠিত হয়েছে এবং সেখানে অনেক সাংবাদিক উপস্থিত ছিলেন।"
ENGLISH = (
    "The ministry confirmed on Tuesday that the new policy will take effect next month, "
    "following a review by the parliamentary committee and consultation with local officials."
)

FAKE_PREDICTION = {
    "predicted_label": "Fake",
    "fake_probability": 0.91,
    "real_probability": 0.09,
    "confidence": 0.91,
    "model_name": "xlmr_base",
    "model_label": "XLM-RoBERTa base",
    "processing_time": 0.12,
}

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class LanguageDetectionTests(APITestCase):
    def test_scripts_are_separated(self):
        self.assertEqual(detect_language(BANGLA), "Bangla")
        self.assertEqual(detect_language(ENGLISH), "English")

    def test_mixed_and_empty(self):
        self.assertEqual(detect_language("ঢাকা Dhaka ঢাকা Dhaka শহর city"), "Mixed")
        self.assertEqual(detect_language(""), "Unknown")
        self.assertEqual(detect_language("12345 !!! ???"), "Unknown")

    def test_bangla_marks_do_not_inflate_the_bengali_letter_ratio(self):
        text = "ঢাকায় today"
        ratio = bangla_ratio(text)
        self.assertGreaterEqual(ratio, 0.0)
        self.assertLessEqual(ratio, 1.0)
        self.assertEqual(detect_language(text), "Mixed")

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class PreprocessingTests(APITestCase):
    def test_build_content_matches_notebook_format(self):
        self.assertEqual(build_content("Title", "Body"), "Title | Body")
        self.assertEqual(build_content("", "Body"), "Body")
        self.assertEqual(build_content("Title", ""), "Title")

    def test_xai_truncation_caps_words(self):
        text = " ".join(str(i) for i in range(400))
        self.assertEqual(len(truncate_for_xai(text).split()), 120)

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class SelectionTests(APITestCase):
    def test_bangla_prefers_banglabert(self):
        with patch("detection.selection.loader.available_models",
                   return_value=["banglabert", "xlmr_base", "mbert", "distilbert"]):
            key, _ = select_model("Bangla")
            self.assertEqual(key, "banglabert")

    def test_english_prefers_xlmr(self):
        with patch("detection.selection.loader.available_models",
                   return_value=["banglabert", "xlmr_base", "mbert", "distilbert"]):
            key, _ = select_model("English")
            self.assertEqual(key, "xlmr_base")

    def test_mixed_never_uses_bangla_only_model(self):
        with patch("detection.selection.loader.available_models",
                   return_value=["banglabert", "mbert"]):
            key, _ = select_model("Mixed")
            self.assertEqual(key, "mbert")

    def test_bangla_only_model_refused_for_english(self):
        with patch("detection.selection.loader.available_models",
                   return_value=["banglabert", "xlmr_base"]):
            with self.assertRaises(ModelUnavailable):
                select_model("English", requested="banglabert")

    def test_no_checkpoints_raises_with_path(self):
        with patch("detection.selection.loader.available_models", return_value=[]):
            with self.assertRaises(ModelUnavailable) as ctx:
                select_model("English")
            self.assertIn("checkpoint", str(ctx.exception).lower())
            self.assertIn("available", str(ctx.exception).lower())

    def test_falls_back_when_preferred_missing(self):
        with patch("detection.selection.loader.available_models", return_value=["distilbert"]):
            key, reason = select_model("Bangla")
            self.assertEqual(key, "distilbert")
            self.assertIn("fallback", reason)

<<<<<<< HEAD
@override_settings(SECURE_SSL_REDIRECT=False)
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class AuthTests(APITestCase):
    def test_register_then_profile(self):
        response = self.client.post(reverse("auth-register"), {
            "username": "aisha", "email": "aisha@example.com",
            "password": "Str0ngPassphrase!", "password2": "Str0ngPassphrase!",
        }, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        token = response.data["token"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        profile = self.client.get(reverse("auth-profile"))
        self.assertEqual(profile.data["username"], "aisha")

    def test_password_mismatch_rejected(self):
        response = self.client.post(reverse("auth-register"), {
            "username": "bob", "email": "bob@example.com",
            "password": "Str0ngPassphrase!", "password2": "Different!",
        }, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("password2", response.data)

    def test_weak_password_rejected(self):
        response = self.client.post(reverse("auth-register"), {
            "username": "carl", "email": "carl@example.com",
            "password": "12345678", "password2": "12345678",
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_login_failure_does_not_reveal_user_existence(self):
        User.objects.create_user("dina", "dina@example.com", "Str0ngPassphrase!")
        known = self.client.post(reverse("auth-login"),
                                 {"username": "dina", "password": "wrong"}, format="json")
        unknown = self.client.post(reverse("auth-login"),
                                   {"username": "nobody", "password": "wrong"}, format="json")
        self.assertEqual(known.status_code, unknown.status_code)
        self.assertEqual(str(known.data), str(unknown.data))

    def test_logout_invalidates_token(self):
        User.objects.create_user("erin", "erin@example.com", "Str0ngPassphrase!")
        login = self.client.post(reverse("auth-login"),
                                 {"username": "erin", "password": "Str0ngPassphrase!"}, format="json")
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {login.data['token']}")
        self.assertEqual(self.client.post(reverse("auth-logout")).status_code, 200)
        self.assertEqual(self.client.get(reverse("auth-profile")).status_code, 401)

    def test_anonymous_cannot_reach_the_api(self):
        self.assertEqual(self.client.get(reverse("conversation-list")).status_code, 401)
        self.assertEqual(self.client.get(reverse("detection-history")).status_code, 401)

<<<<<<< HEAD
@override_settings(SECURE_SSL_REDIRECT=False)
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class AuthenticatedTestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("owner", "owner@example.com", "Str0ngPassphrase!")
        self.other = User.objects.create_user("intruder", "intruder@example.com", "Str0ngPassphrase!")
        self.client.force_authenticate(self.user)

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class ConversationTests(AuthenticatedTestCase):
    def test_crud_cycle(self):
        created = self.client.post(reverse("conversation-list"), {"title": "First"}, format="json")
        self.assertEqual(created.status_code, 201)
        cid = created.data["id"]
<<<<<<< HEAD
        renamed = self.client.patch(reverse("conversation-detail", args=[cid]),
                                    {"title": "Renamed"}, format="json")
        self.assertEqual(renamed.data["title"], "Renamed")
=======

        renamed = self.client.patch(reverse("conversation-detail", args=[cid]),
                                    {"title": "Renamed"}, format="json")
        self.assertEqual(renamed.data["title"], "Renamed")

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        self.assertEqual(self.client.delete(reverse("conversation-detail", args=[cid])).status_code, 204)
        self.assertFalse(Conversation.objects.filter(pk=cid).exists())

    def test_users_cannot_see_or_touch_each_others_threads(self):
        theirs = Conversation.objects.create(user=self.other, title="Private")
        self.assertEqual(self.client.get(reverse("conversation-detail", args=[theirs.pk])).status_code, 404)
        self.assertEqual(self.client.patch(reverse("conversation-detail", args=[theirs.pk]),
                                           {"title": "hijacked"}, format="json").status_code, 404)
        self.assertEqual(self.client.delete(reverse("conversation-detail", args=[theirs.pk])).status_code, 404)
        self.assertEqual(len(self.client.get(reverse("conversation-list")).data["results"]), 0)

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class ChatPipelineTests(AuthenticatedTestCase):
    def setUp(self):
        super().setUp()
        self.conversation = Conversation.objects.create(user=self.user, title="New analysis")
        self.url = reverse("conversation-messages", args=[self.conversation.pk])

    @patch("chatbot.orchestration.generation.explain_prediction", return_value=("FLAN explanation", "FLAN-T5"))
    @patch("chatbot.orchestration.explain_result")
    @patch("chatbot.orchestration.select_model", return_value=("xlmr_base", "test"))
    @patch("chatbot.orchestration.inference.classify", return_value=FAKE_PREDICTION)
    def test_long_message_is_classified(self, mock_classify, _select, _explain, _generate):
        response = self.client.post(self.url, {"content": ENGLISH}, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data["meta"]["route"], "analysis")
<<<<<<< HEAD
        result = response.data["assistant_message"]["detection_result"]
=======

        result = response.data["assistant_message"]["detection_result"]
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        self.assertEqual(result["predicted_label"], "Fake")
        self.assertAlmostEqual(result["fake_probability"], 0.91)
        self.assertEqual(result["detected_language"], "English")
        mock_classify.assert_called_once()

    @patch("chatbot.orchestration.inference.classify")
    def test_short_message_without_prior_analysis_asks_for_an_article(self, mock_classify):
        response = self.client.post(self.url, {"content": "hello"}, format="json")
        self.assertEqual(response.data["meta"]["route"], "prompt_for_article")
        mock_classify.assert_not_called()
        self.assertIsNone(response.data["assistant_message"]["detection_result"])

    @patch("chatbot.orchestration.generation.answer_followup", return_value=("Because…", "template"))
    @patch("chatbot.orchestration.generation.explain_prediction", return_value=("FLAN explanation", "FLAN-T5"))
    @patch("chatbot.orchestration.explain_result")
    @patch("chatbot.orchestration.select_model", return_value=("xlmr_base", "test"))
    @patch("chatbot.orchestration.inference.classify", return_value=FAKE_PREDICTION)
    def test_followup_reuses_the_stored_result(self, _classify, _select, _explain, _generate, mock_followup):
        self.client.post(self.url, {"content": ENGLISH}, format="json")
        response = self.client.post(self.url, {"content": "Why?"}, format="json")
        self.assertEqual(response.data["meta"]["route"], "followup")
        mock_followup.assert_called_once()
        self.assertEqual(DetectionResult.objects.count(), 1)

    @patch("chatbot.orchestration.inference.classify",
           side_effect=ModelUnavailable("checkpoint missing", model_key="xlmr_base",
                                        path="/models/xlmr_base"))
    @patch("chatbot.orchestration.select_model", return_value=("xlmr_base", "test"))
    def test_missing_checkpoint_returns_503_and_leaves_no_reply(self, _select, _classify):
        with self.assertLogs("fakelens.api", level="WARNING"), self.assertLogs(
            "django.request", level="ERROR"
        ):
            response = self.client.post(self.url, {"content": ENGLISH}, format="json")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data["error_code"], "model_unavailable")
        self.assertEqual(response.data["missing_dependency"]["searched_path"], "/models/xlmr_base")
<<<<<<< HEAD
=======
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        self.assertEqual(DetectionResult.objects.count(), 0)
        self.assertEqual(Message.objects.count(), 0)
        self.assertEqual(self.conversation.title, "New analysis")

    @patch("chatbot.orchestration.generation.explain_prediction",
           return_value=("Prediction summary", "template"))
    @patch("chatbot.orchestration.explain_result", side_effect=RuntimeError("xai failed"))
    @patch("chatbot.orchestration.select_model", return_value=("xlmr_base", "test"))
    @patch("chatbot.orchestration.inference.classify", return_value=FAKE_PREDICTION)
    def test_explanation_error_keeps_prediction_and_uses_fallback(self, _classify, _select,
                                                                  _explain, _generate):
        with self.assertLogs("fakelens.chat", level="WARNING"):
            response = self.client.post(self.url, {"content": ENGLISH}, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(DetectionResult.objects.count(), 1)
        self.assertEqual(Message.objects.count(), 2)
        self.assertEqual(response.data["assistant_message"]["content"], "Prediction summary")
        self.assertIsNotNone(response.data["assistant_message"]["detection_result"])

    def test_empty_message_rejected(self):
        self.assertEqual(self.client.post(self.url, {"content": "   "}, format="json").status_code, 400)

    def test_cannot_post_into_another_users_conversation(self):
        theirs = Conversation.objects.create(user=self.other)
        url = reverse("conversation-messages", args=[theirs.pk])
        self.assertEqual(self.client.post(url, {"content": ENGLISH}, format="json").status_code, 404)

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class HistoryAndAnalyticsTests(AuthenticatedTestCase):
    def _result(self, user, label="Fake", language="English", model="xlmr_base", confidence=0.9):
        return DetectionResult.objects.create(
            user=user, original_text="x" * 50, predicted_label=label,
            fake_probability=confidence if label == "Fake" else 1 - confidence,
            real_probability=1 - confidence if label == "Fake" else confidence,
            confidence=confidence, model_name=model,
            detected_language=language, processing_time=0.1,
        )

    def test_history_is_scoped_to_the_owner(self):
        self._result(self.user)
        self._result(self.other)
        response = self.client.get(reverse("detection-history"))
        self.assertEqual(len(response.data["results"]), 1)

    def test_history_label_filter(self):
        self._result(self.user, label="Fake")
        self._result(self.user, label="Real")
        response = self.client.get(reverse("detection-history"), {"label": "Real"})
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["predicted_label"], "Real")

    def test_result_detail_denies_other_users(self):
        theirs = self._result(self.other)
        self.assertEqual(
            self.client.get(reverse("detection-result", args=[theirs.pk])).status_code, 404
        )

    def test_analytics_counts_only_own_results(self):
        self._result(self.user, label="Fake")
        self._result(self.user, label="Real", language="Bangla", model="banglabert")
        self._result(self.other, label="Fake")
<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        data = self.client.get(reverse("analytics-overview")).data
        self.assertEqual(data["total_analyses"], 2)
        self.assertEqual(data["fake_count"], 1)
        self.assertEqual(data["real_count"], 1)
        self.assertEqual(data["by_language"], {"English": 1, "Bangla": 1})
        self.assertIn("banglabert", data["by_model"])

    def test_explanation_endpoint_reports_absence_honestly(self):
        result = self._result(self.user)
        data = self.client.get(reverse("explanation-detail", args=[result.pk])).data
        self.assertEqual(data["lime"], [])
        self.assertEqual(data["shap"], [])
        self.assertIn("xai", data["notes"])
