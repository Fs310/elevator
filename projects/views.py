from django.shortcuts import get_object_or_404, render

from .models import Project


def project_list(request):
    projects = Project.objects.filter(
        is_active=True,
        is_own_project=True,
    ).prefetch_related('images')
    return render(request, 'projects/project_list.html', {'projects': projects})


def project_detail(request, slug):
    project = get_object_or_404(
        Project.objects.prefetch_related('images'),
        slug=slug,
        is_active=True,
        is_own_project=True,
    )
    related_projects = (
        Project.objects.filter(
            is_active=True,
            is_own_project=True,
        )
        .exclude(pk=project.pk)
        .filter(project_type=project.project_type)[:3]
    )
    return render(request, 'projects/project_detail.html', {
        'project': project,
        'related_projects': related_projects,
    })
