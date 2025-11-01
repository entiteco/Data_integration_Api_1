from django.contrib import admin
from .models import Product
from .models import UserPermission

admin.site.register(Product)
admin.site.register(UserPermission)