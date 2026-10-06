from django.db import migrations, models


def seed_services(apps, schema_editor):
    MaintenanceService = apps.get_model('maintenance', 'MaintenanceService')
    services = [
        ('سرویس دوره‌ای آسانسور', 'بازدید منظم برای کاهش خرابی و حفظ عملکرد ایمن آسانسور.', 'در بازدیدهای دوره‌ای وضعیت بخش‌های اصلی، علائم فرسودگی، روشنایی و تجهیزات ایمنی بررسی می‌شود.', 'bi-calendar2-check', 1),
        ('بازدید و عیب‌یابی', 'بررسی دقیق ایرادهای عملکردی پیش از تصمیم‌گیری برای تعمیر.', 'علائم غیرعادی مانند توقف نامنظم، صدای غیرمعمول یا اختلال در تجهیزات بررسی می‌شوند تا علت اصلی مشخص شود.', 'bi-search', 2),
        ('تعمیر و رفع خرابی', 'رفع خرابی‌های مکانیکی و الکتریکی با اولویت ایمنی و بازگشت سریع آسانسور به مدار.', 'پس از تشخیص ایراد، اقدام تعمیراتی متناسب با وضعیت تجهیزات و شرایط بهره‌برداری انجام می‌شود.', 'bi-tools', 3),
        ('نوسازی و بهبود', 'به‌روزرسانی تجهیزات فرسوده و ارتقای عملکرد آسانسورهای موجود.', 'در پروژه‌های نوسازی، تجهیزات و بخش‌هایی که عمر یا عملکرد مناسبی ندارند بررسی و برای بهبود ایمنی، کارایی و تجربه استفاده جایگزین یا اصلاح می‌شوند.', 'bi-arrow-repeat', 4),
    ]
    for title, short_description, description, icon, sort_order in services:
        MaintenanceService.objects.update_or_create(
            slug=title.replace(' ', '-'),
            defaults={
                'title': title,
                'short_description': short_description,
                'description': description,
                'icon': icon,
                'is_featured': True,
                'is_active': True,
                'sort_order': sort_order,
            },
        )


class Migration(migrations.Migration):
    dependencies = [
        ('maintenance', '0002_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='MaintenanceService',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=150, verbose_name='عنوان خدمت')),
                ('slug', models.SlugField(allow_unicode=True, blank=True, max_length=180, unique=True)),
                ('short_description', models.TextField(blank=True, max_length=300, verbose_name='شرح کوتاه')),
                ('description', models.TextField(blank=True, verbose_name='توضیحات کامل')),
                ('icon', models.CharField(blank=True, max_length=80, verbose_name='آیکون Bootstrap')),
                ('image', models.ImageField(blank=True, null=True, upload_to='maintenance_services', verbose_name='تصویر')),
                ('is_featured', models.BooleanField(default=False, verbose_name='نمایش ویژه')),
                ('is_active', models.BooleanField(default=True, verbose_name='فعال')),
                ('sort_order', models.PositiveSmallIntegerField(default=0, verbose_name='ترتیب نمایش')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')),
            ],
            options={
                'verbose_name': 'خدمت نگهداری',
                'verbose_name_plural': 'خدمات نگهداری',
                'ordering': ['sort_order', 'title'],
            },
        ),
        migrations.RunPython(seed_services, migrations.RunPython.noop),
    ]
