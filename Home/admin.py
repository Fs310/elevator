from django.contrib import admin

from .models import Client, ServiceItem, Services, Sub_news


class ServiceItemInline(admin.TabularInline):
    model = ServiceItem
    extra = 3
    fields = ('title',)


@admin.register(Services)
class ServicesAdmin(admin.ModelAdmin):
    list_display = ('title', 'description')
    inlines = [ServiceItemInline]


@admin.register(ServiceItem)
class ServiceItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'service')


@admin.register(Sub_news)
class SubNewsAdmin(admin.ModelAdmin):
    list_display = ('sub_titer', 'is_published', 'reading_time', 'sub_create_date')
    list_filter = ('is_published', 'reading_time')
    search_fields = ('sub_titer', 'sub_summary', 'sub_description')


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('user', 'Cname', 'tel')
    search_fields = ('Cname', 'tel', 'user__username')
