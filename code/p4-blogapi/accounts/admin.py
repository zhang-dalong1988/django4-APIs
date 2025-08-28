from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import CustomUserCreationForm, CustomUserChangeForm
from .models import CustomUser


class CustomUserAdmin(UserAdmin):
    # 自定义用户创建表单
    add_form = CustomUserCreationForm
    # 自定义用户修改表单
    form = CustomUserChangeForm
    # 指定模型
    model = CustomUser
    # 在管理界面列表中显示的字段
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

    # 过滤掉不存在的字段
    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        # 移除包含 usable_password 的字段集
        filtered_fieldsets = []
        for name, options in fieldsets:
            if "fields" in options:
                # 过滤掉 usable_password 字段
                fields = [f for f in options["fields"] if f != "usable_password"]
                if fields:  # 只有当还有其他字段时才保留这个字段集
                    filtered_fieldsets.append((name, {**options, "fields": fields}))
            else:
                filtered_fieldsets.append((name, options))
        return filtered_fieldsets


admin.site.register(CustomUser, CustomUserAdmin)
