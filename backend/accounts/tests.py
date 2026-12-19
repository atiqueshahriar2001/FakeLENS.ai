from django.test import SimpleTestCase


class CorsPreflightTests(SimpleTestCase):
    def test_deployed_frontend_can_preflight_login(self):
        response = self.client.options(
            "/api/auth/login/",
            HTTP_ORIGIN="https://fakelens-ai.vercel.app",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS="content-type",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Access-Control-Allow-Origin"],
            "https://fakelens-ai.vercel.app",
        )
