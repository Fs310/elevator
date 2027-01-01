from django.contrib.auth.models import User
from django.db import models
from django.utils.text import slugify


class Sub_news(models.Model):
    sub_titer = models.CharField(max_length=50, null=True, blank=True, verbose_name='عنوان')
    slug = models.SlugField(unique=True, blank=True, allow_unicode=True)
    sub_summary = models.TextField(max_length=50, blank=True, null=True, verbose_name='شرح مختصر')
    sub_description = models.TextField(blank=True, null=True, verbose_name='توضیحات')
    sub_create_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    sub_update_date = models.DateTimeField(auto_now=True, verbose_name='تاریخ ویرایش')
    is_published = models.BooleanField(default=False)
    reading_time = models.PositiveSmallIntegerField(default=5, verbose_name='زمان مطالعه (دقیقه)')
    views = models.CharField(max_length=25, null=True, blank=True, verbose_name='تعداد مشاهده')
    sub_img = models.ImageField(upload_to='blog', null=True, blank=True, verbose_name='تصویر مقاله')
    sub_img_thumb = models.ImageField(
        upload_to='blog/thumbs',
        null=True,
        blank=True,
        editable=False,
        verbose_name='تصویر 16:9',
    )

    class Meta:
        verbose_name = 'مقاله'
        verbose_name_plural = 'مقالات'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.sub_titer or '', allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.sub_titer or ''


class Client(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='client',
        verbose_name='کاربر',
    )
    Cname = models.CharField(max_length=100, verbose_name='نام مشتری')
    Fullname = models.CharField(max_length=100, verbose_name='نام و نام خانوادگی مشتری')
    tel = models.CharField(max_length=11, unique=True, blank=True, null=True, verbose_name='شماره تماس')

    class Meta:
        verbose_name = 'مشتری'
        verbose_name_plural = 'مشتری‌ها'

    def __str__(self):
        return self.Cname or self.tel
