# 第 6 章：博客 API

本书的主要项目是一个使用 Django REST Framework 全套功能的博客 API。它将包含用户、权限，并允许完整的 CRUD（创建-读取-更新-删除）功能。我们还将探索视图集、路由器和文档。

在本章中，我们将构建基本的 API 部分。就像我们的图书馆和 Todo API 一样，我们从传统的 Django 开始，然后添加 Django REST Framework。主要区别是我们将使用自定义用户模型，并从一开始就支持 CRUD 操作，正如我们将看到的，Django REST Framework 使这变得非常无缝。

## 初始设置

我们的设置与之前相同。导航到代码目录，在其中为这个项目创建一个名为 blogapi 的目录。然后在新的虚拟环境中安装 Django，并创建一个名为 django_project 的新 Django 项目。

```shell
# Windows

> cd onedrive\desktop\code
> mkdir blogapi
> cd blogapi
> python -m venv .venv
> .venv\Scripts\Activate.ps1
> (.venv) > python -m pip install django~=4.0.0
> (.venv) > django-admin startproject django_project .

# macOS

% cd desktop/desktop/code
% mkdir blogapi
% cd blogapi
% python3 -m venv .venv
% source .venv/bin/activate
(.venv) % python3 -m pip install django~=4.0.0
(.venv) % django-admin startproject django_project .
```

运行命令 `python manage.py runserver`，它应该会在 http://127.0.0.1:8000/ 显示 Django 欢迎页面。

终端 shell 可能会显示一条消息，抱怨您有 18 个未应用的迁移。我们故意不运行 migrate，因为我们将使用自定义用户模型，并希望等到配置完成后再运行第一个 migrate 命令。

## .gitignore

在项目中尽早且经常使用 Git 总是一个好主意。它让开发者能够跟踪项目随时间的进展，并识别可能出现的任何错误。让我们初始化一个新的 Git 仓库并检查其状态。

(.venv) > git init
(.venv) > git status

.venv 文件应该会出现，我们不希望它在源代码控制中，因此使用文本编辑器在项目目录中的 manage.py 文件旁边创建一个.gitignore 文件。为.venv 添加一行，这样 Git 就会忽略它。

.gitignore

```
.venv/
```

然后再次运行 git status 以确认.venv 不再出现，添加我们当前的工作，并创建第一个 Git 提交。

```shell
(.venv) > git status
(.venv) > git add -A
(.venv) > git commit -m "initial commit"
```

## 自定义用户模型

添加自定义用户模型是一个可选但推荐的下一步。即使您没有计划使用它，现在采取几个步骤也为将来在项目中利用它留下了可能性。

为此，首先创建一个名为 accounts 的新应用。

```shell
(.venv) > python manage.py startapp accounts
```

然后将其添加到我们的 INSTALLED_APPS 配置中，以便 Django 知道它的存在。

```python
# django_project/settings.py

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Local
    "accounts.apps.AccountsConfig", # new
]
```

在 accounts/models.py 中定义一个名为 CustomUser 的自定义用户模型，通过扩展 AbstractUser 并暂时添加一个字段 name。我们还将添加一个`__str__` 方法，以在管理界面和其他地方返回用户的电子邮件地址。

```python
# accounts/models.py

from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
name = models.CharField(null=True, blank=True, max_length=100)
```

最后一步是更新 settings.py 中的 AUTH_USER_MODEL 配置，它隐式设置为 auth.User，将其改为 accounts.CustomUser。这可以添加到文件的底部。

```python
# django_project/settings.py

AUTH_USER_MODEL = "accounts.CustomUser" # new
```

现在我们可以为模型更改运行 makemigrations，运行 migrate 来初始化数据库，并运行 createsuperuser 来创建超级用户账户，以便我们可以查看管理界面。确保为您的自定义用户包含电子邮件。

```shell
(.venv) > python manage.py makemigrations
(.venv) > python manage.py migrate
(.venv) > python manage.py createsuperuser
```

然后使用 runserver 命令启动 Django 的内部 Web 服务器：

```shell
(.venv) > python manage.py runserver
```

如果我们前往 http://127.0.0.1:8000/admin/ 的管理界面并登录，看起来缺少了什么，不是吗？

只出现了 Groups 部分。我们没有像使用默认 User 模型时通常会有的 Users。缺少的是两个东西：我们必须自定义 accounts/admin.py 来显示我们的新自定义用户模型，并创建一个名为 accounts/forms.py 的新文件，设置在创建或更改用户时使用 CustomUser。我们从 account/forms.py 开始。

```python
# accounts/forms.py

from django.contrib.auth.forms import UserCreationForm, UserChangeForm

from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm):
        model = CustomUser
        fields = UserCreationForm.Meta.fields + ("name",)

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = UserChangeForm.Meta.fields
```

在顶部，我们导入用于创建或更新用户的 UserCreationForm 和 UserChangeForm。我们还将导入 CustomUser 模型，以便将其集成到新的 CustomUserCreationForm 和 CustomUserChangeForm 类中。

完成这些后，自定义用户设置的最后一步是更新 accounts/admin.py 以正确显示新的自定义用户。

```python
# accounts/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import CustomUserCreationForm, CustomUserChangeForm
from .models import CustomUser

class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    list_display = [
        "email",
        "username",
        "name",
        "is_staff",
    ]
    # 编辑用户时显示的字段集,在原有字段基础上添加 name 字段
    fieldsets = UserAdmin.fieldsets + ((None, {"fields": ("name",)}),)
    # 创建新用户时显示的字段集,在原有字段基础上添加 name 字段
    add_fieldsets = UserAdmin.add_fieldsets + ((None, {"fields": ("name",)}),)

admin.site.register(CustomUser, CustomUserAdmin)
```

我们完成了。如果您重新加载管理页面，现在它会显示 Users。

如果您点击 Users，您也可以看到我们的超级用户在那里。

## Posts 应用

是时候为我们的博客创建一个专用应用了。命名总是很棘手，虽然很容易添加一个名为 blog 的新应用和一个名为 Blog 的相关模型，但这很少这样做，因为 Django 中的多个区域会在应用和模型名称后添加 s，而"blogs"看起来不太好。因此，更常见的做法是将博客应用称为 posts 之类的名称，相关的数据库模型简单地称为 Post。这就是我们在这里要做的。

按 Control+c 停止本地服务器，然后使用管理命令 startapp 创建新的 posts 应用。

```shell
(.venv) > python manage.py startapp posts
```

然后立即更新 django_project/settings.py 文件中的 INSTALLED_APPS，以免我们忘记。

```python
# django_project/settings.py

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # Local
    "accounts.apps.AccountsConfig",
    "posts.apps.PostsConfig", # new
]
```

## Post 模型

我们的博客 Post 数据库模型将有五个字段：author、title、body、created_at 和 updated_at。我们还将导入 Django 的设置，以便在 author 字段中引用 AUTH_USER_MODEL。我们还将添加一个**str**方法作为一般最佳实践。

```python
# posts/models.py

from django.conf import settings
from django.db import models

class Post(models.Model):
    title = models.CharField(max_length=50)
    body = models.TextField()
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
```

这看起来很简单。现在通过首先使用 makemigrations posts 命令创建新的迁移文件，然后运行 migrate 来同步数据库与我们的模型更改，从而更新我们的数据库。

```shell
(.venv) > python manage.py makemigrations posts
(.venv) > python manage.py migrate
```

很好！我们想在 Django 的管理应用中查看我们的数据，所以我们将快速更新 posts/admin.py 如下。

```python
# posts/admin.py

from django.contrib import admin

from .models import Post

admin.site.register(Post)
```

使用 `python manage.py runserver` 再次启动本地 Web 服务器，并访问管理界面查看我们的工作效果。

Admin Posts
Admin Posts

这是我们的 Posts 应用！点击 Posts 旁边的 "+ Add" 按钮并创建一个新的博客文章。在 "Author" 旁边将有一个下拉菜单，其中包含您的超级用户账户（我的叫 wsv）。确保选择了作者，添加标题，添加正文内容，然后点击 "Save" 按钮。

Admin add blog post
Admin add blog post

您将被重定向到 Posts 页面，该页面显示所有现有的博客文章。

Admin blog posts
Admin blog posts

## 测试

我们已经编写了新代码，所以是时候进行测试了。这些测试被添加到使用 startapp 命令创建的现有 posts/tests.py 文件中。

在文件顶部导入 get_user_model()来引用我们的 User，以及 TestCase 和 Post 模型。然后创建一个名为 BlogTests 的类，包含设置数据和目前的一个测试 test_post_model，该测试检查 Post 模型上的字段以及其**str**方法。

```python
# posts/tests.py

from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Post


class BlogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="testuser",
            email="test@email.com",
            password="secret",
        )

        cls.post = Post.objects.create(
            author=cls.user,
            title="A good title",
            body="Nice body content",
        )

    def test_post_model(self):
        self.assertEqual(self.post.author.username, "testuser")
        self.assertEqual(self.post.title, "A good title")
        self.assertEqual(self.post.body, "Nice body content")
        self.assertEqual(str(self.post), "A good title")
```

为了确认我们的测试正在工作，使用 Control+c 退出本地服务器并运行我们的测试。

```shell
(.venv) > python manage.py test
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
.

---

Ran 1 test in 0.105s

OK
Destroying test database for alias 'default'...
```

我们现在完成了 API 的常规 Django 部分。我们真正需要的只是一个模型和数据库中的一些数据。现在是时候添加 Django REST Framework 来处理将我们的模型数据转换为 API 了。

## Django REST Framework

正如我们之前看到的，Django REST Framework 负责将我们的数据库模型转换为 RESTful API 的繁重工作。这个过程有三个主要步骤：

- urls.py 文件用于 URL 路由
- serializers.py 文件用于将数据转换为 JSON
- views.py 文件用于为每个 API 端点应用逻辑

在命令行上使用 pip 安装 Django REST Framework。

```shell
(.venv) > python -m pip install djangorestframework~=3.13.0
```

然后将其添加到我们的 django_project/settings.py 文件的 INSTALLED_APPS 部分。明确设置我们的权限也是一个好主意。默认情况下，Django REST Framework 配置为 AllowAny 以便在本地开发中使用，但这远非安全。我们将在下一章中更新此权限设置。

```python
# django_project/settings.py

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # 3rd-party apps
    "rest_framework", # new

    # Local
    "accounts.apps.AccountsConfig",
    "posts.apps.PostsConfig",
]

REST_FRAMEWORK = { # new
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
}
```

现在我们需要创建我们的 URLs、视图和序列化器。

## URL 配置

让我们从端点实际位置的 URL 路由开始。使用第二行的 include 导入和我们 posts 应用的新 api/v1/ 路由更新项目级 urls.py 文件。

```python
# django_project/urls.py

from django.contrib import admin
from django.urls import path, include # new

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include("posts.urls")), # new
]
```

始终对您的 API 进行版本控制是一个好习惯，因为当您进行重大更改时，API 的各种使用者可能需要一些时间才能更新。这样，您可以在一段时间内支持 API 的 v1 版本，同时也推出新的、更新的 v2 版本，避免破坏依赖于您的 API 后端的其他应用。

请注意，由于我们目前唯一的应用是 posts，我们可以直接在这里包含它。如果我们在一个项目中有多个应用，创建一个专用的 api 应用然后将所有其他 API url 路由包含到其中可能更有意义。但对于像这样的基本项目，我更喜欢避免仅用于路由的 api 应用。如果需要，我们总是可以稍后添加一个。

接下来创建一个新的 posts/urls.py 文件并添加以下代码：

```python
# posts/urls.py

from django.urls import path

from .views import PostList, PostDetail

urlpatterns = [
    path("<int:pk>/", PostDetail.as_view(), name="post_detail"),
    path("", PostList.as_view(), name="post_list"),
]
```

在文件顶部，我们导入了两个视图——PostList 和 PostDetail——我们将在下一节中编写它们，但它们对应于空字符串""处的所有博客文章列表，这意味着在 api/v1/。各个详细文章将位于其主键 pk 处，因此第一篇博客文章将位于 api/v1/1/，第二篇位于 api/v1/2/，依此类推。到目前为止，这些都是标准的 Django 内容。

## 序列化器

现在是我们的序列化器。使用文本编辑器创建一个新的 posts/serializers.py 文件。序列化器不仅将数据转换为 JSON，还可以指定要包含或排除的字段。在我们的情况下，我们将包含 Django 自动添加到数据库模型的 id 字段，但我们将通过不在字段中包含 updated_at 字段来排除它。

在我们的 API 中如此轻松地包含/排除字段的能力是一个了不起的功能。通常情况下，底层数据库模型的字段远多于需要公开的字段。Django REST Framework 强大的序列化器类使控制这一点变得极其简单。

```python
# posts/serializers.py

from rest_framework import serializers

from .models import Post

class PostSerializer(serializers.ModelSerializer):
    class Meta:
        fields = (
            "id",
            "author",
            "title",
            "body",
            "created_at",
        )
        model = Post
```

在文件顶部，我们导入了 Django REST Framework 的序列化器类和我们自己的模型。然后我们创建了一个 PostSerializer 并添加了一个 Meta 类，在其中我们指定了要包含的字段并明确设置了要使用的模型 Post。有许多方法可以自定义序列化器，但对于常见用例（如基本博客），这就是我们所需要的全部。

## 视图

最后一步是创建我们的视图。Django REST Framework 有几个有用的通用视图。我们已经在 Library 和 Todos API 中使用了 ListAPIView 来创建只读端点集合，本质上是所有模型实例的列表。在 Todos API 中，我们使用 RetrieveAPIView 作为只读单一端点，这类似于传统 Django 中的详细视图。

对于我们的博客 API，我们希望将所有可用的博客文章列为读写端点，这意味着使用 ListCreateAPIView，它类似于我们之前使用的 ListAPIView，但允许写入，因此允许 POST 请求。我们还希望使各个博客文章可以被读取、更新或删除。确实，有一个内置的通用 Django REST Framework 视图专门用于此目的：RetrieveUpdateDestroyAPIView。这就是我们在这里要使用的。

按如下方式更新 posts/views.py 文件。

```python
# posts/views.py

from rest_framework import generics

from .models import Post
from .serializers import PostSerializer

class PostList(generics.ListCreateAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer

class PostDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
```

在文件顶部，我们从 Django REST Framework 导入 generics 以及我们的模型和序列化器文件。然后我们创建两个视图：PostList 使用通用的 ListCreateAPIView，而 PostDetail 使用 RetrieveUpdateDestroyAPIView。

令人惊讶的是，我们所要做的就是更新我们的通用视图来根本改变给定 API 端点的行为。这就是使用像 Django REST Framework 这样功能齐全的框架的优势：所有这些功能都是可用的、经过测试的，并且可以正常工作。作为开发者，我们不必在这里重新发明轮子。

呼。我们的 API 现在已经完成，我们真的不需要自己编写太多代码。我们将在接下来的章节中对我们的 API 进行额外的改进，但值得赞赏的是，它已经执行了我们想要的基本列表和 CRUD 功能。是时候使用 Django REST Framework 的可浏览 API 来测试一下了。

## 可浏览 API

启动本地服务器与我们的 API 交互。

```shell
(.venv) > python manage.py runserver
```

然后转到 http://127.0.0.1:8000/api/v1/ 查看 Post List 端点。

API Post List
API Post List

该页面以 JSON 格式展示了我们的博客文章列表——目前只有一篇文章。可以看到，该端点同时支持 GET 和 POST 方法。文章的 id 为 1，表示这是第一篇博客文章，作者字段也显示为 1，这是因为我们使用了第一个创建的超级用户账户。在实际应用中，显示用户名或要求显示完整姓名会更加理想。

序列化器功能强大，可以灵活自定义输出内容并设置各种限制条件。Django REST Framework 文档中提供了丰富的配置选项，同时明确指出："REST Framework 不会尝试在 select_related 和 prefetch_related 方面自动优化传递给序列化器的查询集，因为这样的自动化处理过于复杂。"在大型网站中，序列化器通常需要根据性能需求进行专门的优化调整。

与之前的博客 API 不同，我们现在拥有了一个用于显示单篇文章详情的模型实例端点。让我们在 Web 浏览器中访问 http://127.0.0.1:8000/api/v1/1/ 来验证该端点是否正常工作。

API Post Detail
API Post Detail

您可以在标题中看到支持 GET、PUT、PATCH 和 DELETE，但不支持 POST。实际上，您可以使用下面的 HTML 表单进行更改，甚至使用红色的"DELETE"按钮删除实例。

让我们试试看。在标题末尾添加额外的文本 (edited) 来更新我们的标题。然后点击 "PUT" 按钮。

API Post Detail edited
API Post Detail edited

通过点击页面顶部的链接或直接导航到 http://127.0.0.1:8000/api/v1/ 返回 Post List 视图，您也可以在那里看到更新的文本。

API Post List edited
API Post List edited

## CORS

由于我们的 API 很可能会在另一个域上被使用，我们应该配置 CORS 并设置哪些域可以访问。正如我们在之前的 Todo API 中看到的，这个过程很简单。首先，我们用 Control+c 停止本地 Web 服务器并安装第三方包 django-cors-headers。

```shell
(.venv) > python -m pip install django-cors-headers~=3.10.0
```

然后我们将 corsheaders 添加到 INSTALLED_APPS，将 CorsMiddleware 添加到 MIDDLEWARE 设置，并创建一个 CORS_ALLOWED_ORIGINS 列表。按如下方式更新 settings.py 文件来完成这三项操作：

```python
# django_project/settings.py

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # 3rd party
    "rest_framework",
    "corsheaders", # new

    # Local
    "accounts.apps.AccountsConfig",
    "posts.apps.PostsConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware", # new
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# new

CORS_ORIGIN_WHITELIST = (
    "http://localhost:3000",
    "http://localhost:8000",
)
```

如果我们的 API 与表单一起使用，通过设置 CSRF_TRUSTED_ORIGINS 来允许来自前端的特定跨域请求是一个好主意。我们可以在 settings.py 中的 CORS_ORIGIN_WHITELIST 部分之后执行此操作。现在我们将其设置为本地端口 3000，这是 React 使用的端口，不过我们可以根据前端的需要在将来轻松更改端口。

```python
# django_project/settings.py

CSRF_TRUSTED_ORIGINS = ["http://localhost:3000"] # new
```

作为最后一步，将我们的博客工作提交到 Git。

```shell
(.venv) > git status
(.venv) > git add -A
(.venv) > git commit -m "Blog API setup"
```

## 总结

就是这样！我们故意重复了之前示例中的几个步骤，这样创建新 Django 项目然后创建其 API 的模式应该开始感觉更加熟悉。模型是纯传统的 Django，但 URL、视图和序列化器都来自 DRF。我们为 API 添加了详细端点，并开始探索序列化器的强大功能。

此时博客 API 对于本地使用是完全功能性的，但是有一个大问题：任何人都可以更新或删除现有的博客文章！换句话说，我们没有任何权限设置。在下一章中，我们将学习如何应用权限来保护我们的 API。
