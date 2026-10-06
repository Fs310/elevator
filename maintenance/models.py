from django.core.validators import MinValueValidator
from django.db import models


class VisitRequest(models.Model):
    REQUEST_TYPES = [
        ('new_project', 'پروژه جدید'),
        ('maintenance', 'سرویس و نگهداری'),
    ]
    STATUS_CHOICES = [
        ('new', 'جدید'),
        ('contacted', 'تماس گرفته شد'),
        ('in_progress', 'در حال پیگیری'),
        ('converted_project', 'تبدیل به پروژه'),
        ('converted_contract', 'تبدیل به قرارداد'),
        ('closed', 'بسته شده'),
    ]

    client = models.ForeignKey(
        'Home.Client',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='visit_requests',
        verbose_name='مشتری',
    )
    full_name = models.CharField(max_length=100, verbose_name='نام و نام خانوادگی')
    mobile = models.CharField(max_length=11, verbose_name='شماره موبایل')
    request_type = models.CharField(
        max_length=20,
        choices=REQUEST_TYPES,
        verbose_name='نوع درخواست',
    )
    status = models.CharField(
        max_length=25,
        choices=STATUS_CHOICES,
        default='new',
        verbose_name='وضعیت',
    )
    admin_note = models.TextField(blank=True, verbose_name='یادداشت داخلی')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='زمان ثبت')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')

    class Meta:
        verbose_name = 'درخواست بازدید'
        verbose_name_plural = 'درخواست‌های بازدید'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.full_name} - {self.get_request_type_display()}'


class Elevator(models.Model):
    ELEVATOR_TYPES = [
        ('passenger', 'مسافربر'),
        ('freight', 'باربر'),
        ('home', 'هوم‌لیفت'),
        ('panoramic', 'پانوراما'),
        ('car', 'خودروبر'),
        ('other', 'سایر'),
    ]

    client = models.ForeignKey(
        'Home.Client',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='elevators',
        verbose_name='مالک / کارفرما',
    )
    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='elevators',
        verbose_name='پروژه',
    )
    name = models.CharField(max_length=150, verbose_name='عنوان آسانسور')
    elevator_type = models.CharField(
        max_length=20,
        choices=ELEVATOR_TYPES,
        default='passenger',
        verbose_name='نوع آسانسور',
    )
    capacity = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='ظرفیت نفر')
    stops = models.PositiveSmallIntegerField(null=True, blank=True, verbose_name='تعداد توقف')
    address = models.CharField(max_length=300, blank=True, verbose_name='آدرس')
    installation_date = models.DateField(null=True, blank=True, verbose_name='تاریخ نصب')
    notes = models.TextField(blank=True, verbose_name='توضیحات')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')

    class Meta:
        verbose_name = 'آسانسور'
        verbose_name_plural = 'آسانسورها'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class MaintenanceContract(models.Model):
    STATUS_CHOICES = [
        ('draft', 'پیش‌نویس'),
        ('pending', 'در انتظار شروع'),
        ('active', 'فعال'),
        ('expired', 'منقضی'),
        ('cancelled', 'لغوشده'),
    ]

    client = models.ForeignKey(
        'Home.Client',
        on_delete=models.PROTECT,
        related_name='maintenance_contracts',
        verbose_name='کارفرما',
    )
    elevator = models.ForeignKey(
        Elevator,
        on_delete=models.PROTECT,
        related_name='maintenance_contracts',
        verbose_name='آسانسور',
    )
    contract_number = models.CharField(max_length=50, unique=True, verbose_name='شماره قرارداد')
    start_date = models.DateField(verbose_name='تاریخ شروع')
    end_date = models.DateField(verbose_name='تاریخ پایان')
    amount = models.PositiveBigIntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        verbose_name='مبلغ قرارداد',
    )
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name='وضعیت قرارداد',
    )
    description = models.TextField(blank=True, verbose_name='توضیحات')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')

    class Meta:
        verbose_name = 'قرارداد نگهداری'
        verbose_name_plural = 'قراردادهای نگهداری'
        ordering = ['-created_at']

    def __str__(self):
        return self.contract_number


class ServiceRecord(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'برنامه‌ریزی‌شده'),
        ('completed', 'انجام‌شده'),
        ('cancelled', 'لغوشده'),
    ]

    contract = models.ForeignKey(
        MaintenanceContract,
        on_delete=models.PROTECT,
        related_name='service_records',
        verbose_name='قرارداد',
    )
    elevator = models.ForeignKey(
        Elevator,
        on_delete=models.PROTECT,
        related_name='service_records',
        verbose_name='آسانسور',
    )
    service_date = models.DateField(verbose_name='تاریخ سرویس')
    technician_name = models.CharField(max_length=100, blank=True, verbose_name='نام تکنسین')
    description = models.TextField(blank=True, verbose_name='شرح سرویس')
    next_service_date = models.DateField(null=True, blank=True, verbose_name='تاریخ سرویس بعدی')
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='scheduled',
        verbose_name='وضعیت',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')

    class Meta:
        verbose_name = 'سابقه سرویس'
        verbose_name_plural = 'سوابق سرویس'
        ordering = ['-service_date', '-id']

    def __str__(self):
        return f'{self.elevator} - {self.service_date}'

class MaintenanceService(models.Model):
    title = models.CharField(max_length=150, verbose_name='عنوان خدمت')
    slug = models.SlugField(max_length=180, unique=True, allow_unicode=True, blank=True)
    short_description = models.TextField(max_length=300, blank=True, verbose_name='شرح کوتاه')
    description = models.TextField(blank=True, verbose_name='توضیحات کامل')
    icon = models.CharField(max_length=80, blank=True, verbose_name='آیکون Bootstrap')
    image = models.ImageField(upload_to='maintenance_services', null=True, blank=True, verbose_name='تصویر')
    is_featured = models.BooleanField(default=False, verbose_name='نمایش ویژه')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    sort_order = models.PositiveSmallIntegerField(default=0, verbose_name='ترتیب نمایش')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')

    class Meta:
        verbose_name = 'خدمت نگهداری'
        verbose_name_plural = 'خدمات نگهداری'
        ordering = ['sort_order', 'title']

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(self.title, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
