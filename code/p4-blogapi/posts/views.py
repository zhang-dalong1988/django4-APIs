from django.contrib.auth import get_user_model
from rest_framework import viewsets  # 新增
from rest_framework.permissions import IsAdminUser  # 新增

from .models import Post
from .permissions import IsAuthorOrReadOnly
from .serializers import PostSerializer, UserSerializer


class PostViewSet(viewsets.ModelViewSet):  # 新增
    permission_classes = (IsAuthorOrReadOnly,)
    queryset = Post.objects.all()
    serializer_class = PostSerializer


class UserViewSet(viewsets.ModelViewSet):  # 新增
    permission_classes = [IsAdminUser]  # 新增
    queryset = get_user_model().objects.all()
    serializer_class = UserSerializer
