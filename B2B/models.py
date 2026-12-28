from django.contrib.auth.models import Group, User
from django.db import models
from django.db.models import F, Q
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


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
    email = models.EmailField('Email du partenaire', unique=True, default='contact@kitokodevwork.com')
    contact = models.CharField('Contact (téléphone)', max_length=20)
    statut = models.CharField(max_length=12, choices=Statut.choices,
                              default=Statut.EN_ATTENTE)
    cree_le = models.DateTimeField(auto_now_add=True, null=True, blank=True)

    class Meta:
        verbose_name = 'Partenaire'
        ordering = ['-cree_le']

    def __str__(self):
        return f'{self.nom_structure} ({self.get_type_structure_display()})'


@receiver(post_save, sender=Partenaire)
def sync_group(sender, instance, **kwargs):
    group, _ = Group.objects.get_or_create(name='Partenaire')
    if instance.statut == Partenaire.Statut.VALIDE:
        instance.user.groups.add(group)
    else:
        instance.user.groups.remove(group)


class Programme(models.Model):
    nom = models.CharField('Nom du programme', max_length=100, unique=True, default='KDW')
    description = models.TextField(default='Edunia education est un program educationnel pour ')
    actif = models.BooleanField(default=True)
    cree_le = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nom']

    def __str__(self):
        return self.nom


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