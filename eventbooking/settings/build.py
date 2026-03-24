from .base import *  # NOSONAR


'''
This settings file is used for building the Docker image.
It uses an in-memory SQLite database and a dummy secret key to pass Docker checks,
since these are not needed at runtime when the actual production settings will be used.
'''

'''
The production.py file is not used for image in order to limit the exposure .env variables.
.env is also included in the .dockerignore file to limit this exposure
'''

# 'nosec' is used because these are dummy variables and do not need exposure check
DEBUG = False  # nosec
SECRET_KEY = 'this-is-a-dummy-key-for-docker-build-only-not-used-at-runtime'  # nosec

ALLOWED_HOSTS = ['*']

# collectstatic needs to know where to put the files
STATIC_ROOT = Path('/app/staticfiles')

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}
