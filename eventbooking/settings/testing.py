from .base import *  # NOSONAR


'''
This setting file is only implemented in the CI pipeline to mimic production environment
but also avoid conflicts
'''

DEBUG = False

# This is a dummy key for testing purposes only
# 'nosec' is used because this is a dummy variable and does not need exposure check
SECRET_KEY = 'this-is-a-dummy-key-for-docker-build-only-not-used-at-runtime'  # nosec

ALLOWED_HOSTS = ['localhost', '127.0.0.1']

DATABASES = {
    'default': env.db('DATABASE_URL')
}

# Use local file storage — no S3 needed for tests
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}

# Use console email backend for tests
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
DEFAULT_FROM_EMAIL = 'noreply@eventbooking.com'
