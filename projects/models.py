from django.db import models
from django.utils.text import slugify


class Project(models.Model):
    PROJECT_TYPES = [
        ('residential', 'مسکونی'),
        ('commercial', 'تجاری'),
        ('industrial', 'صنعتی'),
        ('other', 'سایر'),
    ]

    client = models.ForeignKey(
        'Home.Client',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='projects',
        verbose_name='کارفرما',
    )
    title = models.CharField(max_length=150, verbose_name='عنوان پروژه')
    slug = models.SlugField(max_length=180, unique=True, allow_unicode=True, blank=True)
    short_description = models.TextField(max_length=300, blank=True, verbose_name='شرح کوتاه')
    description = models.TextField(blank=True, verbose_name='شرح پروژه')
    location = models.CharField(max_length=250, blank=True, verbose_name='موقعیت پروژه')
    full_address = models.TextField(blank=True, verbose_name='آدرس کامل')
    public_location = models.CharField(max_length=250, blank=True, verbose_name='موقعیت قابل نمایش')
    source_row_number = models.PositiveIntegerField(null=True, blank=True, unique=True, verbose_name='ردیف منبع')
    source_request_date = models.CharField(max_length=10, blank=True, verbose_name='تاریخ درخواست منبع')
    construction_year = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='سال ساخت')
    project_type = models.CharField(
        max_length=20,
        choices=PROJECT_TYPES,
        default='residential',
        verbose_name='نوع پروژه',
    )
    elevator_type = models.CharField(max_length=100, blank=True, verbose_name='نوع آسانسور')
    capacity = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='ظرفیت نفر')
    floors = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='تعداد طبقات')
    speed = models.CharField(max_length=80, blank=True, verbose_name='سرعت')
    drive_system = models.CharField(max_length=120, blank=True, verbose_name='سیستم محرکه')
    door_type = models.CharField(max_length=120, blank=True, verbose_name='نوع درب')
    elevator_count = models.PositiveSmallIntegerField(default=1, verbose_name='تعداد آسانسور')
    completion_date = models.DateField(null=True, blank=True, verbose_name='تاریخ اجرا')
    is_own_project = models.BooleanField(default=True, verbose_name='اجراشده توسط شرکت')
    is_featured = models.BooleanField(default=False, verbose_name='پروژه شاخص')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    main_image = models.ImageField(upload_to='projects', null=True, blank=True, verbose_name='تصویر اصلی')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')

    class Meta:
        verbose_name = 'پروژه'
        verbose_name_plural = 'پروژه‌ها'
        ordering = ['-completion_date', '-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class ProjectImage(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name='پروژه',
    )
    image = models.ImageField(upload_to='projects/gallery', verbose_name='تصویر')
    alt_text = models.CharField(max_length=200, blank=True, verbose_name='متن جایگزین')
    sort_order = models.PositiveSmallIntegerField(default=0, verbose_name='ترتیب نمایش')
    is_active = models.BooleanField(default=True, verbose_name='فعال')

    class Meta:
        verbose_name = 'تصویر پروژه'
        verbose_name_plural = 'تصاویر پروژه'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f'{self.project} - تصویر {self.pk or "جدید"}'
