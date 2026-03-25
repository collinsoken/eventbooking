#!/bin/bash
source /var/app/venv/*/bin/activate
cd /var/app/current
python manage.py shell -c "
from accounts.models import CustomUser
try:
    user = CustomUser.objects.get(username='admin')
    user.is_staff = True
    user.is_superuser = True
    user.role = 'admin'
    user.save()
    print('User updated to superuser')
except CustomUser.DoesNotExist:
    user = CustomUser.objects.create_superuser('admin', 'admin@example.com', 'yourpassword')
    user.role = 'admin'
    user.save()
    print('Superuser created')
"