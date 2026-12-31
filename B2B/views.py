from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from .models import Partenaire, Programme, Sponsorisation
from .serializers import (
	PartenairesSerializer,
	ProgrammeSerializer,
	SponsorisationSerializer,
)
from rest_framework.exceptions import ValidationError
from .models import PartenaireDocument
from .serializers import PartenaireDocumentSerializer

class DocumentViewSet(viewsets.ModelViewSet):
    serializer_class = PartenaireDocumentSerializer
    permission_classes = (IsAuthenticated,)
    http_method_names = ('get', 'post', 'delete')

    def get_queryset(self):
        return PartenaireDocument.objects.filter(partenaire__user=self.request.user)

    def perform_create(self, serializer):
        p = Partenaire.objects.filter(user=self.request.user).first()
        if not p:
            raise ValidationError("Faites d'abord votre demande de partenariat.")
        serializer.save(partenaire=p)

class PartenairesViewSet(viewsets.ModelViewSet):
	serializer_class = PartenairesSerializer
	permission_classes = (IsAuthenticated,)

	def get_queryset(self):
		return Partenaire.objects.filter(user=self.request.user)

	def perform_create(self, serializer):
		serializer.save(user=self.request.user)


class ProgrammeViewSet(viewsets.ReadOnlyModelViewSet):
	queryset = Programme.objects.all()
	serializer_class = ProgrammeSerializer
	permission_classes = (IsAuthenticated,)


class SponsorisationViewSet(viewsets.ModelViewSet):
	serializer_class = SponsorisationSerializer
	permission_classes = (IsAuthenticated,)

	def get_queryset(self):
		return Sponsorisation.objects.filter(
			partenaire__user=self.request.user
		).select_related('partenaire', 'programme')
