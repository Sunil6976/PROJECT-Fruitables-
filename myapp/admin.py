from django.contrib import admin
from myapp.models import *
# Register your models here.

from django.contrib import admin
from myapp.models import *

admin.site.register(Category)
admin.site.register(Products)
admin.site.register(AddtoCart)


admin.site.register(Order)
admin.site.register(OrderDetail)
admin.site.register(Address)


@admin.register(RegisterInfo)
class RegisterInfoAdmin(admin.ModelAdmin):
    list_display = ('user', 'register_time')


@admin.register(LoginInfo)
class LoginInfoAdmin(admin.ModelAdmin):
    list_display = ('user', 'login_time')