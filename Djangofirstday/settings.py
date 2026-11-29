"""
Saauzi — Django Settings
========================
Last updated: 2026-11-21

Project  : Saauzi E-Commerce
Backend  : Django 6.1 + Django REST Framework
Auth     : JWT (djangorestframework-simplejwt)
Database : SQLite (development)
Email    : Gmail SMTP via custom SSL backend
"""
import importlib.util
import os
from datetime import timedelta
from pathlib import Path

# ─── BASE PATH ───────────────────────────────────────────────────────────────
# All file paths inside the project are built from this base.
BASE_DIR = Path(__file__).resolve().parent.parent

# Load local .env file in development if python-dotenv is installed.
try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass


def _env_bool(name: str, default: bool = False) -> bool:
    val = os.environ.get(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


def _env_list(name: str) -> list[str]:
    val = os.environ.get(name, "")
    return [item.strip() for item in val.split(",") if item.strip()]


ON_RENDER = "RENDER" in os.environ


# ─── SECURITY ────────────────────────────────────────────────────────────────
# Keep DEBUG False in production (automatically defaults to False on Render).
DEBUG = _env_bool("DEBUG", default=not ON_RENDER)

SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "django-insecure-dev-only-change-in-production"
    else:
        raise ValueError("SECRET_KEY environment variable must be set when DEBUG is False.")

ALLOWED_HOSTS = _env_list("ALLOWED_HOSTS")
RENDER_EXTERNAL_HOSTNAME = os.environ.get("RENDER_EXTERNAL_HOSTNAME")
if RENDER_EXTERNAL_HOSTNAME and RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
if not ALLOWED_HOSTS:
    ALLOWED_HOSTS = ["*"] if DEBUG else ["localhost", "127.0.0.1"]

CSRF_TRUSTED_ORIGINS = _env_list("CSRF_TRUSTED_ORIGINS")
if RENDER_EXTERNAL_HOSTNAME:
    render_origin = f"https://{RENDER_EXTERNAL_HOSTNAME}"
    if render_origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(render_origin)

# Prevent 500 error when a POST request is missing the trailing slash.
# Returns a clean 404 instead of crashing.
APPEND_SLASH = False


# ─── INSTALLED APPS ──────────────────────────────────────────────────────────
INSTALLED_APPS = [
    # Third-party
    "rest_framework",           # Django REST Framework — builds the API
    "rest_framework_simplejwt", # JWT authentication tokens
    "corsheaders",              # Allow React (port 5173) to call Django (port 8000)

    # Django built-ins
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Our app
    "app1",
]


# ─── REST FRAMEWORK ──────────────────────────────────────────────────────────
# Every API endpoint uses JWT for authentication by default.
# Endpoints marked @permission_classes([AllowAny]) skip this check.
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
}


# ─── JWT TOKEN SETTINGS ──────────────────────────────────────────────────────
# Access token: short-lived (60 min) — used for every API request.
# Refresh token: long-lived (7 days) — used to get a new access token.
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=60),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "AUTH_HEADER_TYPES": ("Bearer",),  # Authorization: Bearer <token>
}


# ─── CORS ────────────────────────────────────────────────────────────────────
# Configure CORS_ALLOWED_ORIGINS in production (comma-separated URLs).
_cors_allowed_origins = _env_list("CORS_ALLOWED_ORIGINS")
if _cors_allowed_origins:
    CORS_ALLOW_ALL_ORIGINS = False
    CORS_ALLOWED_ORIGINS = _cors_allowed_origins
else:
    CORS_ALLOW_ALL_ORIGINS = _env_bool("CORS_ALLOW_ALL_ORIGINS", default=True)


# ─── MIDDLEWARE ──────────────────────────────────────────────────────────────
# CorsMiddleware must be first so it handles OPTIONS preflight requests.
# WhiteNoiseMiddleware serves collected static files in production.
_USE_WHITENOISE = (not DEBUG) or (importlib.util.find_spec("whitenoise") is not None)

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    *(["whitenoise.middleware.WhiteNoiseMiddleware"] if _USE_WHITENOISE else []),
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# ─── URL CONFIGURATION ───────────────────────────────────────────────────────
ROOT_URLCONF = "Djangofirstday.urls"


# ─── TEMPLATES ───────────────────────────────────────────────────────────────
# DIRS includes our custom email HTML templates folder.
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "app1" / "Templets"],  # Email HTML templates live here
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


# ─── WSGI ────────────────────────────────────────────────────────────────────
WSGI_APPLICATION = "Djangofirstday.wsgi.application"


# ─── DATABASE ────────────────────────────────────────────────────────────────
# Uses PostgreSQL via DATABASE_URL in production (Render) and SQLite locally.
DATABASE_URL = os.environ.get("DATABASE_URL")
if DATABASE_URL:
    import dj_database_url

    DATABASES = {
        "default": dj_database_url.config(
            default=DATABASE_URL,
            conn_max_age=600,
            conn_health_checks=True,
        )
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }


# ─── CUSTOM USER MODEL ───────────────────────────────────────────────────────
# We use a custom User model (app1.User) that adds full_name and phone_number.
AUTH_USER_MODEL = "app1.User"


# ─── PASSWORD VALIDATION ─────────────────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# ─── INTERNATIONALISATION ────────────────────────────────────────────────────
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True


# ─── STATIC & MEDIA FILES ────────────────────────────────────────────────────
# Static files (CSS, JS built assets)
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

if _USE_WHITENOISE:
    STORAGES = {
        "default": {
            "BACKEND": "django.core.files.storage.FileSystemStorage",
        },
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
        },
    }

# Media files — product images uploaded by admin are saved here.
# On Render, mount a Persistent Disk and set MEDIA_ROOT to the mount path,
# or switch to S3/R2 storage so uploads survive redeployments.
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(os.environ.get("MEDIA_ROOT", str(BASE_DIR / "media")))
SERVE_MEDIA = _env_bool("SERVE_MEDIA", default=True)


# ─── PRODUCTION HTTPS / PROXY SECURITY ───────────────────────────────────────
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

if not DEBUG:
    SECURE_SSL_REDIRECT = _env_bool("SECURE_SSL_REDIRECT", default=True)
    SECURE_REDIRECT_EXEMPT = [r"^health/$"]
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(os.environ.get("SECURE_HSTS_SECONDS", 31536000))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True


# ─── EMAIL (Gmail SMTP) ──────────────────────────────────────────────────────
# On Windows, NoVerifyEmailBackend works around local SSL cert chain issues.
# On Linux/Render, Django's standard verified SMTP backend is used by default.
_default_email_backend = (
    "app1.email_backend.NoVerifyEmailBackend"
    if os.name == "nt"
    else "django.core.mail.backends.smtp.EmailBackend"
)
EMAIL_BACKEND = os.environ.get("EMAIL_BACKEND", _default_email_backend)
EMAIL_HOST = os.environ.get("EMAIL_HOST", "smtp.gmail.com")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", 587))
EMAIL_USE_TLS = _env_bool("EMAIL_USE_TLS", default=True)
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
DEFAULT_FROM_EMAIL = os.environ.get(
    "DEFAULT_FROM_EMAIL",
    EMAIL_HOST_USER or "noreply@example.com",
)
