from rest_framework import viewsets

from .models import Article
from .serializers import ArticleSerializer


class ArticleViewSet(viewsets.ModelViewSet):
    queryset = Article.objects.all()
    serializer_class = ArticleSerializer
    # Everything ModelViewSet offers except PUT: updates are partial only.
    http_method_names = ['get', 'post', 'patch', 'delete', 'head', 'options']
