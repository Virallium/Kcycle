from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Reception
from .serializers import ReceptionSerializer


class ReceptionViewSet(viewsets.ReadOnlyModelViewSet):
	serializer_class = ReceptionSerializer
	permission_classes = (IsAuthenticated,)

	def get_queryset(self):
		return (Reception.objects.filter(user=self.request.user)
				.select_related('notification')
				.order_by('-Date_reception'))          # les plus récentes d'abord

	@action(detail=False, methods=('get',), url_path='unread-count')
	def unread_count(self, request):
		n = Reception.objects.filter(user=request.user, is_read=False).count()
		return Response({'count': n})

	@action(detail=False, methods=('post',), url_path='mark-all-read')
	def mark_all_read(self, request):
		Reception.objects.filter(user=request.user, is_read=False).update(is_read=True)
		return Response(status=status.HTTP_204_NO_CONTENT)
