from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.core.exceptions import ValidationError


class Invoice(models.Model):
    TYPE_CHOICES = [
        ('order', 'فروش قطعات'),
        ('project', 'پروژه'),
        ('maintenance', 'قرارداد نگهداری'),
        ('other', 'سایر'),
    ]

    STATUS_CHOICES = [
        ('draft', 'پیش‌نویس'),
        ('issued', 'صادر شده'),
        ('paid', 'پرداخت شده'),
        ('cancelled', 'لغو شده'),
    ]

    client = models.ForeignKey(
        'Home.Client',
        on_delete=models.PROTECT,
        related_name='invoices',
        verbose_name='مشتری',
    )
    invoice_number = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='شماره فاکتور',
    )
    invoice_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        verbose_name='نوع فاکتور',
    )
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name='وضعیت',
    )

    order = models.ForeignKey(
        'products.Order',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='invoices',
        verbose_name='سفارش قطعات',
    )
    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='invoices',
        verbose_name='پروژه',
    )
    maintenance_contract = models.ForeignKey(
        'maintenance.MaintenanceContract',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='invoices',
        verbose_name='قرارداد نگهداری',
    )

    tax_percent = models.PositiveSmallIntegerField(
        default=9,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name='درصد مالیات',
    )
    subtotal = models.PositiveBigIntegerField(default=0, verbose_name='جمع اقلام')
    discount_amount = models.PositiveBigIntegerField(default=0, verbose_name='تخفیف')
    tax_amount = models.PositiveBigIntegerField(default=0, verbose_name='مالیات')
    shipping_amount = models.PositiveBigIntegerField(default=0, verbose_name='هزینه ارسال')
    total_amount = models.PositiveBigIntegerField(default=0, verbose_name='مبلغ نهایی')

    issue_date = models.DateField(null=True, blank=True, verbose_name='تاریخ صدور')
    due_date = models.DateField(null=True, blank=True, verbose_name='تاریخ سررسید')
    notes = models.TextField(blank=True, verbose_name='توضیحات')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')

    class Meta:
        verbose_name = 'فاکتور'
        verbose_name_plural = 'فاکتورها'
        ordering = ['-created_at']

    def clean(self):
        sources = [
            bool(self.order_id),
            bool(self.project_id),
            bool(self.maintenance_contract_id),
        ]
        if sum(sources) > 1:
            raise ValidationError(
                'فاکتور نمی‌تواند همزمان به بیش از یک منبع تجاری متصل باشد.'
            )

        source_type = {
            'order': self.order_id,
            'project': self.project_id,
            'maintenance': self.maintenance_contract_id,
        }
        if self.invoice_type in source_type and not source_type[self.invoice_type]:
            raise ValidationError(
                'منبع فاکتور با نوع انتخاب‌شده مطابقت ندارد.'
            )

    def recalculate(self, save=True):
        self.subtotal = sum(item.total_price for item in self.items.all())
        taxable_amount = max(self.subtotal - self.discount_amount, 0)
        self.tax_amount = (taxable_amount * self.tax_percent) // 100
        self.total_amount = (
            taxable_amount + self.tax_amount + self.shipping_amount
        )
        if save:
            self.save(
                update_fields=[
                    'subtotal',
                    'tax_amount',
                    'total_amount',
                    'updated_at',
                ]
            )

    def __str__(self):
        return self.invoice_number


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='فاکتور',
    )
    title = models.CharField(max_length=250, verbose_name='شرح')
    description = models.CharField(max_length=500, blank=True, verbose_name='توضیحات')
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        verbose_name='تعداد',
    )
    unit_price = models.PositiveBigIntegerField(
        validators=[MinValueValidator(0)],
        verbose_name='قیمت واحد',
    )
    total_price = models.PositiveBigIntegerField(default=0, verbose_name='مبلغ کل')

    class Meta:
        verbose_name = 'قلم فاکتور'
        verbose_name_plural = 'اقلام فاکتور'

    def save(self, *args, **kwargs):
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.title} × {self.quantity}'
