from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import (
    validate_password as django_validate_password,
)
from django.db import transaction
from django.utils import timezone
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Profile

User = get_user_model()

PARTNER_GROUP = 'Partenaire'  # groupe Django à créer dans l'admin


def role_of(user):
    """'partenaire' si le compte est dans le groupe « Partenaire », sinon 'utilisatrice'."""
    if user.groups.filter(name=PARTNER_GROUP).exists():
        return 'partenaire'
    return 'utilisatrice'


def build_user_payload(user):
    profile_id = Profile.objects.filter(user=user).values_list('id', flat=True).first()
    return {
        'id': user.id,
        'username': user.get_username(),
        'email': user.email,
        'first_name': user.first_name,
        'role': role_of(user),
        'profile_id': profile_id,
    }


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name')
        read_only_fields = fields


# ─────────────────────────── connexion ───────────────────────────
class EmailOrUsernameTokenSerializer(TokenObtainPairSerializer):
    """Le champ « username » accepte un nom d'utilisateur OU un e-mail (sans tenir compte de la casse).
    La réponse contient aussi les infos utiles à l'appli (prénom, rôle, id du profil)."""

    def validate(self, attrs):
        identifier = (attrs.get(self.username_field) or '').strip()
        if identifier:
            lookup = 'email__iexact' if '@' in identifier else 'username__iexact'
            user = User.objects.filter(**{lookup: identifier}).first()
            if user:
                attrs[self.username_field] = user.get_username()
        data = super().validate(attrs)
        data['user'] = build_user_payload(self.user)
        return data

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['role'] = role_of(user)
        return token


# ─────────────────────────── inscription ──────────────────────────
class RegistrationSerializer(serializers.ModelSerializer):
    consent = serializers.BooleanField(write_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'password', 'consent')
        read_only_fields = ('id',)
        extra_kwargs = {
            'password': {'write_only': True, 'min_length': 8},
            'email': {'required': True},
        }

    def validate_username(self, value):
        value = value.strip()
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return value

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Un compte existe déjà avec cet e-mail.")
        return value

    def validate(self, attrs):
        # Le mot de passe est contrôlé avec les infos de l'utilisateur (trop proche du nom = refusé)
        candidate = User(
            username=attrs.get('username', ''),
            email=attrs.get('email', ''),
            first_name=attrs.get('first_name', ''),
        )
        django_validate_password(attrs['password'], candidate)
        return attrs

    def validate_consent(self, value):
        if not value:
            raise serializers.ValidationError("Le consentement est obligatoire.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop('consent')
        user = User.objects.create_user(**validated_data)
        Profile.objects.update_or_create(
            user=user,
            defaults={'email': user.email, 'consentement_date': timezone.now()},
        )
        return user


# ───────────────────────────── profil ─────────────────────────────
class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = (
            'id', 'user', 'genre', 'datenaissance', 'pays', 'province',
            'ville', 'Adresse', 'email', 'date_Inscription', 'telephone',
            'consentement_date',
        )
        read_only_fields = ('id', 'user', 'date_Inscription', 'consentement_date')


class MeSerializer(ProfileSerializer):
    """Profil + compte (prénom, nom, e-mail synchronisés avec User) + rôle."""
    username = serializers.CharField(source='user.username', read_only=True)
    first_name = serializers.CharField(source='user.first_name', required=False,
                                       allow_blank=True, max_length=150)
    last_name = serializers.CharField(source='user.last_name', required=False,
                                      allow_blank=True, max_length=150)
    role = serializers.SerializerMethodField()

    class Meta(ProfileSerializer.Meta):
        fields = ProfileSerializer.Meta.fields + ('username', 'first_name', 'last_name', 'role')
        read_only_fields = ProfileSerializer.Meta.read_only_fields + ('username', 'role')

    def get_role(self, obj):
        return role_of(obj.user)

    def validate_email(self, value):
        if not value:
            return value
        value = value.strip().lower()
        qs = User.objects.filter(email__iexact=value)
        if self.instance is not None:
            qs = qs.exclude(pk=self.instance.user_id)
        if qs.exists():
            raise serializers.ValidationError("Un compte existe déjà avec cet e-mail.")
        return value

    @transaction.atomic
    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', {})
        user = instance.user
        for key in ('first_name', 'last_name'):
            if key in user_data:
                setattr(user, key, user_data[key])
        if validated_data.get('email'):
            user.email = validated_data['email']
        user.save()
        return super().update(instance, validated_data)


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_old_password(self, value):
        if not self.context['request'].user.check_password(value):
            raise serializers.ValidationError("Mot de passe actuel incorrect.")
        return value

    def validate_new_password(self, value):
        django_validate_password(value, self.context['request'].user)
        return value