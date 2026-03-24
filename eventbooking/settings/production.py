from .base import *  # NOSONAR
import environ

env = environ.Env()
environ.Env.read_env(BASE_DIR / ".env")

SECRET_KEY = env('SECRET_KEY')

DEBUG = False

ALLOWED_HOSTS = [env("ALLOWED_HOSTS")]

DATABASES = {
    "default": env.db("DATABASE_URL")
}

# Static files
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Email Settings
EMAIL_BACKEND = 'django_ses.SESBackend'
DEFAULT_FROM_EMAIL = env('DEFAULT_FROM_EMAIL')
AWS_SES_REGION_NAME = env('AWS_REGION')
AWS_SES_REGION_ENDPOINT = f'email.{env("AWS_REGION")}.amazonaws.com'

# Security settings
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
X_FRAME_OPTIONS = 'DENY'

CSRF_TRUSTED_ORIGINS = [
    'https://your-elasticbeanstalk-url.elasticbeanstalk.com',
]
