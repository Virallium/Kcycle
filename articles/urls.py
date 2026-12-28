from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ArticlesViewset, CategoriesViewset, SectionViewset

router = DefaultRouter()
router.register('articles', ArticlesViewset, basename='article')
router.register('categories', CategoriesViewset, basename='categorie')
router.register('sections', SectionViewset, basename='section')

urlpatterns = [path('', include(router.urls))]