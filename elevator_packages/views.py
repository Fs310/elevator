from django.shortcuts import get_object_or_404, render

from .models import ElevatorPackage


def package_list(request):
    packages = ElevatorPackage.objects.filter(is_active=True)
    return render(request, 'elevator_packages/package_list.html', {'packages': packages})


def package_detail(request, slug):
    package = get_object_or_404(
        ElevatorPackage.objects.prefetch_related('features'),
        slug=slug,
        is_active=True,
    )
    return render(request, 'elevator_packages/package_detail.html', {'package': package})
