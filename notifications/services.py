from django.db import transaction
from .models import Notification, Reception


def notifier(destinataires, message):
    """Crée le message une fois et le dépose chez un ou plusieurs utilisateurs."""
    if not hasattr(destinataires, '__iter__'):
        destinataires = [destinataires]
    with transaction.atomic():
        notif = Notification.objects.create(message=message)
        Reception.objects.bulk_create(
            [Reception(user=u, notification=notif) for u in destinataires]
        )
    return notif