from django.contrib.auth.models import Group, User
from django.db import models
from django.db.models import F, Q
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from django.db import transaction
from django.db.models.signals import post_save, pre_save

from .emails import envoyer_confirmation_partenaire


class Partenaire(models.Model):
    class TypeStructure(models.TextChoices):
        ECOLE = 'ecole', 'École'
        UNIVERSITE = 'universite', 'Université'
        HOPITAL = 'hopital', 'Hôpital'
        RECHERCHE = 'recherche', 'Centre de recherche'
        ASBL = 'asbl', 'ASBL'
        ONG = 'ong', 'ONG'

    class Statut(models.TextChoices):
        EN_ATTENTE = 'en_attente', 'En attente'
        VALIDE = 'valide', 'Validé'
        REFUSE = 'refuse', 'Refusé'

    user = models.OneToOneField(User, on_delete=models.CASCADE,
                                related_name='partenaire')
    nom_structure = models.CharField('Nom de la structure', max_length=100, default='K-Cycle')
    type_structure = models.CharField('Type de structure', max_length=20,
                                      choices=TypeStructure.choices)
    email = models.EmailField('Email du partenaire', unique=True)
    contact = models.CharField('Contact (téléphone)', max_length=20)
    #informations de la structure
    
    statut = models.CharField(max_length=12, choices=Statut.choices,
                              default=Statut.EN_ATTENTE)
    cree_le = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    class Meta:
        verbose_name = 'Partenaire'
        ordering = ['-cree_le']

    def __str__(self):
        return f'{self.nom_structure} ({self.get_type_structure_display()})'

@receiver(pre_save, sender=Partenaire)
def retenir_ancien_statut(sender, instance, **kwargs):
    instance._ancien_statut = (
        Partenaire.objects.filter(pk=instance.pk)
        .values_list('statut', flat=True).first()
        if instance.pk else None
    )


@receiver(post_save, sender=Partenaire)
def sync_group_et_prevenir(sender, instance, **kwargs):
    group, _ = Group.objects.get_or_create(name='Partenaire')
    if instance.statut == Partenaire.Statut.VALIDE:
        instance.user.groups.add(group)
    else:
        instance.user.groups.remove(group)

    # E-mail uniquement au moment où le statut PASSE à « validé ».
    if (instance.statut == Partenaire.Statut.VALIDE
            and getattr(instance, '_ancien_statut', None) != Partenaire.Statut.VALIDE):
        transaction.on_commit(lambda: envoyer_confirmation_partenaire(instance))


class Programme(models.Model):
    nom = models.CharField('Nom du programme', max_length=100, unique=True, default='KDW')
    description = models.TextField(default='Edunia education est un program educationnel pour ')
    actif = models.BooleanField(default=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nom']

    def __str__(self):
        return self.nom
    
def prevenir_partenaire_valide(partenaire):
    import logging
    log = logging.getLogger(__name__)
    from .emails import envoyer_confirmation_partenaire
    from notifications.services import notifier     # import local : évite un cercle

    texte = (f"Bonne nouvelle : la demande de partenariat de « {partenaire.nom_structure} » "
             "a été acceptée. Déconnectez-vous puis reconnectez-vous, et choisissez "
             "« Déjà partenaire ? Connexion » pour accéder à votre espace partenaire.")

    try:
        notifier(partenaire.user, texte)             # boîte de réception dans l'appli
    except Exception:
        log.exception("Notification non créée")

    envoyer_confirmation_partenaire(partenaire)      # e-mail

    try:                                             # push : seulement si en place
        from notifications.push import envoyer_push
        envoyer_push(partenaire.user, "Partenariat confirmé 🎉", texte,
                     data={'type': 'partenaire_valide'})
    except ImportError:
        pass
    except Exception:
        log.exception("Push non envoyé")


class Sponsorisation(models.Model):
    partenaire = models.ForeignKey(Partenaire, on_delete=models.CASCADE,
                                   related_name='sponsorisations')
    programme = models.ForeignKey(Programme, on_delete=models.PROTECT,
                                  related_name='sponsorisations')
    date_debut = models.DateField(default=timezone.localdate)
    date_fin = models.DateField()
    montant_usd = models.DecimalField('Montant (USD)', max_digits=10,
                                      decimal_places=2, null=True, blank=True)
    kits_prevus = models.PositiveIntegerField('Kits prévus', default=0)

    class Meta:
        ordering = ['-date_debut']
        constraints = [
            models.CheckConstraint(
                condition=Q(date_fin__gte=F('date_debut')),
                name='sponsorisation_dates_valides'),
            models.UniqueConstraint(
                fields=['partenaire', 'programme', 'date_debut'],
                name='sponsorisation_unique'),
        ]

    def __str__(self):
        return f'{self.partenaire} → {self.programme}'
    
class PartenaireDocument(models.Model):
    class Type(models.TextChoices):
        STATUTS = 'statuts', 'Statuts'
        RCCM = 'rccm', 'Extrait RCCM'
        IDNAT = 'idnat', 'Id.Nat'
        NIF = 'nif', 'NIF'
        ARRETE = 'arrete', 'Arrêté ministériel'
        MANDAT = 'mandat', 'Lettre de mandat'
        IDENTITE = 'identite', 'Pièce du représentant'

    partenaire = models.ForeignKey('Partenaire', on_delete=models.CASCADE,
                                   related_name='documents')
    type = models.CharField(max_length=12, choices=Type.choices)
    fichier = models.FileField(upload_to='partenaires/documents/')
    verifie_par = models.ForeignKey(User, null=True, blank=True,
                                    on_delete=models.SET_NULL)
    verifie_le = models.DateTimeField(null=True, blank=True)
    note = models.TextField(blank=True)  # ex. « confirmé par téléphone au greffe le 12/01 »