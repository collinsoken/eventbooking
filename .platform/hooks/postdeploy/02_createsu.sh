#!/bin/bash
source /var/app/venv/*/bin/activate
cd /var/app/current
python manage.py shell -c "
from accounts.models import CustomUser
if not CustomUser.objects.filter(username='admin').exists():
    user = CustomUser.objects.create_superuser('admin', 'admin@example.com', 'yourpassword')
    user.role = 'admin'
    user.save()
    print('Superuser created')
else:
    print('Superuser already exists')
"