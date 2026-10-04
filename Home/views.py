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

    showroom_items = [
        {
            'key': 'residential',
            'nav_title': 'مسکونی',
            'title': 'آسانسور مسکونی',
            'description': 'طراحی متناسب با معماری ساختمان و نیازهای روزمره ساکنان، با تمرکز بر آسایش، ایمنی و '
                           'هماهنگی با فضای داخلی.',
            'icon': 'bi-house',
            'image': 'img/home lift.jpg',
            'features': [
                'طراحی متناسب با معماری ساختمان',
                'ظرفیت متناسب با نیاز پروژه',
                'تنوع طرح و متریال کابین',
                'امکان انتخاب سیستم محرکه',
            ],
        },
        {
            'key': 'commercial',
            'nav_title': 'تجاری ',
            'title': 'آسانسور تجاری',
            'description': 'راهکاری برای ساختمان‌های تجاری و مراکز پرتردد با توجه به حجم تردد، سرعت جابه‌جایی و تجربه '
                           'کاربران.',
            'icon': 'bi-shop',
            'image': 'img/commercial lift.png',
            'features': [
                'مناسب برای ساختمان‌های پرتردد',
                'تمرکز بر جابه‌جایی روان و سریع',
                'طراحی متناسب با فضای تجاری  ',
                'امکان انتخاب تجهیزات متناسب با کاربری',
            ],
        },
        {
            'key': 'office',
            'nav_title': ' اداری',
            'title': 'آسانسور اداری',
            'description': 'راهکاری برای ساختمان‌های تجاری و مراکز پرتردد با توجه به حجم تردد، سرعت جابه‌جایی و تجربه '
                           'کاربران.',
            'icon': 'bi-building',
            'image': 'img/office lift.webp',
            'features': [
                'مناسب برای ساختمان‌های پرتردد',
                'تمرکز بر جابه‌جایی روان و سریع',
                'طراحی متناسب با فضای اداری',
                'امکان انتخاب تجهیزات متناسب با کاربری',
            ],
        },
        {
            'key': 'hospital',
            'nav_title': 'بیمارستانی',
            'title': 'آسانسور بیمارستانی',
            'description': 'برای مراکز درمانی و فضاهایی که جابه‌جایی تخت، بیمار و تجهیزات به طراحی و ابعاد متناسب '
                           'نیاز دارد.',
            'icon': 'bi-heart-pulse',
            'image': 'img/hospital lift.webp',
            'features': [
                'فضای مناسب برای تخت و تجهیزات',
                'حرکت نرم و کنترل‌شده',
                'طراحی متناسب با محیط درمانی',
                'امکان پیش‌بینی نیازهای ویژه پروژه',
            ],
        },
        {
            'key': 'freight',
            'nav_title': 'باربر',
            'title': 'آسانسور باربر',
            'description': 'برای جابه‌جایی کالا، تجهیزات و بار در پروژه‌هایی که ظرفیت، دوام و سهولت بارگیری اهمیت '
                           'بیشتری دارد.',
            'icon': 'bi-box-seam',
            'image': 'img/freight lift.webp',
            'features': [
                'مناسب برای جابه‌جایی کالا و تجهیزات',
                'طراحی با توجه به ابعاد و وزن بار',
                'توجه به دوام در بهره‌برداری مداوم',
                'امکان تطبیق با شرایط پروژه',
            ],
        },
        {
            'key': 'car',
            'nav_title': 'خودروبر',
            'title': 'آسانسور خودروبر',
            'description': 'این نوع آسانسورها با امکانات و ویژگی‌های خاص خود، فرآیند پارک و خروج خودروها را آسان‌تر '
                           'نموده و امنیت و کارایی را ارتقاء می‌دهند.',
            'icon': 'bi-car-front',
            'image': 'img/car lift.webp',
            'features': [
                ' دارای درب اتوماتیک با سیستم محرکه مجزا ',
                'استفاده از چشم الکترونیکی پرده‌ای دوبعدی یا سه بعدی ',
                'توجه به دوام در بهره‌برداری مداوم',
                'امکان تطبیق با شرایط پروژه',
            ],
        },
    ]

    return render(request, 'Home/home.html', {
        'packages': packages,
        'showroom_items': showroom_items,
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
