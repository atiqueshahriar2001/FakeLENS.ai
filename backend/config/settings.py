<<<<<<< HEAD
from pathlib import Path
import os
import sys
import dj_database_url
BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT_DIR / ".env")
except ImportError:
    pass

_is_collectstatic = Path(sys.argv[0]).name == "manage.py" and len(sys.argv) > 1 and sys.argv[1] == "collectstatic"
=======
"""
Django settings for FakeLENS.ai.

Everything environment-specific comes from the repository root .env
(see the root .env.example).
Secrets are never hardcoded and never reach the frontend.
"""
from pathlib import Path
import os
import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent


try:  
    from dotenv import load_dotenv
    load_dotenv(ROOT_DIR / ".env")
except ImportError:  
    pass

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17

def env(key, default=None):
    value = os.environ.get(key)
    return default if value is None or value == "" else value

<<<<<<< HEAD
def require_env(key):
    value = env(key)
    if value is None:
        raise RuntimeError(f"Missing required environment variable: {key}.")
    return value

def env_bool(key, default=None):
    raw = env(key)
    if raw is None:
        if default is None:
            raise RuntimeError(f"Missing required environment variable: {key}.")
        return default
    normalized = str(raw).strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise RuntimeError(f"Invalid boolean value for environment variable {key}.")

def env_int(key, default=None):
    raw = env(key)
    if raw is None:
        if default is None:
            raise RuntimeError(f"Missing required environment variable: {key}.")
        return default
    try:
        return int(raw)
    except (TypeError, ValueError) as exc:
        raise RuntimeError(f"Invalid integer value for environment variable {key}.") from exc
=======

def env_bool(key, default=False):
    return str(env(key, default)).strip().lower() in {"1", "true", "yes", "on"}


def env_int(key, default):
    try:
        return int(env(key, default))
    except (TypeError, ValueError):
        return default

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17

def env_list(key, default=""):
    return [item.strip() for item in str(env(key, default)).split(",") if item.strip()]

<<<<<<< HEAD
DEBUG = env_bool("DJANGO_DEBUG", False)
SECRET_KEY = env("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if _is_collectstatic:
        SECRET_KEY = os.urandom(32).hex()
    else:
        raise RuntimeError(
            "DJANGO_SECRET_KEY must be set in the environment or root .env. "
            "Generate one with: python -c \"from django.core.management.utils "
            "import get_random_secret_key as k; print(k())\""
        )

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "")
if not ALLOWED_HOSTS and not _is_collectstatic:
    raise RuntimeError("DJANGO_ALLOWED_HOSTS must be set in the environment or root .env.")
=======


DEBUG = env_bool("DJANGO_DEBUG", True)

SECRET_KEY = env("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if not DEBUG:
        raise RuntimeError(
            "DJANGO_SECRET_KEY must be set when DJANGO_DEBUG=False. "
            "Generate one with: python -c \"from django.core.management.utils "
            "import get_random_secret_key as k; print(k())\""
        )
    SECRET_KEY = "django-insecure-development-key-do-not-use-in-production"

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "rest_framework",
    "rest_framework.authtoken",
    "corsheaders",

    "accounts",
    "chatbot",
    "detection",
    "explainability",
    "ai_engine",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


_database_url = env("DATABASE_URL")
<<<<<<< HEAD
_db_conn_max_age = env_int("DB_CONN_MAX_AGE", 60)
_db_sslmode = env("DB_SSLMODE", "prefer")
_use_database_url = bool(_database_url) and _database_url != "custom_URL"

if _is_collectstatic and not _use_database_url and not all(env(k) for k in ("DB_NAME", "DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT")):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.dummy",
        }
    }
elif _use_database_url:
    try:
        _db_config = dj_database_url.parse(
            _database_url,
            conn_max_age=_db_conn_max_age,
            conn_health_checks=True,
            ssl_require=_db_sslmode.lower() in {"require", "verify-ca", "verify-full"},
        )
    except Exception as exc:
        raise RuntimeError("Invalid DATABASE_URL configuration.") from exc
    if not _db_config.get("ENGINE"):
        raise RuntimeError("Invalid DATABASE_URL configuration.")
    if env("DB_SSLMODE") and "sslmode" not in _db_config.get("OPTIONS", {}):
        _db_config.setdefault("OPTIONS", {})["sslmode"] = _db_sslmode
    DATABASES = {"default": _db_config}
else:
    if not DEBUG and _database_url == "custom_URL":
        raise RuntimeError("DATABASE_URL must be configured when DJANGO_DEBUG=False.")
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": require_env("DB_NAME"),
            "USER": require_env("DB_USER"),
            "PASSWORD": require_env("DB_PASSWORD"),
            "HOST": require_env("DB_HOST"),
            "PORT": str(env_int("DB_PORT")),
            "CONN_MAX_AGE": _db_conn_max_age,
            "CONN_HEALTH_CHECKS": True,
            "OPTIONS": {"sslmode": _db_sslmode},
=======
if _database_url:
    DATABASES = {
        "default": dj_database_url.parse(
            _database_url,
            conn_max_age=env_int("DB_CONN_MAX_AGE", 60),
            conn_health_checks=True,
            ssl_require=env_bool("DB_SSL_REQUIRE", False),
        )
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": env("DB_NAME", "fakelens"),
            "USER": env("DB_USER", "fakelens"),
            "PASSWORD": env("DB_PASSWORD", ""),
            "HOST": env("DB_HOST", "localhost"),
            "PORT": env("DB_PORT", "5432"),
            # Reuse connections across requests; verify they are alive before use.
            "CONN_MAX_AGE": env_int("DB_CONN_MAX_AGE", 60),
            "CONN_HEALTH_CHECKS": True,
            "OPTIONS": {"sslmode": env("DB_SSLMODE", "prefer")},
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        }
    }

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
     "OPTIONS": {"min_length": 8}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}


REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ] + (["rest_framework.renderers.BrowsableAPIRenderer"] if DEBUG else []),
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 50,
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.UserRateThrottle",
        "rest_framework.throttling.AnonRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "user": env("FAKELENS_THROTTLE_USER", "240/hour"),
        "anon": env("FAKELENS_THROTTLE_ANON", "20/hour"),
<<<<<<< HEAD
=======
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        "detection": env("FAKELENS_THROTTLE_DETECTION", "20/min"),
    },
    "EXCEPTION_HANDLER": "config.exception_handler.fakelens_exception_handler",
}


<<<<<<< HEAD
CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS", "")
if not CORS_ALLOWED_ORIGINS and not _is_collectstatic:
    raise RuntimeError("CORS_ALLOWED_ORIGINS must be set in the environment or root .env.")
=======
CORS_ALLOWED_ORIGINS = env_list(
    "CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
)
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
CORS_ALLOW_CREDENTIALS = False
CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS


if not DEBUG:
    SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
<<<<<<< HEAD
    SECURE_HSTS_SECONDS = 31536000
=======
    SECURE_HSTS_SECONDS = env_int("DJANGO_HSTS_SECONDS", 31536000)
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    X_FRAME_OPTIONS = "DENY"


_model_dir = Path(env("FAKELENS_MODEL_DIR", "ai_engine/models"))
FAKELENS = {
    "MODEL_DIR": _model_dir if _model_dir.is_absolute() else BASE_DIR / _model_dir,
    "PRELOAD_MODELS": env_bool("FAKELENS_PRELOAD_MODELS", False),
<<<<<<< HEAD
    "PRELOAD_GENERATION": env_bool("FAKELENS_PRELOAD_GENERATION", False),
    "DEVICE": env("FAKELENS_DEVICE", "cpu"),
=======
    "PRELOAD_GENERATION": env_bool("FAKELENS_PRELOAD_GENERATION", True),
    "DEVICE": env("FAKELENS_DEVICE", "auto"),
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    "MAX_LEN": env_int("FAKELENS_MAX_LEN", 128),

    "ENABLE_XAI": env_bool("FAKELENS_ENABLE_XAI", True),
    "LIME_SAMPLES": env_int("FAKELENS_LIME_SAMPLES", 500),
    "LIME_FEATURES": env_int("FAKELENS_LIME_FEATURES", 12),
    "SHAP_SAMPLES": env_int("FAKELENS_SHAP_SAMPLES", 300),
    "SHAP_WORDS": env_int("FAKELENS_SHAP_WORDS", 30),
    "XAI_WORDS": env_int("FAKELENS_XAI_WORDS", 120),
    "XAI_TIMEOUT": env_int("FAKELENS_XAI_TIMEOUT", 120),

    "FLAN_T5_MODEL": env("FLAN_T5_MODEL", "google/flan-t5-base"),

    "MAX_TEXT_CHARS": env_int("FAKELENS_MAX_TEXT_CHARS", 20000),
    "MAX_UPLOAD_KB": env_int("FAKELENS_MAX_UPLOAD_KB", 1024),
}

DATA_UPLOAD_MAX_MEMORY_SIZE = FAKELENS["MAX_UPLOAD_KB"] * 1024 * 4
FILE_UPLOAD_MAX_MEMORY_SIZE = FAKELENS["MAX_UPLOAD_KB"] * 1024

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "simple": {"format": "[{asctime}] {levelname} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "simple"},
    },
    "root": {"handlers": ["console"], "level": "INFO"},
    "loggers": {
        "fakelens": {"handlers": ["console"], "level": "DEBUG" if DEBUG else "INFO", "propagate": False},
        "django.request": {"handlers": ["console"], "level": "ERROR", "propagate": False},
    },
}
