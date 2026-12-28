from rest_framework import serializers
from .models import Article, Categories, Section


class CategorieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categories
        fields = ('id', 'descript')
        read_only_fields = ('id',)


class SectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Section
        fields = ('id', 'ordre', 'niveau', 'titre', 'textes')
        read_only_fields = ('id',)


class ArticleSerializer(serializers.ModelSerializer):
    sections = SectionSerializer(many=True, read_only=True)
    categorie_nom = serializers.CharField(source='categorie.descript',
                                          read_only=True)

    class Meta:
        model = Article
        fields = ('id', 'titre', 'introduction', 'references', 'photo_ref',
                  'datepubliee', 'statut', 'categorie', 'categorie_nom',
                  'partenaire', 'sections')
        read_only_fields = ('id', 'datepubliee', 'statut', 'partenaire')