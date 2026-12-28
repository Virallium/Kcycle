from django.shortcuts import render
from rest_framework import viewsets
from .models import Section, Categories, Article
from .serializers import ArticleSerializer,CategorieSerializer, SectionSerializer
from rest_framework.permissions import IsAuthenticated

class ArticlesViewset(viewsets.ModelViewSet):
    queryset=Article.objects.all()
    serializer_class= ArticleSerializer
    permission_classes= [IsAuthenticated]
    
class SectionViewset(viewsets.ModelViewSet):
    queryset=Section.objects.all()
    serializer_class=SectionSerializer
    permission_classes=[IsAuthenticated]
    
class CategoriesViewset(viewsets.ModelViewSet):
    queryset=Categories.objects.all()
    serializer_class=CategorieSerializer
    permission_classes=[IsAuthenticated]

