from django.db import models
from django.contrib.auth.models import User
from datetime import timedelta


class CycleMenstruel(models.Model):
    user = models.ForeignKey(User, verbose_name="Utilisateur", on_delete=models.CASCADE, related_name='cycles')
    duree_cycle = models.PositiveIntegerField(verbose_name="Durée du cycle (en jours)", default=28)
    ovulation_date = models.DateField(verbose_name="Date d'ovulation", null=True, blank=True)
    differentes_phases=(
        ('Folliculaire','Phase folliculaire'),
        ('Ovulatoire', 'Phase Ovulatoire'),
        ('Lutéal', 'Phase Lutéale')
    )
    #Il existe 3 phases durant le cycle mentruel
    """
        voici ses phases:
        1) Phase Folliculaire:
        C'est la phase la plus variable d'une personne à l'autre. Elle débute dès le premier jour des règles et se termine au moment de l'ovulation.
        généralement dure du 1er jour des règles au 13-14ème jour
        
        2) Phase Ovulatoire
        C'est un événement bref (environ 12 à 24 heures) qui marque le passage entre la phase folliculaire et la phase lutéale.
        
        3)Phase Lutéale
        Sa durée est relativement constante chez une même personne, généralement entre 12 et 14 jours (environ du jour 15 au jour 28 sur un cycle de 28 jours).
        
    """
    phases= models.CharField( verbose_name='Phase du cycle', choices=differentes_phases, max_length=25, default='Ovulatoire')
    commentaire = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Cycle {self.id} - {self.user}"


class Menstruation(models.Model):
    cycle = models.ForeignKey(CycleMenstruel, verbose_name="Cycle", on_delete=models.CASCADE, related_name='menstruations')
    date_debut = models.DateField()
    date_fin = models.DateField(null=True, blank=True)
    duree_periode_regles = models.PositiveIntegerField(null=True, blank=True)
    estimation_prochaine_menstruation = models.DateField(null=True, blank=True)
    symptomes = models.ManyToManyField('Symptome', through='RessentirSymptome', blank=True)
    
    def save(self,*args, **kwargs):
        if self.date_debut and self.date_fin:
            self.duree_periode_regles=(self.date_fin-self.date_debut).days + 1
        if self.date_debut and self.cycle.id:
            self.estimation_prochaine_menstruation=self.date_debut + timedelta(days=self.cycle.duree_cycle)
        super().save(*args, **kwargs)
    def __str__(self):
        return f"Menstruation {self.id} - Cycle {self.cycle_id}"


class Symptome(models.Model):
    nom = models.CharField(max_length=100)
    categorie = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.nom


class RessentirSymptome(models.Model):
    menstruation = models.ForeignKey(Menstruation, on_delete=models.CASCADE)
    symptome = models.ForeignKey(Symptome, on_delete=models.CASCADE)
    intensite = models.PositiveSmallIntegerField(default=1)
    
    class Meta:
     unique_together = ('menstruation', 'symptome')
     
    def __str__(self):
        return f"RessentirSymptome {self.id} - Menstruation {self.menstruation.id} - Symptome {self.symptome.id}"