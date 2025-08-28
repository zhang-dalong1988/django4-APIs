from django.db import models


class Book(models.Model):
    title = models.CharField(max_length=250, verbose_name="书名")
    subtitle = models.CharField(max_length=250, verbose_name="副标题")
    author = models.CharField(max_length=100, verbose_name="作者")
    isbn = models.CharField(max_length=13, verbose_name="ISBN")

    def __str__(self):
        return self.title
