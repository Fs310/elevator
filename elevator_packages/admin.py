from django.contrib import admin

from .models import ElevatorPackage, PackageFeature


class PackageFeatureInline(admin.TabularInline):
    model = PackageFeature
    extra = 1


@admin.register(ElevatorPackage)
class ElevatorPackageAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'elevator_type', 'capacity', 'speed',
        'is_featured', 'is_active', 'sort_order',
    )
    list_filter = ('elevator_type', 'is_featured', 'is_active')
    search_fields = ('title', 'short_description', 'description', 'suitable_for')
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('is_featured', 'is_active', 'sort_order')
    inlines = [PackageFeatureInline]


@admin.register(PackageFeature)
class PackageFeatureAdmin(admin.ModelAdmin):
    list_display = ('package', 'title', 'value', 'sort_order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('package__title', 'title', 'value')
