from django.shortcuts import get_object_or_404, render

from Home.models import Sub_news
from maintenance.models import MaintenanceService

from .models import ElevatorCategory, ElevatorPackage


def package_list(request):
    usage_categories = ElevatorCategory.objects.filter(
        category_type='usage',
        parent__isnull=True,
        is_active=True,
    ).prefetch_related('features').order_by('sort_order', 'title')

    system_categories = ElevatorCategory.objects.filter(
        category_type='system',
        parent__isnull=True,
        is_active=True,
    ).prefetch_related('children', 'features').order_by('sort_order', 'title')

    packages = ElevatorPackage.objects.filter(
        is_active=True,
    ).select_related(
        'usage_category',
        'system_category',
    ).order_by('sort_order', '-created_at')

    maintenance_services = MaintenanceService.objects.filter(
        is_active=True,
        is_featured=True,
    ).order_by('sort_order', 'title')

    articles = Sub_news.objects.filter(
        is_published=True,
    ).order_by('-sub_update_date')[:3]

    return render(request, 'elevator_packages/package_list.html', {
        'usage_categories': usage_categories,
        'system_categories': system_categories,
        'packages': packages,
        'maintenance_services': maintenance_services,
        'articles': articles,
    })


def package_detail(request, slug):
    package = get_object_or_404(
        ElevatorPackage.objects.prefetch_related('features'),
        slug=slug,
        is_active=True,
    )
    return render(request, 'elevator_packages/package_detail.html', {'package': package})
