from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models


class Categorie(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# Conditions réutilisées par clean() et par les contraintes de la base.
# On teste « est NULL » ET « est vide » : un champ fichier vide peut être
# stocké de l'une ou l'autre façon.
HAS_VIDEO = models.Q(video__isnull=False) & ~models.Q(video='')
HAS_PHOTO = models.Q(photo__isnull=False) & ~models.Q(photo='')
HAS_MINIATURE = models.Q(miniature__isnull=False) & ~models.Q(miniature='')


class ContenuEducatif(models.Model):
    """Un contenu est : du texte seul, OU texte + photo, OU texte + vidéo.

    - une vidéo et une photo ne peuvent pas être publiées ensemble ;
    - une vidéo exige une miniature (sinon la miniature est facultative).
    """

    title = models.CharField(max_length=100)
    description = models.TextField()
    video = models.FileField(upload_to='contenus_educations_videos/', null=True, blank=True)
    photo = models.ImageField(upload_to='contenus_educations_photos/', null=True, blank=True)
    miniature = models.ImageField(
        upload_to='contenus_educatifs_miature_video',
        null=True,
        blank=True,
        help_text="Obligatoire si une vidéo est ajoutée.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    categorie = models.ForeignKey(Categorie, on_delete=models.CASCADE, related_name='contenus_educations')

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=~(HAS_VIDEO & HAS_PHOTO),
                name='contenu_video_ou_photo',
            ),
            models.CheckConstraint(
                condition=~HAS_VIDEO | HAS_MINIATURE,
                name='contenu_video_exige_miniature',
            ),
        ]

    def clean(self):
        super().clean()
        errors = {}
        if self.video and self.photo:
            errors['photo'] = "Publiez une vidéo ou une photo, pas les deux."
        if self.video and not self.miniature:
            errors['miniature'] = "Une miniature est obligatoire quand on publie une vidéo."
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return self.title


class Consultation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='consultations')
    contenu_educ = models.ForeignKey(ContenuEducatif, on_delete=models.CASCADE, related_name='consultations')
    date_consultation = models.DateTimeField(auto_now_add=True)
    progress = models.FloatField(default=0.0)  # Progress percentage (0.0 to 100.0)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(progress__gte=0, progress__lte=100),
                name='consultation_progress_0_100',
            ),
        ]

    def __str__(self):
        return f"Consultation {self.id} - User: {self.user} - Contenu Educ: {self.contenu_educ}"