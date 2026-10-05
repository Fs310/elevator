from django.contrib import admin

from .models import (
    ElevatorCategory,
    ElevatorCategoryFeature,
    ElevatorPackage,
    PackageFeature,
)


class ElevatorCategoryFeatureInline(admin.TabularInline):
    model = ElevatorCategoryFeature
    extra = 1
    fields = ('title', 'value', 'sort_order', 'is_active')


@admin.register(ElevatorCategory)
class ElevatorCategoryAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'category_type', 'parent',
        'is_featured', 'is_active', 'sort_order',
    )
    list_filter = ('category_type', 'is_featured', 'is_active')
    search_fields = ('title', 'short_description', 'description')
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ('parent',)
    list_editable = ('is_featured', 'is_active', 'sort_order')
    inlines = [ElevatorCategoryFeatureInline]


class PackageFeatureInline(admin.TabularInline):
    model = PackageFeature
    extra = 1


@admin.register(ElevatorPackage)
class ElevatorPackageAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'usage_category', 'system_category',
        'capacity', 'speed', 'is_featured', 'is_active', 'sort_order',
    )
    list_filter = (
        'usage_category', 'system_category',
        'is_featured', 'is_active',
    )
    search_fields = (
        'title', 'short_description', 'description',
        'suitable_for',
        'usage_category__title', 'system_category__title',
    )
    prepopulated_fields = {'slug': ('title',)}
    autocomplete_fields = ('usage_category', 'system_category')
    list_editable = ('is_featured', 'is_active', 'sort_order')
    inlines = [PackageFeatureInline]


@admin.register(PackageFeature)
class PackageFeatureAdmin(admin.ModelAdmin):
    list_display = ('package', 'title', 'value', 'sort_order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('package__title', 'title', 'value')


@admin.register(ElevatorCategoryFeature)
class ElevatorCategoryFeatureAdmin(admin.ModelAdmin):
    list_display = ('category', 'title', 'value', 'sort_order', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('category__title', 'title', 'value')
