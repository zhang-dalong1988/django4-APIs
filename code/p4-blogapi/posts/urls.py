from django.urls import path

# from .views import PostList, PostDetail, UserList, UserDetail  # 新增
# from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import UserViewSet, PostViewSet

router = SimpleRouter()
router.register("users", UserViewSet, basename="users")
router.register("", PostViewSet, basename="posts")

urlpatterns = router.urls
# urlpatterns = [
#     path("users/", UserList.as_view()),  # 新增
#     path("users/<int:pk>/", UserDetail.as_view()),  # 新增
#     path("<int:pk>/", PostDetail.as_view(), name="post_detail"),
#     path("", PostList.as_view(), name="post_list"),
# ]
