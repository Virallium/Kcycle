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
        fields = ('id', 'nom_structure', 'type_structure', 'email', 'contact', 'user')
        read_only_fields = ('id', 'user')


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