from django.core.exceptions import ValidationError
from django.db import models
from django.utils.text import slugify


class ElevatorCategory(models.Model):
    CATEGORY_TYPE_CHOICES = [
        ('usage', 'کاربری'),
        ('system', 'سیستم'),
    ]

    category_type = models.CharField(
        max_length=10,
        choices=CATEGORY_TYPE_CHOICES,
        verbose_name='دسته‌بندی',
    )
    title = models.CharField(max_length=120, verbose_name='عنوان')
    slug = models.SlugField(
        max_length=150,
        unique=True,
        allow_unicode=True,
        blank=True,
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='children',
        verbose_name='دسته‌بندی والد',
    )
    short_description = models.TextField(
        max_length=400,
        blank=True,
        verbose_name='شرح کوتاه',
    )
    description = models.TextField(
        blank=True,
        verbose_name='توضیحات',
    )
    icon = models.CharField(
        max_length=80,
        blank=True,
        verbose_name='آیکون Bootstrap',
    )
    image = models.ImageField(
        upload_to='elevator_categories',
        null=True,
        blank=True,
        verbose_name='تصویر',
    )
    is_featured = models.BooleanField(
        default=False,
        verbose_name='نمایش در Showroom',
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='فعال',
    )
    sort_order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='ترتیب نمایش',
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ایجاد',
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='آخرین ویرایش',
    )

    class Meta:
        verbose_name = 'دسته‌بندی آسانسور'
        verbose_name_plural = 'دسته‌بندی‌های آسانسور'
        ordering = ['sort_order', 'title']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)

    def clean(self):
        if self.parent_id:
            if self.parent_id == self.id:
                raise ValidationError({'parent': 'یک دسته‌بندی نمی‌تواند والد خودش باشد.'})
            if self.parent.category_type != self.category_type:
                raise ValidationError({
                    'parent': 'دسته‌بندی والد باید از همان گروه (کاربری یا سیستم) باشد.'
                })

    def __str__(self):
        return self.title


class ElevatorCategoryFeature(models.Model):
    category = models.ForeignKey(
        ElevatorCategory,
        on_delete=models.CASCADE,
        related_name='features',
        verbose_name='دسته‌بندی',
    )
    title = models.CharField(
        max_length=150,
        verbose_name='ویژگی',
    )
    value = models.CharField(
        max_length=250,
        blank=True,
        verbose_name='مقدار',
    )
    sort_order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='ترتیب نمایش',
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='فعال',
    )

    class Meta:
        verbose_name = 'ویژگی دسته‌بندی'
        verbose_name_plural = 'ویژگی‌های دسته‌بندی'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f'{self.category} - {self.title}'


class ElevatorPackage(models.Model):
    title = models.CharField(
        max_length=150,
        verbose_name='عنوان پکیج',
    )
    slug = models.SlugField(
        max_length=180,
        unique=True,
        allow_unicode=True,
        blank=True,
    )
    usage_category = models.ForeignKey(
        ElevatorCategory,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='packages',
        verbose_name='کاربری',
    )
    system_category = models.ForeignKey(
        ElevatorCategory,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='system_packages',
        verbose_name='سیستم آسانسور',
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
    is_featured = models.BooleanField(
        default=False,
        verbose_name='نمایش ویژه',
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='فعال',
    )
    sort_order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='ترتیب نمایش',
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='تاریخ ایجاد',
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='آخرین ویرایش',
    )

    class Meta:
        verbose_name = 'پکیج آسانسور'
        verbose_name_plural = 'پکیج‌های آسانسور'
        ordering = ['sort_order', '-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)

    def clean(self):
        errors = {}

        if self.usage_category and self.usage_category.category_type != 'usage':
            errors['usage_category'] = 'دسته‌بندی کاربری باید از گروه «کاربری» باشد.'

        if self.system_category and self.system_category.category_type != 'system':
            errors['system_category'] = 'دسته‌بندی سیستم باید از گروه «سیستم» باشد.'

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return self.title


class PackageFeature(models.Model):
    package = models.ForeignKey(
        ElevatorPackage,
        on_delete=models.CASCADE,
        related_name='features',
        verbose_name='پکیج',
    )
    title = models.CharField(
        max_length=150,
        verbose_name='ویژگی',
    )
    value = models.CharField(
        max_length=250,
        blank=True,
        verbose_name='مقدار',
    )
    sort_order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name='ترتیب نمایش',
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name='فعال',
    )

    class Meta:
        verbose_name = 'ویژگی پکیج'
        verbose_name_plural = 'ویژگی‌های پکیج'
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f'{self.package} - {self.title}'
