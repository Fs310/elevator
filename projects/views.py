from django.shortcuts import get_object_or_404, render
from django.core.paginator import Paginator
from django.template.loader import render_to_string
from django.http import JsonResponse
from .models import Project



def project_list(request):
    projects = (
        Project.objects.filter(
            is_active=True,
            is_own_project=True,
        )
        .select_related('client')
        .prefetch_related('images')
    )

    paginator = Paginator(projects, 12)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        html = render_to_string(
            'projects/partials/project_cards.html',
            {'page_obj': page_obj},
            request=request
        )

        return JsonResponse({
            'html': html,
            'has_next': page_obj.has_next(),
        })

    return render(request,'projects/project_list.html',
        {'page_obj': page_obj},
    )


def project_detail(request, slug):
    project = get_object_or_404(
        Project.objects.select_related('client').prefetch_related('images'),
        slug=slug,
        is_active=True,
        is_own_project=True,
    )

    related_projects = (
        Project.objects.filter(
            is_active=True,
            is_own_project=True,
            project_type=project.project_type,
        )
        .exclude(pk=project.pk)
        .select_related('client')
        .prefetch_related('images')[:3]
    )



    return render(
        request,
        'projects/project_detail.html',
        {
            'project': project,
            'related_projects': related_projects,
        },
    )