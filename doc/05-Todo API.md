# Chapter 5: Todo API

在本章中,我们将构建和部署一个 Todo API 后端,它包含一个用于所有待办事项的列表 API 端点,以及每个单独待办事项的专用端点。我们还将学习跨源资源共享(CORS),这是当部署的后端需要与前端通信时必需的安全功能。虽然我们已经创建了第一个 API 并回顾了 HTTP 和 REST 的抽象工作原理,但你可能还是不太"完全"理解它们是如何组合在一起的。在这两章结束时,你就会明白了。

## Single Page Apps (SPAs)

SPA 是 iOS 或 Android 移动应用的必备架构，也是基于 React、Vue、Angular 等 JavaScript 前端框架构建 Web 应用的主流选择。

采用 SPA 架构具有诸多优势。开发者可以专注于各自的专业领域——通常是前端或后端，很少有人能同时精通两个领域。这种架构允许使用针对特定任务优化的测试和构建工具，因为 Django 项目的构建、测试和部署流程与 React 等 JavaScript 项目存在本质差异。强制性的前后端分离还能有效消除耦合风险，确保前端变更不会影响后端功能的稳定性。

对于大型团队而言，SPA 架构极为合理，因为团队本身就具备天然的分工基础。即使在小型团队中，采用 SPA 方法的成本也相对可控。前后端分离的主要挑战在于开发者需要掌握两个技术领域的专业知识。尽管 Django 生态系统已相对成熟稳定，但前端技术栈仍在快速演进中。对于独立开发者而言，需要权衡专用 JavaScript 前端带来的复杂性是否物有所值，或者考虑使用 htmx 等现代工具在现有 Django 模板基础上增强交互性是否更为实用。

## Initial Set Up

构建 Django API 的第一步是安装 Django,然后在其基础上添加 Django REST Framework。首先,从命令行进入桌面上的代码目录,并创建一个名为 todo 的文件夹。

```shell
# Windows

> cd onedrive\desktop\code
> mkdir todo && cd todo

# macOS

% cd desktop/desktop/code
% mkdir todo && cd todo
```

然后执行创建新虚拟环境、激活环境以及安装 Django 的标准步骤。

```shell
# Windows

> python -m venv .venv
> .venv\Scripts\Activate.ps1
> (.venv) > python -m pip install django~=4.0.0

# macOS

% python3 -m venv .venv
% source .venv/bin/activate
(.venv) % python3 -m pip install django~=4.0.0
```

现在 Django 已经安装完成,我们应该从创建一个名为 django_project 的传统 Django 项目开始,在其中添加一个名为 todos 的应用程序,然后迁移初始数据库。

```shell
(.venv) > django-admin startproject django_project .
(.venv) > python manage.py startapp todos
(.venv) > python manage.py migrate
```

在 Django 中,我们总是需要将新创建的应用添加到 INSTALLED_APPS 配置中。现在打开 django_project/settings.py 文件,将 todos 应用添加到已安装应用列表的底部。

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
    "todos.apps.TodosConfig", # new
]
```

现在在命令行运行 python manage.py runserver 并在浏览器中访问 http://127.0.0.1:8000/ ,你就能看到我们的项目已经成功安装。我们可以继续下一步了。

## .gitignore

由于我们将使用 Git 进行源代码控制,因此在早期创建 .gitignore 文件来指定不需要跟踪的文件非常重要。这包括我们新创建的虚拟环境 .venv。要解决这个问题,请使用文本编辑器创建一个名为 .gitignore 的新文件,并添加一行 .venv。

```
.venv/
```

然后让我们为项目初始化一个新的 Git 仓库，并运行 git status 来确认 .venv 文件没有出现。我们还可以通过 git add -A 添加所有设置工作，并编写第一个提交消息。

```shell
(.venv) > git status
(.venv) > git add -A
(.venv) > git commit -m "initial commit"
```

## 模型

接下来是在 todos 应用中定义 Todo 数据库模型。我们将保持简单，只有两个字段：title 和 body。

```python
# todos/models.py

from django.db import models

class Todo(models.Model):
    title = models.CharField(max_length=200)
    body = models.TextField()

    def __str__(self):
        return self.title
```

我们在顶部导入 models，然后对其进行子类化以创建我们自己的 Todo 模型。还添加了一个 **str** 方法，为每个未来的模型实例提供人类可读的名称。

由于我们已经更新了模型，现在是时候进行 Django 的两步操作了：创建新的迁移文件，然后每次将数据库与更改同步。在命令行中输入 Control+c 停止本地服务器。然后运行 makemigrations 命令。

```shell
(.venv) > python manage.py makemigrations todos
Migrations for 'todos':
todos/migrations/0001_initial.py - Create model Todo
```

然后运行 migrate 命令。

```shell
(.venv) > python manage.py migrate
Operations to perform:
Apply all migrations: admin, auth, contenttypes, sessions, todos
Running migrations:
Applying todos.0001_initial... OK
```

添加我们想要为其创建迁移文件的特定应用是可选的——我们可以只输入 python manage.py makemigrations——但这是一个值得采用的最佳实践。迁移文件是调试应用程序的绝佳方式，你应该努力为每个小的更改创建一个迁移文件。如果我们在两个不同的应用中更新了模型，然后运行 python manage.py makemigrations，生成的单个迁移文件将包含两个应用的数据。这只会让调试变得更困难。尽量保持迁移文件尽可能小。

现在我们可以使用内置的 Django 管理应用来与数据库交互。如果我们直接进入管理界面，我们的 Todos 应用不会出现。我们需要通过 todos/admin.py 文件显式添加它。在此过程中，我们可以创建一个使用 list_display 的 TodoAdmin 类，这样我们的两个模型字段 title 和 body 都将可见。

```python
# todos/admin.py

from django.contrib import admin

from .models import Todo

class TodoAdmin(admin.ModelAdmin):
    list_display = (
    "title",
    "body",
)

admin.site.register(Todo, TodoAdmin)
```

就是这样！现在我们可以创建一个超级用户账户来登录管理界面。

```shell
(.venv) > python manage.py createsuperuser
```

使用 python manage.py runserver 再次启动本地服务器，并导航到 http://127.0.0.1:8000/admin/ 的管理部分。登录并点击 Todos 旁边的"+ Add"。创建 3 个新的待办事项，确保为每个都添加标题和正文。我的看起来是这样的：

- 1st todo ------- learn django properly.
- second item ---- learn Python properly.
- lear HTTP ------ it`s important.

## 测试

没有测试的代码是不完整的，所以我们现在应该为我们的 Todo 模型添加一些测试。我们将使用 Django 的 TestCase 创建一个测试数据库，并使用 setUpTestData 为我们的 TodoModelTest 类创建测试数据。我们想要确认标题和正文按预期显示，以及模型上的 **str** 方法。

打开 todos/tests.py 文件并填入以下内容：

```python
# todos/tests.py

from django.test import TestCase

from .models import Todo

class TodoModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.todo = Todo.objects.create(
        title="First Todo",
        body="A body of text here"
    )

    def test_model_content(self):
        self.assertEqual(self.todo.title, "First Todo")
        self.assertEqual(self.todo.body, "A body of text here")
        self.assertEqual(str(self.todo), "First Todo")
```

通过在命令行中输入 Control+c 确保本地服务器没有运行，然后使用 python manage.py test 命令运行测试。

```shell
(.venv) > python manage.py test
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
..

---

Ran 1 tests in 0.002s

OK
Destroying test database for alias 'default'...
```

实际上，我们的 Todo API 的传统 Django 部分到此就完成了！由于我们不打算为这个项目构建网页，我们所需要的只是一个模型，Django REST Framework 将处理其余的工作。

## Django REST Framework

要添加 Django REST Framework，请通过输入 Control+c 停止本地服务器，然后使用 Pip 安装它。

```shell
(.venv) > python -m pip install djangorestframework~=3.13.0
```

然后将 rest_framework 添加到我们的 INSTALLED_APPS 设置中，就像任何其他第三方应用程序一样。我们还想开始配置 Django REST Framework 的特定设置，这些设置都存在于一个名为 REST_FRAMEWORK 的配置中，可以添加到文件的底部。

首先，让我们明确地将权限设置为 AllowAny，这允许无限制访问，无论请求是否经过身份验证。在生产环境中，API 权限受到严格控制，但出于学习目的，我们现在将使用 AllowAny。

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
    "rest_framework", # new
    # Local
    "todos.apps.TodosConfig",
]

REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
}
```

Django REST Framework 拥有一套详尽的隐式默认配置。你可以在[这里](https://www.django-rest-framework.org/api-guide/settings/)查看完整列表。[AllowAny](https://www.django-rest-framework.org/api-guide/permissions/#allowany) 就是其中之一，这意味着当我们如上所述明确设置它时，效果与不设置 DEFAULT_PERMISSION_CLASSES 配置完全相同。

掌握这些默认配置需要时间。在本书的学习过程中，我们将逐步熟悉其中的许多配置。需要记住的关键点是，这些隐式默认配置的设计初衷是让开发人员能够在本地开发环境中快速上手。然而，就像传统 Django 一样，Django REST Framework 的默认配置并不适用于生产环境。在部署之前，我们通常需要在项目开发过程中对这些配置进行调整。

现在，Django REST Framework 已经安装完成。接下来该做什么呢？与前面章节中同时构建网页和 API 的 Library 项目不同，这里我们专注于构建 API。因此，我们无需创建任何模板文件或传统的 Django 视图。由于这个项目采用 API 优先的设计理念，创建单独的 apis 应用也可以说是不必要的。虽然 Django 在项目结构方面提供了很多指导原则，但最终还是由开发人员决定如何组织他们的应用。这对新手来说是一个常见的困惑点，但通过构建具有不同应用结构的多个项目，你会更清楚地认识到应用只是开发人员的组织工具。只要将应用添加到 INSTALLED_APPS 并使用正确的导入结构，它们几乎可以在任何配置中正常工作。

要将现有的数据库模型转换为 Web API，我们需要更新 URL 配置、添加 Django REST Framework 视图并创建序列化器。让我们开始吧！

## URLs

我喜欢首先从 URL 开始，因为它们是我们 API 端点的入口点。从位于 django_project/urls.py 的 Django 项目级文件开始。我们将在第二行导入 include，并在 api/ 路径上为我们的 todos 应用添加一个路由。将所有 API 端点放在一致的路径（如 api/）上是一个好主意，以防你以后决定添加传统的 Django 网页。

```python
# django_project/urls.py

from django.contrib import admin
from django.urls import path, include # new

urlpatterns = [
path("admin/", admin.site.urls),
path("api/", include("todos.urls")), # new
]
```

接下来使用文本编辑器创建一个应用级的 todos/urls.py 文件，并添加以下代码：

```python
# todos/urls.py

from django.urls import path

from .views import ListTodo, DetailTodo

urlpatterns = [
    path("<int:pk>/", DetailTodo.as_view(), name="todo_detail"),
    path("", ListTodo.as_view(), name="todo_list"),
]
```

请注意，我们在这里引用了两个尚未创建的视图：ListTodo 和 DetailTodo。但路由现在已经完成。在空字符串 `""` 处将有所有待办事项的列表，换句话说在 `api/` 处，每个单独的待办事项将在其主键 `pk` 处可用，这是 Django 在每个数据库表中自动设置的值。第一个条目是 1，第二个是 2，依此类推。因此，我们的第一个待办事项最终将位于 API 端点 `api/1/`，第二个在 `api/2/`，依此类推。

## 序列化器

让我们回顾一下到目前为止的进展。我们从一个传统的 Django 项目开始，添加了一个专用应用，配置了我们的数据库模型，并添加了初始数据。然后我们安装了 Django REST Framework 并创建了一个 api 应用，我们刚刚为其配置了 URL。还有两个步骤：序列化器和视图。让我们从序列化器开始，它将我们的模型数据转换为将在我们所需 URL 处输出的 JSON。创建一个名为 todos/serializers.py 的新文件，并使用以下代码更新它。

```python
# todos/serializers.py

from rest_framework import serializers

from .models import Todo

class TodoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Todo
        fields = (
            "id",
            "title",
            "body",
        )
```

在顶部，我们从 Django REST Framework 导入了 serializers 以及我们的 Todo 数据库模型。然后我们将 ModelSerializer 扩展为一个名为 TodoSerializer 的新类。这里的格式与我们在 Django 本身中创建模型类或表单的方式非常相似。我们指定要使用哪个模型以及我们想要公开的特定字段。请记住，id（类似于 pk）是由 Django 自动创建的，所以我们不必在 Todo 模型中定义它，但我们将在每个待办事项的单独详细视图中显示它。就是这样！Django REST Framework 将神奇地将我们的数据转换为 JSON，公开来自我们 Todo 模型的 id、title 和 body 字段。

id 和 pk 之间有什么区别？它们都指向 ORM 自动添加到 Django 模型的字段。id 是 Python 标准库中的内置函数，而 pk 来自 Django 本身。Django 中的通用基于类的视图（如 DetailView）期望传递一个名为 pk 的参数，而在模型字段上，通常简单地引用 id。

我们需要做的最后一件事是配置一个 views.py 文件来配合我们的序列化器和 URL。

## 视图

我们将在这里使用两个 DRF 通用视图：[ListAPIView](https://www.django-rest-framework.org/api-guide/generic-views/#listapiview) 用于显示所有待办事项，[RetrieveAPIView](https://www.django-rest-framework.org/api-guide/generic-views/#retrieveapiview) 用于显示单个模型实例。

更新 todos/views.py 文件如下：

```python
# todos/views.py

from rest_framework import generics

from .models import Todo
from .serializers import TodoSerializer

class ListTodo(generics.ListAPIView):
    queryset = Todo.objects.all()
    serializer_class = TodoSerializer

class DetailTodo(generics.RetrieveAPIView):
    queryset = Todo.objects.all()
    serializer_class = TodoSerializer
```

在顶部，我们导入了 Django REST Framework 的通用视图、我们的 Todo 模型和刚刚创建的 TodoSerializer。回想一下我们的 todos/urls.py 文件，我们有两个路由，因此有两个不同的视图。一个名为 ListTodo 的新视图继承了 ListAPIView，而 DetailTodo 继承了 RetrieveAPIView。

敏锐的读者会注意到这里的代码有一些冗余。我们基本上为每个视图重复了 queryset 和 serializer_class，即使扩展的通用视图不同。在本书的后面，我们将学习视图集和路由器，它们解决了这个问题，并允许我们用更少的代码创建相同的 API 视图和 URL。

但现在我们完成了！我们的 API 已经准备好使用了。

## 可浏览的 API

现在让我们使用 Django REST Framework 的可浏览 API 来与我们的数据交互。确保本地服务器正在运行，并导航到 http://127.0.0.1:8000/api/ 查看我们工作的 API 列表视图端点。

此页面显示了我们之前在数据库模型中创建的三个待办事项。API 端点是指用于发出请求的 URL。如果端点处有多个项目，则称为集合，而单个项目称为资源。端点和资源这两个术语经常被开发人员互换使用，但它们意味着不同的东西。

我们还为每个单独的模型创建了一个 DetailTodo 视图，应该在以下位置可见：

http://127.0.0.1:8000/api/1/。

你也可以导航到以下端点：

http://127.0.0.1:8000/api/2
http://127.0.0.1:8000/api/3

## API 测试

正如我们在上一章中看到的，Django REST Framework 包含几个用于测试我们 API 端点的辅助类。我们想要检查使用了正确的 URL，返回 200 状态码，并包含正确的内容。这次有两个页面要测试：我们所有待办事项的列表页面和在其专用端点上的单个待办事项。

使用文本编辑器打开 todos/tests.py 文件。要测试 API，我们需要在顶部导入三个新项目：来自 Django 的 reverse、来自 Django REST Framework 的 status 和来自 Django REST Framework 的 APITestCase。然后我们添加两个测试——test_api_listview 和 test_api_detailview——来检查列表和详细页面都使用正确的命名 URL，返回 200 状态码，只包含一个对象，并且响应具有所有预期的数据。这里唯一棘手的事情是，对于详细视图，我们必须传入对象的 pk。

```python
# todos/tests.py

from django.test import TestCase
from django.urls import reverse # new
from rest_framework import status # new
from rest_framework.test import APITestCase # new

from .models import Todo

class TodoModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.todo = Todo.objects.create(
        title="First Todo",
        body="A body of text here"
    )

    def test_model_content(self):
        self.assertEqual(self.todo.title, "First Todo")
        self.assertEqual(self.todo.body, "A body of text here")
        self.assertEqual(str(self.todo), "First Todo")

    def test_api_listview(self):  # new
        response = self.client.get(reverse("todo_list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Todo.objects.count(), 1)
        self.assertContains(response, self.todo)

    def test_api_detailview(self):  # new
        response = self.client.get(
              reverse("todo_detail", kwargs={"pk": self.todo.id}),
              format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Todo.objects.count(), 1)
        self.assertContains(response, "First Todo")
```

使用 python manage.py test 命令运行测试。

```shell
(.venv) > python manage.py test
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
..

---

Ran 3 tests in 0.007s

OK
Destroying test database for alias 'default'...
```

我们现在几乎完成了，但还有两个额外的考虑因素，因为我们的后端将与不同端口上的前端通信。这引发了一系列安全问题，我们现在将解决这些问题。

## CORS

跨源资源共享（CORS）是指每当客户端与托管在不同域（mysite.com vs yoursite.com）或端口（localhost:3000 vs localhost:8000）上的 API 交互时，都存在潜在的安全问题。

具体来说，CORS 要求 Web 服务器包含特定的 HTTP 标头，允许客户端确定是否以及何时应该允许跨域请求。因为我们使用的是 SPA 架构，前端在开发期间将位于不同的本地端口上，一旦部署就会位于完全不同的域上！

处理这个问题的最简单方法——也是 Django REST Framework 推荐的方法——是使用中间件，它将根据我们的设置自动包含适当的 HTTP 标头。第三方包 django-cors-headers 是 Django 社区内的默认选择，可以轻松添加到我们现有的项目中。

确保使用 Control+c 停止本地服务器，然后使用 Pip 安装 django-cors-headers。

```shell
(.venv) > python -m pip install django-cors-headers~=3.10.0
```

接下来在三个地方更新我们的 django_project/settings.py 文件：

- 将 corsheaders 添加到 INSTALLED_APPS
- 在 MIDDLEWARE 中将 CorsMiddleware 添加到 CommonMiddleWare 之上
- 在文件底部创建 CORS_ALLOWED_ORIGINS 配置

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
    "todos.apps.TodosConfig",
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

CORS_ALLOWED_ORIGINS = (
    "http://localhost:3000",
    "http://localhost:8000",
)
```

corsheaders.middleware.CorsMiddleware 出现在正确位置非常重要，因为 Django 中间件是从上到下加载的。还要注意我们已经将两个域列入白名单：localhost:3000 和 localhost:8000。前者是 React 的默认端口（如果使用该前端），后者是默认的 Django 端口。

## CSRF

正如 CORS 在处理 SPA 架构时是一个问题一样，表单也是如此。Django 带有强大的 CSRF 保护，应该添加到任何 Django 模板的表单中，但在专用的 React 前端设置中，这种保护并不是固有可用的。幸运的是，我们可以通过设置 CSRF_TRUSTED_ORIGINS 来允许来自前端的特定跨域请求。

在 settings.py 文件的底部，在 CORS_ORIGIN_WHITELIST 旁边，为 React 的默认本地端口 3000 添加这一行：

```python
# django_project/settings.py

CSRF_TRUSTED_ORIGINS = ["localhost:3000"]
```

就是这样！我们的后端现在已经完成，能够与使用端口 3000 的任何前端通信。如果我们选择的前端需要不同的端口，可以在我们的代码中轻松更新。

## Back-End API Deployment

我们将再次使用 Heroku 部署 Django API 后端。如果您还记得第 4 章中 Library API 的部署清单包括以下内容：

- 配置静态文件并安装 WhiteNoise
- 安装 Gunicorn 作为生产 Web 服务器
- 创建 requirements.txt、runtime.txt 和 Procfile 文件
- 更新 ALLOWED_HOSTS 配置

我们现在可以更快地完成这些步骤。对于静态文件，从终端 shell 创建一个新的 static 目录。

```shell
(.venv) > mkdir static
```

使用文本编辑器在 static 目录中创建一个 .keep 文件，以便 Git 能够识别它。然后安装 whitenoise 来处理生产环境中的静态文件。

```shell
(.venv) > python -m pip install whitenoise==5.3.0
```

WhiteNoise 必须在以下位置添加到 django_project/settings.py：

- 在 INSTALLED_APPS 中将 whitenoise 添加到 django.contrib.staticfiles 之上
- 在 CommonMiddleware 之上添加 WhiteNoiseMiddleware
- 指向 WhiteNoise 的 STATICFILES_STORAGE 配置

```python
# django_project/settings.py

INSTALLED_APPS = [
...
"whitenoise.runserver_nostatic", # new
"django.contrib.staticfiles",
]

MIDDLEWARE = [
"django.middleware.security.SecurityMiddleware",
"django.contrib.sessions.middleware.SessionMiddleware",
"whitenoise.middleware.WhiteNoiseMiddleware", # new
"corsheaders.middleware.CorsMiddleware",
...
]

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"] # new
STATIC_ROOT = BASE_DIR / "staticfiles" # new
STATICFILES_STORAGE =
"whitenoise.storage.CompressedManifestStaticFilesStorage" # new
```

最后运行 collectstatic 命令，以便将所有静态目录和文件编译到一个位置以用于部署目的。

```shell
(.venv) > python manage.py collectstatic
```

Gunicorn 将用作生产 Web 服务器，可以直接安装。

```shell
(.venv) > python -m pip install gunicorn~=20.1.0
```

使用文本编辑器在项目根目录中 manage.py 旁边创建一个 runtime.txt 文件。它将有一行指定在 Heroku 上运行的 Python 版本。

runtime.txt

```
python-3.10.2
```

现在在同一项目根目录位置创建一个空的 Procfile 文件。它应该包含以下单行命令：

Procfile

```
web: gunicorn django_project.wsgi --log-file -
```

我们可以用一个命令自动生成包含虚拟环境内容的 requirements.txt 文件：

```shell
(.venv) > python -m pip freeze > requirements.txt
```

最后一步是更新 django_project/settings.py 中的 ALLOWED_HOSTS 配置。访问应该限制为 localhost、127.0.0.1 和 .herokuapp.com。

```python
# django_project/settings.py

ALLOWED_HOSTS = [".herokuapp.com", "localhost", "127.0.0.1"]
```

确保将新更改添加并提交到 Git。

```shell
(.venv) > git status
(.venv) > git add -A
(.venv) > git commit -m "New updates for Heroku deployment"
```

然后通过输入命令 heroku login 登录到 Heroku 的 CLI，这将要求您在 Heroku 网站本身上验证凭据。

```shell
(.venv) > heroku login
heroku: Press any key to open up the browser to login or q to exit:
Opening browser to ...
Logging in... done
Logged in as will@wsvincent.com
```

登录后，我们需要创建一个新的 Heroku 项目。由于 Heroku 名称是唯一的，您需要想出自己的变体。我将我的命名为 wsvincent-todo。

```shell
(.venv) > heroku create wsvincent-todo
Creating ⬢ wsvincent-todo... done
https://wsvincent-todo.herokuapp.com/ | https://git.heroku.com/wsvincent-todo.git
```

将代码推送到 Heroku 并添加一个 Web 进程，以便 dyno 运行。

```shell
(.venv) > git push heroku main
(.venv) > heroku ps:scale web=1
```

您的新应用程序的 URL 将在命令行输出中，或者您可以运行 heroku open 来找到它。确保导航到 /api/ 端点以查看所有 Todo 项目的列表。这是我的 Todo API 端点列出所有项目：

每个 Todo 项目的单独 API 端点也将在 /api/1/、/api/2/ 等处可用。部署的 Todo API 现在可以使用。一旦知道前端代码的部署 URL，就可以适当地将它们添加到 CORS 和 CSRF 部分。

## Conclusion

通过最少的代码，Django REST Framework 允许我们从头开始创建 Django API。与上一章的示例不同，我们没有为这个项目构建任何网页，因为我们的目标只是创建一个 API。但是在未来的任何时候，我们都可以轻松做到！只需要添加一个新的视图、URL 和模板来公开我们现有的数据库模型。

这个示例中的一个重要点是，我们添加了 CORS 标头，并明确设置只有域 localhost:3000 和 localhost:8000 才能访问我们的 API。正确设置 CORS 标头是初次开始构建 API 时容易混淆的事情。

我们可以并且将在以后进行更多配置，但归根结底，创建 Django API 就是制作模型、编写一些 URL 路由，然后添加 Django REST Framework 的序列化器和视图提供的一点魔法。
