from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Property, House
from .models import RentInvoice, Payment

admin.site.register(User, UserAdmin)
admin.site.register(Property)
admin.site.register(House)

admin.site.register(RentInvoice)
admin.site.register(Payment)
