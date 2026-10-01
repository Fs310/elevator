from django.db import models
from django.utils.text import slugify


class ElevatorPackage(models.Model):
    TYPE_CHOICES = [
        ('passenger', 'مسافربر'),
        ('home', 'هوم‌لیفت'),
        ('freight', 'باربر'),
        ('panoramic', 'پانوراما'),
        ('car', 'خودروبر'),
        ('hospital', 'بیماربر'),
        ('other', 'سایر'),
    ]

    title = models.CharField(max_length=150, verbose_name='عنوان پکیج')
    slug = models.SlugField(max_length=180, unique=True, allow_unicode=True, blank=True)
    elevator_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        verbose_name='نوع آسانسور',
    )
    short_description = models.TextField(
        max_length=300,
        blank=True,
        verbose_name='شرح کوتاه',
    )
    description = models.TextField(
        blank=True,
        verbose_name='توضیحات کامل',
    )
    capacity = models.CharField(
        max_length=80,
        blank=True,
        verbose_name='ظرفیت',
    )
    speed = models.CharField(
        max_length=80,
        blank=True,
        verbose_name='سرعت',
    )
    drive_system = models.CharField(
        max_length=120,
        blank=True,
        verbose_name='سیستم محرکه',
    )
    suitable_for = models.CharField(
        max_length=250,
        blank=True,
        verbose_name='مناسب برای',
    )
    image = models.ImageField(
        upload_to='elevator_packages',
        null=True,
        blank=True,
        verbose_name='تصویر',
    )
    is_featured = models.BooleanField(default=False, verbose_name='نمایش ویژه')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    sort_order = models.PositiveSmallIntegerField(default=0, verbose_name='ترتیب نمایش')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')

    class Meta:
        verbose_name = 'پکیج آسانسور'
        verbose_name_plural = 'پکیج‌های آسانسور'
        ordering = ['sort_order', '-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class PackageFeature(models.Model):
    package = models.ForeignKey(
        ElevatorPackage,
        on_delete=models.CASCADE,
        related_name='features',
        verbose_name='پکیج',
    )
    title = models.CharField(max_length=150, verbose_name='ویژگی')
    value = models.CharField(max_length=250, blank=True, verbose_name='مقدار')
    sort_order = models.PositiveSmallIntegerField(default=0, verbose_name='ترتیب نمایش')
    is_active = models.BooleanField(default=True, verbose_name='فعال')

    class Meta:
        verbose_name = 'ویژگی پکیج'
        verbose_name_plural = 'ویژگی‌های پکیج'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f'{self.package} - {self.title}'
