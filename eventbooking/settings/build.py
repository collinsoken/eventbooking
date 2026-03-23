from .base import *


'''
This settings file is used for building the Docker image.
It uses an in-memory SQLite database and a dummy secret key, 
since these are not needed at runtime when the actual production settings will be used.
'''

DEBUG = False
SECRET_KEY = 'this-is-a-dummy-key-for-docker-build-only-not-used-at-runtime'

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
