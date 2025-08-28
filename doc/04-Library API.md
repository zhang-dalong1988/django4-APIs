# Chapter 4: Library API

目前我们的图书馆网站仅包含一个用于展示数据库中所有图书的单一页面。为了将其改造成 Web API,我们需要安装 Django REST Framework,并创建一个新的 API 端点用于输出所有可用图书的信息。回顾第 2 章的内容,Web API 与传统网页不同,它不会输出包含 HTML、CSS 和 JavaScript 的页面,而是提供纯数据(通常采用 JSON 格式)以及相应的 HTTP 动词来指定用户可以执行的操作。在本章中,我们将实现一个只读的 API 端点 - 用户只能读取内容而无法修改数据。不过不用担心,在后续章节中我们会学习如何为 API 添加更新功能。

## Django REST Framework

正如我们在第 1 章所看到的,添加 Django REST Framework 就像安装其他第三方应用一样简单。如果本地服务器仍在运行,请先使用 Control+c 停止它。然后在命令行中输入以下命令。

```shell
(.venv) > python -m pip install djangorestframework~=3.13.0
```

我们需要在 django_project/settings.py 文件中正式通知 Django 这个新安装的包。滚动到 INSTALLED_APPS 部分并添加 rest_framework。我建议将第三方应用和本地应用区分开来,因为在大多数项目中应用的数量会快速增长。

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
"books.apps.BooksConfig",
]
```

最终,我们的 Web API 将暴露一个单一的端点,以 JSON 格式列出所有图书信息。为此,我们需要创建一个新的 URL 路由、一个新的视图以及一个新的序列化器文件(稍后会详细介绍)。

组织这些文件有多种方式。许多专业的 Django 开发者会将 API 逻辑直接包含在相关应用中,同时将 URL 放在 /api/ 前缀下。不过现在,为了让 API 逻辑与传统的 Django 逻辑保持清晰分离,我们将为项目创建一个专门的 apis 应用。

让我们现在使用 startapp 命令来创建它。请记住,应用名称应该始终使用复数形式,因为 Django 会在管理界面和其他位置自动添加 s。

```shell
(.venv) > python manage.py startapp apis
```

Then add it to INSTALLED_APPS in our “Local” section.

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

# Local
"books.apps.BooksConfig",
"apis.apps.ApisConfig", # new
]
```

由于 apis 应用不会有自己的数据库模型,所以无需创建迁移文件并运行 migrate 来更新数据库。实际上,数据库模型是我们完全不需要修改的部分,因为这个新的 Web API 的设计目的是暴露现有数据,而不是创建新数据。

## URLs

让我们从 URL 配置开始。添加 API 端点与配置传统的 Django URL 路由非常相似。在项目级别的 django_project/urls.py 文件中,我们需要包含 apis 应用并配置其 URL 路由,该路由将位于 api/ 路径下。

```python
# django_project/urls.py

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
path("admin/", admin.site.urls),
path("api/", include("apis.urls")), # new
path("", include("books.urls")),
]
```

然后使用文本编辑器创建一个名为 apis/urls.py 的新文件。该文件将导入一个名为 BookAPIView 的未来视图,并将其设置为 URL 路由 "",这样它将显示在 api/ 路径下。和往常一样,我们还会为其添加一个名称 book_list,这在将来需要引用这个特定路由时会很有帮助。

```python
# apis/urls.py

from django.urls import path

from .views import BookAPIView

urlpatterns = [
path("", BookAPIView.as_view(), name="book_list"),
]
```

All set.

## Views

在传统的 Django 中,视图用于自定义要发送到模板的数据。Django REST Framework 的视图与之类似,但最终结果是序列化的 JSON 格式数据,而不是网页内容! Django REST Framework 视图依赖于模型、URL 和一个称为序列化器的新文件(我们将在下一节中介绍)。

对于常见用例,Django REST Framework 提供了通用视图,这里我们将使用 ListAPIView 来显示所有图书。

为避免混淆,一些开发者会将 API 视图文件命名为 apiviews.py 或 api.py。就个人而言,在专门的 apis 应用程序中,我觉得将 Django REST Framework 视图文件命名为 views.py 并不会造成混淆,但这一点见仁见智。

请按如下方式更新 apis/views.py 文件:

```python
# apis/views.py

from rest_framework import generics

from books.models import Book
from .serializers import BookSerializer

class BookAPIView(generics.ListAPIView):
queryset = Book.objects.all()
serializer_class = BookSerializer
```

在顶部代码行中,我们导入了 Django REST Framework 的 generics 视图类、books 应用中的 Book 模型,以及 api 应用中的序列化器。我们将在下一节中创建这里使用的序列化器 BookSerializer。

然后我们创建了一个名为 BookAPIView 的视图类,它使用 ListAPIView 为所有图书实例创建一个只读端点。Django REST Framework 提供了许多通用视图,我们将在后续章节中进一步探讨。

在我们的视图中只需要指定两个步骤:queryset(所有可用的图书)和 serializer_class(将使用 BookSerializer)。

## Serializers

现在我们进入最后一步了!到目前为止,我们已经为 API 创建了 urls.py 文件和 views.py 文件。最后一个(也是最重要的)步骤是创建序列化器。

序列化器的作用是将复杂的数据(如查询集和模型实例)转换为易于在互联网上传输的格式,通常是 JSON。反序列化数据也是可能的,这实际上是相反的过程 - JSON 数据首先被验证,然后转换为字典。

Django REST Framework 的优雅之处在于它的序列化器为我们抽象了大部分复杂性。我们将在后续章节中深入介绍序列化和 JSON,但现在的目标是演示使用 Django REST Framework 创建序列化器是多么简单。

在你的文本编辑器中,创建一个名为 apis/serializers.py 的新文件,并按如下方式更新:

```python
# apis/serializers.py

from rest_framework import serializers

from books.models import Book

class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = ("title", "subtitle", "author", "isbn")
```

在顶部代码行中,我们导入了 Django REST Framework 的序列化器类和 books 应用中的 Book 模型。接下来,我们继承 Django REST Framework 的 ModelSerializer 创建了一个 BookSerializer 类,该类指定了我们的数据库模型 Book,以及我们想要暴露的数据库字段:title、subtitle、author 和 isbn。

就是这样!我们完成了。通过创建新的 URL 路由、新的视图和序列化器类,我们为图书馆网站创建了一个 API 端点,它将以列表格式显示所有现有的图书。

## Browsable API -- 可浏览的 API

原始的 JSON 数据对人眼来说并不友好。幸运的是，Django REST Framework 自带了一个可浏览的 API 界面，它可以显示给定端点的内容和相关的 HTTP 动词。要查看它的实际效果，请使用 runserver 命令启动本地 Web 服务器。

```shell
(.venv) > python manage.py runserver
```

我们知道 API 端点位于 http://127.0.0.1:8000/api/，让我们在浏览器中访问这个地址。

看看这个! Django REST Framework 默认提供了这种可视化界面。它显示了页面的 HTTP 状态码(200 表示正常)，指定了内容类型为 JSON，并以格式化的方式展示了我们的单本图书信息。

如果你点击右上角的"GET"按钮，并在下拉列表顶部选择"json"，你就能看到原始 API 端点的样子。

看起来不太美观，对吧？数据完全没有格式化，我们也看不到任何关于 HTTP 状态或允许操作的额外信息。我想我们都同意 Django REST Framework 的版本更加美观易用。

专业开发者通常会使用第三方工具(如 Postman，或者在 Mac 上使用 Paw)来测试和使用 API。不过就本书而言，内置的可浏览 API 已经足够满足我们的需求了。

## Tests

Django 的测试依赖于 Python 内置的 unittest 模块和一些有用的 Django 特定扩展。最值得注意的是，Django 提供了一个测试客户端，我们可以用它来模拟 GET 或 POST 请求，检查 Web 请求中的重定向链，并检查给定的 Django 模板是否被使用且具有正确的模板上下文数据。

Django REST Framework 提供了几个额外的辅助类来扩展 Django 现有的测试框架。其中之一是 APIClient，它是 Django 默认 Client 的扩展，我们将使用它来测试从数据库中检索 API 数据。

由于我们在 books/tests.py 中已经有了 Book 模型的测试，所以我们可以专注于测试 API 端点，具体来说就是测试它是否使用了我们预期的 URL，是否有正确的 200 状态码，以及是否包含正确的内容。

使用文本编辑器打开 apis/tests.py 文件，并填入以下代码，我们将在下面进行详细讲解。

```python
# apis/tests.py
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from books.models import Book


class APITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.book = Book.objects.create(
            title="Django for APIs",
            subtitle="Build web APIs with Python and Django",
            author="William S. Vincent",
            isbn="9781735467221",
        )

    def test_api_listview(self):
        response = self.client.get(reverse("book_list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Book.objects.count(), 1)
        self.assertContains(response, self.book)
```

在顶部,我们从 Django 导入了 reverse 函数,从 Django REST Framework 导入了 status 和 APITestCase。我们还导入了 Book 模型,注意由于我们在 api 应用中,必须指定 book 应用名称来导入它。

我们创建了一个名为 APITests 的新类,它继承自 APITestCase,该类首先配置了测试数据。然后我们运行四个不同的检查。首先检查是否使用了名为"book_list"的 URL。其次确认 HTTP 状态码是否为 200。第三检查数据库中是否只有一条记录。最后确认响应中是否包含了我们创建的图书对象的所有数据。

确保停止本地服务器并运行测试以确认测试是否通过。

```shell
(.venv) > python manage.py test
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
...

---

Ran 3 tests in 0.009s

OK
Destroying test database for alias 'default'...
```

请注意,输出显示通过了三个测试,这是因为我们在 books/tests.py 中有两个测试,在这里有一个测试。在拥有数百甚至数千个测试的大型网站中,性能可能会成为一个问题,有时你可能只想在运行完整的网站测试套件之前检查特定应用程序中的测试。要实现这一点,只需在 python manage.py test 命令的末尾添加你想要检查的应用程序名称即可。

```shell
(.venv) > python manage.py test apis
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
.

---

Ran 1 test in 0.005s

OK
Destroying test database for alias 'default'...
```

## Deployment

部署 Web API 与部署传统网站几乎完全相同。在本书中,我们将使用 Heroku,因为它提供了免费套餐,并且作为一个广泛使用的平台即服务(Platform-As-a-Service),它消除了部署过程中固有的许多复杂性。

如果你是第一次使用 Heroku,可以在他们的网站上注册一个免费账户。完成注册表单后,等待验证邮件确认你的账户。它会带你到密码设置页面,配置完成后,你将被引导到 Heroku 网站的仪表板部分。Heroku 现在还要求启用多因素认证(MFA),这可以通过 SalesForce 或类似 Google Authenticator 的工具来完成。

我们将使用 Heroku 的命令行界面(CLI),这样就可以从命令行进行部署。目前,我们在 Library 项目的虚拟环境中工作,但我们希望 Heroku 能够全局可用,也就是在机器的任何地方都可以使用。一个简单的方法是打开一个新的命令行标签页(Windows 上是 Control+t,Mac 上是 Command+t),该标签页不在虚拟环境中运行。在这里安装的任何东西都将是全局的。

在 Windows 上,请查看 Heroku CLI 页面以正确安装 32 位或 64 位版本。在 Mac 上,使用包管理器 Homebrew 进行安装。如果你的机器上还没有安装 Homebrew,可以将 Homebrew 网站上的长命令复制粘贴到命令行中并按回车键安装。它看起来会像这样:

```shell
% /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

Next install the Heroku CLI by copy and pasting the following into your command line and hitting Return.

```shell
% brew tap heroku/brew && brew install heroku
```

如果你使用的是搭载 M1 芯片的新款 Apple 电脑,可能会收到类似 "Bad CPU type in executable" 的错误。安装 Rosetta 2 可以解决这个问题。

安装完成后,你可以关闭新打开的命令行标签页,然后返回到原来那个激活了虚拟环境的标签页。

要验证安装是否成功,运行 heroku --version 命令。如果安装正确,应该会显示当前安装的 Heroku CLI 版本。

```shell
(.venv) > heroku --version
heroku/7.59.2 darwin-x64 node-v12.21.0
```

如果你在 Windows 的 VSCode 中看到关于"无法识别 'heroku' 术语..."的错误消息,这很可能是权限问题。请尝试直接打开 PowerShell 应用程序并执行 heroku --version。这样应该就能正常工作了。不幸的是,VSCode 终端 Shell 有时会出现一些细微的问题。

如果你收到 Heroku 版本过期的"警告",请尝试运行 heroku update 来安装最新版本。

一旦你看到已安装的 Heroku 版本,输入命令 heroku login 并使用你刚刚设置的 Heroku 邮箱和密码。

```shell
(.venv) > heroku login
Enter your Heroku credentials:
Email: will@wsvincent.com
Password: *********************************
Logged in as will@wsvincent.com
```

You might need to verify your credentials on the Heroku website but once the terminal shell confirms your log in you are ready to proceed.

## Static Files

在 Django 项目中正确部署静态文件有点棘手，但好消息是对于 Django API 来说，这个过程基本相同。尽管我们目前还没有自己的静态文件，但 Django admin 和 Django REST Framework 可浏览 API 中都包含了静态文件，因此为了正确部署这些文件，我们必须配置所有静态文件。

首先，我们需要创建一个专门的静态文件目录。

```shell
(.venv) > mkdir static
```

Git 不会跟踪空目录，因此为了确保 static 目录被包含在源代码控制中，我们需要添加一个 .keep 文件。现在请使用你的文本编辑器来创建这个文件。

接下来我们将安装 WhiteNoise 包，因为 Django 本身不支持在生产环境中提供静态文件服务。

```shell
(.venv) > python -m pip install whitenoise==6.0.0
```

必须在 django_project/settings.py 中的以下位置添加 WhiteNoise:

- 在 INSTALLED_APPS 中将 whitenoise 放在 django.contrib.staticfiles 之前
- 在 MIDDLEWARE 中将 WhiteNoiseMiddleware 放在 CommonMiddleware 之前
- 配置 STATICFILES_STORAGE 指向 WhiteNoise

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
...
]

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"] # new
STATIC_ROOT = BASE_DIR / "staticfiles" # new
STATICFILES_STORAGE ="whitenoise.storage.CompressedManifestStaticFilesStorage" # new
```

The last step is to run the collectstatic command for the first time to compile all the static file directories and files into one self-contained unit suitable for deployment.

```shell
(.venv) > python manage.py collectstatic
```

一切就绪。现在我们的静态文件已经正确配置好了,接下来就不用太操心它们了!

## Deployment Checklist

对于基本部署,我们的部署清单上有五个项目:

- 安装 Gunicorn 作为生产环境 Web 服务器
- 创建 requirements.txt 文件
- 创建 runtime.txt 文件
- 更新 ALLOWED_HOSTS 配置
- 创建 Heroku 的 Procfile 文件

Django 内置的 Web 服务器适合本地测试,但在生产环境中应该使用 Gunicorn 或 uWSGI。由于 Gunicorn 相对更简单,所以我们选择它。通过 Pip 安装:

```shell
(.venv) > python -m pip install gunicorn~=20.1.0
```

在上一章中我们创建了 requirements.txt 文件，但此后我们在虚拟环境中安装了 Django REST Framework 和 Gunicorn。这两个包都还没有反映在当前文件中。不过，我们只需要再次运行命令并使用 > 运算符来更新它就可以了。

```shell
(.venv) > python -m pip freeze > requirements.txt
```

第三步是在根目录下创建一个 runtime.txt 文件(与 requirements.txt 文件同级),用于指定在 Heroku 上运行的 Python 版本。如果不显式设置,当前默认使用 python-3.9.10 运行时,但这个版本会随时间变化。

由于我们使用的是 Python 3.10,所以必须创建一个专门的 runtime.txt 文件来使用它。在文本编辑器中,在项目级别(即与 manage.py 文件同一目录)创建这个新的 runtime.txt 文件。在撰写本文时,最新版本是 3.10.2。请确保所有内容都是小写的!

```
python-3.10.2
```

第四步是更新 ALLOWED_HOSTS。默认情况下它被设置为接受所有主机，但在生产环境的网站和 API 中我们需要限制访问。我们希望能够在本地使用 localhost 或 127.0.0.1，同时我们也知道所有 Heroku 站点都以 .herokuapp.com 结尾。将这三个主机都添加到我们的 ALLOWED_HOSTS 配置中。

```python
# django_project/settings.py

ALLOWED_HOSTS = [".herokuapp.com", "localhost", "127.0.0.1"]
```

最后一步是在文本编辑器中创建一个新的 Procfile 文件，将其放在项目根目录下与 manage.py 文件同级。这是一个专门用于 Heroku 的文件，用于提供运行网站的指令。我们告诉它使用 Gunicorn 作为 Web 服务器，在 django_project.wsgi 中查找 WSGI 配置，并输出日志文件（这是一个可选但有用的附加配置）。

```Procfile
web: gunicorn django_project.wsgi --log-file -
```

We’re all set. Add and commit our new changes to Git.

```shell
(.venv) > git status
(.venv) > git add -A
(.venv) > git commit -m "New updates for Heroku deployment"
```

## GitHub

建议将代码也存储在 GitHub、GitLab 或 BitBucket 等代码托管服务提供商上。GitHub 非常流行,并提供慷慨的免费套餐,所以我们将在本书中使用它。你可以在其网站上创建一个免费账户。

设置完成后,创建一个名为 library 的新仓库,并确保选择"Private"单选按钮。然后点击"Create repository"按钮。在下一页,向下滚动到"...or push an existing repository from the command line"部分。将那里的两个命令复制并粘贴到你的终端中。

它应该看起来像下面这样,不过用户名 wsvincent 会替换成你的 GitHub 用户名。

```shell
(.venv) > git remote add origin https://github.com/wsvincent/library.git
(.venv) > git push -u origin main
```

## Heroku

最后一步是在 Heroku 上创建一个新项目并将我们的代码推送到其中。你应该已经按照本章前面的说明通过命令行登录了 Heroku。

你可以运行 heroku create 命令让 Heroku 随机为你的项目分配一个名称，也可以指定一个自定义名称 - 但该名称必须在整个 Heroku 平台上是唯一的！所以名称越长越好。我将我的项目命名为 wsvincent-library。在项目名称前加上你的 GitHub 用户名是确保你能指定 Heroku 项目名称的好方法，当然你以后也可以随时更改这个名称。

```shell
(.venv) > heroku create wsvincent-library
Creating ⬢ wsvincent-library... done
https://wsvincent-library.herokuapp.com/ |
https://git.heroku.com/wsvincent-library.git
```

Then we’ll push the code up to Heroku itself and add a web process so the dyno is running.

```shell
(.venv) > git push heroku main
(.venv) > heroku ps:scale web=1
```

The URL of your new app will be in the command line output or you can run heroku open to find it.

Here is my Library homepage.

And also the API endpoint at /api/.

Deployment is a complicated topic and we’ve intentionally taken a number of shortcuts here. But the goal is to walkthrough a very basic Django website and API to show how it can be created from scratch.

## Conclusion

本章我们涵盖了很多内容,如果现在感觉有点困惑也不用担心。我们为现有的图书馆网站添加了 Django REST Framework,并为图书创建了一个 API 端点。然后我们添加了测试并将项目部署到了 Heroku。

不过 Web API 能做的事情远不止从数据库中列出信息这么简单。在下一章中,我们将构建和部署自己的 Todo API 后端,它可以被任何前端轻松使用。
