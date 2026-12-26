from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile

User = get_user_model()


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    """Tout compte (inscription, admin, createsuperuser) a automatiquement un profil."""
    if created:
        Profile.objects.get_or_create(user=instance, defaults={'email': instance.email})