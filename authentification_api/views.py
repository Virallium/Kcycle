from rest_framework import generics, mixins, status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Profile
from .serializers import (
    ChangePasswordSerializer,
    EmailOrUsernameTokenSerializer,
    MeSerializer,
    RegistrationSerializer,
    build_user_payload,
)


class LoginView(TokenObtainPairView):
    """POST /api/auth/token/ — username ou e-mail + password."""
    serializer_class = EmailOrUsernameTokenSerializer
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = 'login'


class RegistrationView(generics.CreateAPIView):
    """POST /api/auth/register/ — crée le compte et renvoie directement les jetons."""
    serializer_class = RegistrationSerializer
    permission_classes = (AllowAny,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = 'register'

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = EmailOrUsernameTokenSerializer.get_token(user)
        return Response(
            {
                'user': build_user_payload(user),
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            status=status.HTTP_201_CREATED,
        )


class MeView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /api/auth/me/ — mon profil (crée le profil s'il manque)."""
    serializer_class = MeSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        user = self.request.user
        profile, _ = Profile.objects.get_or_create(user=user, defaults={'email': user.email})
        return profile


class ProfileViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin,
                     mixins.UpdateModelMixin, viewsets.GenericViewSet):
    """Compatibilité : /api/auth/profiles/ (liste = mon seul profil) et PATCH /profiles/<id>/.
    Plus de création ni de suppression : un compte = un profil (évite les erreurs 500)."""
    serializer_class = MeSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return Profile.objects.filter(user=self.request.user).select_related('user')


class ChangePasswordView(APIView):
    """POST /api/auth/change-password/ {old_password, new_password}"""
    permission_classes = (IsAuthenticated,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = 'password'

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save(update_fields=['password'])
        return Response({'detail': 'Mot de passe modifié.'})


class LogoutView(APIView):
    """POST /api/auth/logout/ {refresh} — invalide le refresh token (nécessite l'app token_blacklist)."""
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        try:
            token = RefreshToken(request.data.get('refresh', ''))
            if hasattr(token, 'blacklist'):
                token.blacklist()
        except Exception:
            pass  # jeton déjà invalide : l'objectif (être déconnecté) est atteint
        return Response(status=status.HTTP_205_RESET_CONTENT)


class DeleteAccountView(APIView):
    """DELETE /api/auth/delete-account/ {password} — supprime le compte et ses données (CASCADE)."""
    permission_classes = (IsAuthenticated,)
    throttle_classes = (ScopedRateThrottle,)
    throttle_scope = 'password'

    def delete(self, request):
        password = request.data.get('password', '')
        if not request.user.check_password(password):
            return Response({'detail': 'Mot de passe incorrect.'}, status=status.HTTP_400_BAD_REQUEST)
        request.user.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)