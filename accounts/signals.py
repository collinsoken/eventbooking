from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser


# Signal receiver to automatically set the role of a user to 'admin' if they are created as a superuser
@receiver(post_save, sender=CustomUser)  # Connects the signal to the CustomUser model
def set_admin_role_for_superuser(sender, instance, created, **kwargs):
    # Runs automatically every time a CustomUser is saved
    if created and instance.is_superuser:
        instance.role = 'admin'
        instance.save()
