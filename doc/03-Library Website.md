# Chapter 3: Library Website

Django REST Framework 是基于 Django web 框架构建的强大扩展，专门用于创建 web API。需要注意的是，Django REST Framework 并非独立框架，它必须在 Django 项目的基础上进行安装和配置。

本章将深入探讨传统 Django 与 Django REST Framework 的核心差异。关键区别在于：Django 专注于构建包含完整网页的传统网站，而 Django REST Framework 则致力于创建 web API——这是一个由多个 URL 端点组成的集合，支持各种 HTTP 方法并返回 JSON 格式的数据。

为了更好地阐释这些概念，我们将首先使用传统 Django 构建一个基础的图书馆网站，随后利用 Django REST Framework 将其扩展为功能完整的 web API。

## Traditional Django

导航到桌面上的现有代码目录，并确保当前不在虚拟环境中。如果在 shell 提示符前看到 (.venv)，说明处于虚拟环境中，需要使用 deactivate 命令退出。接下来创建一个名为 library 的新目录，创建新的虚拟环境，激活它，并安装 Django。

```shell
# Windows

> cd onedrive\desktop\code
> mkdir library
> cd library
> python -m venv .venv
> .venv\Scripts\Activate.ps1
> (.venv) > python -m pip install django~=4.0.0

# macOS

% cd desktop/desktop/code
% mkdir library
% cd library
% python3 -m venv .venv
% source .venv/bin/activate
(.venv) % python3 -m pip install django~=4.0.0
```

传统的 Django 网站由一个项目和多个代表不同功能的应用程序组成。让我们使用 startproject 命令创建一个名为 django_project 的新项目。请记住在命令末尾加上句点 . ，这样代码会安装在当前目录中。如果不加句点，Django 默认会创建一个额外的目录。

```shell
(.venv) > django-admin startproject django_project .
```

让我们暂停一下，来检查 Django 为我们提供的默认项目结构。你可以通过在桌面上用鼠标打开新目录来直观地查看这些文件。虽然 `.venv` 目录因为是"隐藏"文件可能一开始看不到，但它确实存在于目录中。

```
├── django_project
│ ├── __init__.py
| ├── asgi.py
│ ├── settings.py
│ ├── urls.py
│ └── wsgi.py
├── manage.py
└── .venv/
```

`.venv` 目录是我们创建虚拟环境时生成的，而 Django 则添加了 django_project 目录和 manage.py 文件。在 django_project 目录中包含了五个新文件：

- `__init__.py` 表示该文件夹中的文件是 Python 包的一部分。如果没有这个文件，我们就无法从其他目录导入文件，而在 Django 中我们会经常需要这样做！
- asgi.py 允许运行可选的异步服务器网关接口
- settings.py 控制我们 Django 项目的整体设置
- urls.py 告诉 Django 如何响应浏览器或 URL 请求来构建页面
- wsgi.py 代表 Web 服务器网关接口，用于帮助 Django 提供我们最终的网页服务。

manage.py 文件虽然不属于 django_project 目录，但它用于执行各种 Django 命令，比如运行本地 Web 服务器或创建新的应用。现在让我们使用它执行 migrate 命令来同步数据库与 Django 的默认设置，然后用 runserver 命令启动本地 Django Web 服务器。

```shell
(.venv) > python manage.py migrate
(.venv) > python manage.py runserver
```

在浏览器中打开 http://127.0.0.1:8000/ 来确认我们的项目已成功安装并运行。

## First app

下一步是添加我们的第一个应用程序，我们将其命名为 books。通过按 Control+c 停止本地服务器，然后运行 startapp 命令加上我们的应用程序名称来创建它。

```shell
(.venv) > python manage.py startapp books
```

现在让我们来探索 Django 为我们自动创建的应用程序文件。

```
├── books
│ ├── __init__.py
│ ├── admin.py
│ ├── apps.py
│ ├── migrations
│ │ └── __init__.py
│ ├── models.py
│ ├── tests.py
│ └── views.py
```

每个应用都有一个 `__init__.py` 文件用于标识它是一个 Python 包,同时还创建了 6 个新文件:

- admin.py 是内置 Django Admin 应用的配置文件
- apps.py 是应用本身的配置文件
- migrations/ 是存储数据库变更迁移文件的目录
- models.py 是定义数据库模型的文件
- tests.py 用于编写应用特定的测试
- views.py 是处理请求/响应逻辑的文件

通常,开发者还会在每个应用中创建一个 urls.py 文件用于路由配置。我们稍后会进行这个操作。

在继续之前,我们必须将新创建的应用添加到 django_project/settings.py 文件中的 INSTALLED_APPS 配置中。现在请使用文本编辑器来完成这个操作。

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
"books.apps.BooksConfig", # new
]
```

在传统的 Django 中,每个网页都需要几个文件:views.py、urls.py、template 和 models.py。让我们从数据库模型开始,来构建我们的图书馆数据结构。

## Models

在文本编辑器中，打开 books/models.py 文件并按如下方式更新:

```python
# books/models.py

from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=250)
    subtitle = models.CharField(max_length=250)
    author = models.CharField(max_length=100)
    isbn = models.CharField(max_length=13)

    def __str__(self):
        return self.title
```

这是一个基础的 Django 模型,在顶部从 Django 导入了 models,并创建了一个名为 Book 的新类来继承它。该模型包含四个字段:title(标题)、subtitle(副标题)、author(作者)和 isbn。我们还包含了一个 `__str__` 方法,这样在后台管理界面中就可以以可读格式显示图书标题。需要注意的是,ISBN 是分配给每本出版书籍的唯一的 13 位字符标识符。

由于我们创建了一个新的数据库模型,因此需要创建相应的迁移文件。虽然指定应用名称是可选的,但建议这样做。我们可以直接输入 python manage.py makemigrations,但如果有多个应用程序同时进行数据库更改,这些更改都会被添加到同一个迁移文件中,这会使未来的调试工作变得更具挑战性。因此,请尽可能保持迁移文件的具体性。

```shell
(.venv) > python manage.py makemigrations books
Migrations for 'books':
    books/migrations/0001_initial.py
        - Create model Book
```

创建迁移文件后的第二步是执行迁移命令,将其应用到现有数据库中。

```shell
(.venv) > python manage.py migrate
Operations to perform:
    Apply all migrations: admin, auth, books, contenttypes, sessions
Running migrations:
    Applying books.0001_initial... OK
```

到目前为止一切顺利。如果你觉得这些内容对你来说都很陌生，建议先暂停一下，回顾一下 《Django for Beginners》 这本书，那里有对传统 Django 项目更详细的解释。

## Admin

我们可以通过 Django 内置的管理应用程序开始向新模型中输入数据。要使用它，我们需要创建一个超级用户账号，并更新 books/admin.py 文件以显示 books 应用。

首先从创建超级用户账号开始。在命令行中运行以下命令：

```shell
(.venv) > python manage.py createsuperuser
```

按照提示输入用户名、电子邮件和密码。出于安全考虑，在输入密码时屏幕上不会显示任何文字。

现在让我们更新 books 应用的 admin.py 文件。

```python
# books/admin.py

from django.contrib import admin

from .models import Book

admin.site.register(Book)
```

这就是我们所需要的全部内容了！现在让我们重新启动本地服务器。

```shell
(.venv) > python manage.py runserver
```

导航到 http://127.0.0.1:8000/admin 并登录。这将打开管理员主页。

点击 Books 旁边的 "+ Add" 链接。

我已经输入了三本书的详细信息:《Django for Beginners》、《Django for APIs》和《Django for Professionals》。点击 "Save" 按钮后,我们会被重定向到列出所有当前条目的 "Books" 页面。

我们的传统 Django 项目现在已经有数据了,但我们需要一种方法将其展示为网页。这意味着需要创建视图、URL 和模板文件。让我们现在开始做这些。

## Views

views.py 文件控制如何显示数据库模型内容。由于我们想要列出所有图书，因此可以使用内置的通用类 ListView。现在让我们更新 books/views.py 文件。

```python
# books/views.py

from django.views.generic import ListView

from .models import Book

class BookListView(ListView):
    model = Book
    template_name = "book_list.html"
```

在顶部代码中,我们导入了 ListView 和我们的 Book 模型。然后创建了一个 BookListView 类,指定要使用的模型和尚未创建的模板。

在拥有一个可用的网页之前,我们还需要完成两个步骤:创建模板和配置 URL。让我们从 URL 开始。

## URLs

我们需要同时设置项目级的 urls.py 文件以及 books 应用内的 urls.py 文件。当用户访问我们的网站时，他们首先会与 django_project/urls.py 文件交互，所以让我们先配置这个文件。在第二行添加 include 导入，然后为 books 应用添加一个新的路径。

```python
# django_project/urls.py

from django.contrib import admin
from django.urls import path, include # new

urlpatterns = [
path("admin/", admin.site.urls),
path("", include("books.urls")), # new
]
```

顶部的两行代码导入了内置的 admin 应用、用于路由的 path 以及将用于 books 应用的 include。我们为 books 应用路由使用空字符串 ""，这意味着当用户访问主页时将直接重定向到 books 应用。

现在我们可以配置 books/urls.py 文件了。但是，Django 默认并不会在应用中包含 urls.py 文件，所以我们需要自己创建它。在文本编辑器中创建一个名为 books/urls.py 的新文件，并按如下方式更新:

```python
# books/urls.py

from django.urls import path

from .views import BookListView

urlpatterns = [
    path("", BookListView.as_view(), name="home"),
]
```

我们导入了视图文件，将 BookListView 配置在空字符串 "" 处，并按照最佳实践添加了一个名为 home 的命名 URL。

当用户访问我们网站的主页时，他们首先会访问到 django_project/urls.py 文件，然后被重定向到 books/urls.py，该文件指定使用 BookListView。在这个视图文件中，Book 模型与 ListView 一起使用来列出所有图书。

## Templates

最后一步是创建我们的模板文件，它用于控制实际网页的布局。我们已经在视图中将其命名为 book_list.html。对于模板文件的位置，我们有两个选择：默认情况下，Django 模板加载器会在我们的 books 应用中查找模板，具体路径为：books/templates/books/book_list.html。我们也可以选择创建一个单独的项目级模板目录，并更新 django_project/settings.py 文件来指向该目录。

在你自己的项目中使用哪种方式完全取决于个人偏好。在这里，我们将使用默认的结构。

首先在 books 应用中创建一个新的 templates 文件夹，并在其中创建一个 books 文件夹。这可以通过终端 shell 来完成。如果本地服务器仍在运行，请使用 Control+c 命令停止它。

```shell
(.venv) > mkdir books/templates
(.venv) > mkdir books/templates/books
```

使用文本编辑器创建一个名为 books/templates/books/book_list.html 的新文件。它将包含以下代码:

```html
<!-- books/templates/books/book_list.html -->
<h1>All books</h1>
{% for book in book_list %}
<ul>
  <li>Title: {{ book.title }}</li>
  <li>Subtitle: {{ book.subtitle }}</li>
  <li>Author: {{ book.author }}</li>
  <li>ISBN: {{ book.isbn }}</li>
</ul>
{% endfor %}
```

Django 内置了一个模板语言，支持基本的逻辑操作。在这里，我们使用 for 标签来遍历所有可用的图书。模板标签必须包含在开闭括号和圆括号内。因此格式始终是 `{% for ... %}`，然后我们必须在后面用 `{% endfor %}` 来关闭循环。

我们遍历的是一个包含模型中所有可用图书的对象，这要归功于 ListView。这个对象的名称是 `<model>_list`，由于我们的模型名为 book，所以它就是 book_list。因此，要遍历每本书，我们写 `{% for book in book_list %}`，然后显示模型中的每个字段。

现在我们可以再次启动本地 Django 服务器。

```shell
(.venv) > python manage.py runserver
```

导航到主页 http://127.0.0.1:8000/ 查看我们的工作成果。

如果我们在管理后台添加更多的图书，它们也会显示在这里。

## Tests

测试是编写软件的重要组成部分，在进入项目的 API 部分之前，我们应该先添加测试。我们需要确保 Book 模型、视图、URL 和模板都能按预期工作。我们的 books 应用已经有一个空的 books/tests.py 文件可供使用。

```python
# books/tests.py
from django.test import TestCase
from django.urls import reverse

from .models import Book


class BookTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.book = Book.objects.create(
            title="A good title",
            subtitle="An excellent subtitle",
            author="Tom Christie",
            isbn="1234567890123",
        )

    def test_book_content(self):
        self.assertEqual(self.book.title, "A good title")
        self.assertEqual(self.book.subtitle, "An excellent subtitle")
        self.assertEqual(self.book.author, "Tom Christie")
        self.assertEqual(self.book.isbn, "1234567890123")

    def test_book_listview(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "excellent subtitle")
        self.assertTemplateUsed(response, "books/book_list.html")
```

在文件顶部,我们导入了 Django 的 TestCase 类、用于确认命名 URL 的 reverse 函数,以及我们的单一模型 Book。

然后我们创建了一个名为 BookTests 的类,并在 setUpTestData 中填入了一本书的测试数据。所有测试方法必须以 `test_` 开头才能被 Django 运行,因此我们创建了一个测试书籍内容的方法 test_book_content,该方法对每个字段执行 assertEqual 检查。接下来我们用 test_book_listview 测试列表视图,检查响应是否使用了名为 "home" 的 URL、是否返回 HTTP 状态码 200、是否包含预期文本,以及是否使用了我们在 books/book_list.html 的模板。

确保本地服务器未在运行,然后使用 shell 命令 python manage.py test 来执行测试。

```shell
(.venv) > python manage.py test
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
..
----------------------------------------------------------------------
Ran 2 tests in 0.007s

OK
Destroying test database for alias 'default'...
```

所有测试都通过了！太好了，我们可以继续进行项目了。

## Git

每当我们添加了新代码时，使用 Git 来跟踪我们的进度都是一个好主意。请确保已经使用 Control+c 停止了本地服务器。然后运行 git init 来初始化一个新的仓库，并使用 git status 来检查其内容。

```shell
(.venv) > git init
(.venv) > git status
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
        .venv/
        books/
        db.sqlite3
        django_project/
        manage.py

nothing added to commit but untracked files present (use "git add" to track)
```

目前，虚拟环境 .venv 被包含在版本控制中，这并不是最佳实践，因为它可能包含我们不希望被跟踪的敏感信息，比如 API 密钥。要解决这个问题，请在项目级目录（与 manage.py 同级）中使用文本编辑器创建一个名为 .gitignore 的新文件。.gitignore 文件用于告诉 Git 需要忽略哪些文件。在其中添加一行 .venv。

```
.venv/
```

如果你再次运行 git status，你会发现 .venv 不再显示在列表中。这是因为它已经被 Git "忽略"了。不过，我们仍然需要记录虚拟环境中安装的所有包。当前的最佳实践是运行 pip freeze 命令，并使用 > 运算符将内容输出到一个名为 requirements.txt 的新文件中。

```shell
(.venv) > pip freeze > requirements.txt
```

让我们使用 add -A 命令添加所有工作内容，然后使用带有描述性消息的提交命令(-m)来记录这些更改。

```shell
(.venv) > git add -A
(.venv) > git commit -m "initial commit"
```

## Conclusion

本章主要介绍了如何搭建一个传统的 Django 项目。我们经历了创建新项目、添加新应用，以及更新模型、视图、URL 和模板等标准步骤。为了能够查看新添加的内容，我们需要更新 admin.py 文件。同时，我们还添加了测试用例来确保代码的正确性，这样在添加新功能时就不用担心出错。

在下一章中，我们将引入 Django REST Framework，并展示如何快速地将传统的 Django 网站转换为 Web API。
