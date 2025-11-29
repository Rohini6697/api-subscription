from cProfile import Profile
from django.contrib import admin
from .models import UserProfile
# Register your models here.
admin.site.register(UserProfile)