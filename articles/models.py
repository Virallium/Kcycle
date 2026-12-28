from django.db import models


class Categories(models.Model):
    descript = models.CharField('Description', max_length=25)

    class Meta:
        verbose_name = 'Catégorie'

    def __str__(self):
        return self.descript


class Article(models.Model):
    class Statut(models.TextChoices):
        BROUILLON = 'brouillon', 'Brouillon'
        RELECTURE = 'relecture', 'En relecture'
        PUBLIE = 'publie', 'Publié'

    titre = models.CharField('Titre', max_length=100)
    introduction = models.TextField('Introduction')
    references = models.TextField('Références', blank=True)
    photo_ref = models.ImageField("Photo de l'article",
                                  upload_to='references/photos/')
    datepubliee = models.DateField('Date de publication', auto_now_add=True)
    statut = models.CharField(max_length=10, choices=Statut.choices,
                              default=Statut.BROUILLON)
    categorie = models.ForeignKey(Categories, verbose_name='Catégorie',
                                  on_delete=models.PROTECT,
                                  related_name='articles')
    partenaire = models.ForeignKey('B2B.Partenaire', verbose_name='Partenaire',
                                   null=True, blank=True,
                                   on_delete=models.SET_NULL,
                                   related_name='articles')

    class Meta:
        ordering = ['-datepubliee']

    def __str__(self):
        return f'{self.titre}, {self.datepubliee}'


class Section(models.Model):
    class Niveaux(models.IntegerChoices):
        H1 = 1, 'H1'
        H2 = 2, 'H2'
        H3 = 3, 'H3'
        H4 = 4, 'H4'

    article = models.ForeignKey(Article, on_delete=models.CASCADE,
                                related_name='sections')
    ordre = models.PositiveSmallIntegerField('Ordre', default=0)
    niveau = models.PositiveSmallIntegerField('Niveau', choices=Niveaux.choices,
                                              default=Niveaux.H2)
    titre = models.CharField('Titre', max_length=100)
    textes = models.TextField('Texte')

    class Meta:
        ordering = ['ordre', 'id']

    def __str__(self):
        return self.titre