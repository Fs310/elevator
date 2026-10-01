from django.contrib import admin
from .models import Project, ProjectImage


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'client', 'project_type', 'elevator_type',
        'elevator_count', 'completion_date', 'is_own_project',
        'is_featured', 'is_active',
    )
    list_filter = ('project_type', 'elevator_type', 'is_own_project', 'is_featured', 'is_active')
    search_fields = (
        'title', 'location', 'client__Cname', 'client__tel',
        'elevator_type', 'drive_system', 'door_type',
    )
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ProjectImageInline]


@admin.register(ProjectImage)
class ProjectImageAdmin(admin.ModelAdmin):
    list_display = ('project', 'sort_order', 'is_active')
    list_filter = ('is_active',)
