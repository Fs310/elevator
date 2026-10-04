from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string

from .models import Services, Sub_news
from elevator_packages.models import ElevatorPackage
from products.models import Product
from projects.models import Project


def home(request):
    packages = ElevatorPackage.objects.filter(
        is_active=True
    ).order_by('sort_order', '-created_at')[:5]

    parts = Product.objects.filter(
        is_active=True,
        stock__gt=0,
    ).select_related('category').order_by('-created_at')[:6]

    projects = Project.objects.filter(
        is_active=True,
        is_own_project=True,
        is_featured=True,
    ).order_by('-completion_date', '-created_at')[:3]

    news = Sub_news.objects.filter(
        is_published=True
    ).order_by('-sub_update_date')[:3]

    usage_elevators = [
        {
            'key': 'passenger',
            'title': 'آسانسور مسافربر',
            'description': 'برای جابه‌جایی روزمره افراد در ساختمان‌های مسکونی، اداری و تجاری.',
            'icon': 'bi-people',
        },
        {
            'key': 'home',
            'title': 'آسانسور خانگی',
            'description': 'راهکاری مناسب برای خانه‌ها و ساختمان‌هایی با محدودیت فضا یا نبود آسانسور.',
            'icon': 'bi-house',
        },
        {
            'key': 'car',
            'title': 'آسانسور خودروبر',
            'description': 'برای انتقال خودرو میان طبقات در پارکینگ‌ها و ساختمان‌های دارای محدودیت فضا.',
            'icon': 'bi-car-front',
        },
        {
            'key': 'hospital',
            'title': 'آسانسور بیمارستانی',
            'description': 'برای جابه‌جایی تخت، بیمار و تجهیزات در مراکز درمانی با نیازهای خاص.',
            'icon': 'bi-heart-pulse',
        },
        {
            'key': 'freight',
            'title': 'آسانسور حمل بار',
            'description': 'برای جابه‌جایی ایمن و منظم کالا، تجهیزات و بار در ساختمان‌های مختلف.',
            'icon': 'bi-box-seam',
        },
        {
            'key': 'industrial',
            'title': 'آسانسور صنعتی',
            'description': 'برای محیط‌های صنعتی و پروژه‌هایی که ظرفیت، دوام و شرایط کاری ویژه اهمیت دارد.',
            'icon': 'bi-buildings',
        },
    ]

    return render(request, 'Home/home.html', {
        'packages': packages,
        'usage_elevators': usage_elevators,
        'parts': parts,
        'projects': projects,
        'news': news,
    })


def service(request):
    services = Services.objects.all()
    width = int(request.GET.get("width", 1920))

    if width >= 1400:
        per_page = 8
    elif width >= 992:
        per_page = 6
    elif width >= 768:
        per_page = 4
    else:
        per_page = 4

    paginator = Paginator(services, per_page)
    page_obj = paginator.get_page(request.GET.get('page'))

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        html = render_to_string(
            "Home/partials/service_cards.html",
            {'page_obj': page_obj},
            request=request
        )
        return JsonResponse({
            "html": html,
            "has_next": page_obj.has_next()
        })

    return render(request, 'Home/service.html', {'page_obj': page_obj})


def detail_service(request, id):
    service_detail = get_object_or_404(Services, id=id)
    return render(request, 'Home/detail_service.html', {'service': service_detail})


def new(request):
    sub_news = Sub_news.objects.filter(is_published=True)

    width = int(request.GET.get("width", 1920))

    if width >= 1400:
        per_page = 8
    elif width >= 992:
        per_page = 6
    elif width >= 768:
        per_page = 4
    else:
        per_page = 4

    paginator = Paginator(sub_news, per_page)
    page_obj = paginator.get_page(request.GET.get('page'))

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        html = render_to_string(
            "Home/partials/news_cards.html",
            {'page_obj': page_obj},
            request=request
        )
        return JsonResponse({
            "html": html,
            "has_next": page_obj.has_next()
        })

    return render(request, 'Home/news.html', {
        'sub_news': page_obj,
        'page_obj': page_obj,
    })


def detail_new(request, slug):
    new_detail = get_object_or_404(Sub_news, slug=slug)
    related_articles = Sub_news.objects.filter(
        is_published=True
    ).exclude(pk=new_detail.pk)[:5]
    all_articles = Sub_news.objects.filter(
        is_published=True
    ).exclude(pk=new_detail.pk)[:10]

    description = new_detail.sub_description or ""
    lines = description.splitlines()
    first_line = lines[0] if lines else ""
    remaining_description = "\n".join(lines[1:]) if len(lines) > 1 else ""

    return render(request, 'Home/detail_new.html', {
        'new': new_detail,
        'related_articles': related_articles,
        'all_articles': all_articles,
        'first_line': first_line,
        'remaining_description': remaining_description,
    })


def search_results(request):
    return None


def about(request):
    return render(request, 'Home/about.html')


def contact(request):
    return render(request, 'Home/contact.html')
