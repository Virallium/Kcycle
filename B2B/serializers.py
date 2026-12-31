from rest_framework import serializers

from .models import Programme, Partenaire, Sponsorisation

class ProgrammeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Programme
        fields = ('id', 'nom', 'description')
        read_only_fields = fields


class PartenairesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Partenaire
        fields = ('id', 'nom_structure', 'type_structure', 'email', 'contact',
                  'statut', 'user')
        read_only_fields = ('id', 'user', 'statut')   # le demandeur ne peut pas se valider


class SponsorisationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sponsorisation
        fields = ('id', 'date_debut', 'date_fin', 'programme',
                  'montant_usd', 'kits_prevus')
        read_only_fields = ('id',)

    def validate(self, data):
        debut = data.get('date_debut')
        fin = data.get('date_fin')
        if debut and fin and fin < debut:
            raise serializers.ValidationError(
                {'date_fin': 'La date de fin doit être après la date de début.'})
        return data
    
from .models import PartenaireDocument

class PartenaireDocumentSerializer(serializers.ModelSerializer):
    fichier = serializers.FileField(write_only=True)      # l'URL du fichier n'est jamais exposée
    verifie = serializers.SerializerMethodField()

    class Meta:
        model = PartenaireDocument
        fields = ('id', 'type', 'fichier', 'verifie')
        read_only_fields = ('id', 'verifie')

    def get_verifie(self, obj):
        return obj.verifie_le is not None

    def validate_fichier(self, f):
        if f.size > 8 * 1024 * 1024:
            raise serializers.ValidationError("Fichier trop lourd (8 Mo maximum).")
        if not (f.content_type or '').startswith(('image/', 'application/pdf')):
            raise serializers.ValidationError("Envoyez une image ou un PDF.")
        return f