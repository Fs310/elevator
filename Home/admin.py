from django.contrib import admin

from .models import Client, Sub_news


@admin.register(Sub_news)
class SubNewsAdmin(admin.ModelAdmin):
    list_display = ('sub_titer', 'is_published', 'reading_time', 'sub_create_date')
    list_filter = ('is_published', 'reading_time')
    search_fields = ('sub_titer', 'sub_summary', 'sub_description')


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('user', 'Cname', 'tel')
    search_fields = ('Cname', 'tel', 'user__username')
