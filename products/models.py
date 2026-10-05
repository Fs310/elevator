from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class ProductCategory(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='نام دسته‌بندی')
    slug = models.SlugField(max_length=120, unique=True, allow_unicode=True, blank=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='children',
        verbose_name='دسته‌بندی والد',
    )
    description = models.TextField(blank=True, verbose_name='توضیحات')
    image = models.ImageField(
        upload_to='product_categories',
        null=True,
        blank=True,
        verbose_name='تصویر دسته‌بندی',
    )
    is_featured = models.BooleanField(default=False, verbose_name='نمایش در صفحه اصلی')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')

    class Meta:
        verbose_name = 'دسته‌بندی قطعه'
        verbose_name_plural = 'دسته‌بندی‌های قطعات'
        ordering = ['name']

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(
        ProductCategory,
        on_delete=models.PROTECT,
        related_name='products',
        verbose_name='دسته‌بندی',
    )
    name = models.CharField(max_length=200, verbose_name='نام قطعه')
    slug = models.SlugField(max_length=220, unique=True, allow_unicode=True, blank=True)
    sku = models.CharField(max_length=80, unique=True, verbose_name='کد کالا')
    short_description = models.TextField(max_length=500, blank=True, verbose_name='توضیح کوتاه')
    description = models.TextField(blank=True, verbose_name='توضیحات کامل')
    price = models.PositiveBigIntegerField(
        validators=[MinValueValidator(0)],
        verbose_name='قیمت (تومان)',
    )
    stock = models.PositiveIntegerField(default=0, verbose_name='موجودی')
    image = models.ImageField(upload_to='products', null=True, blank=True, verbose_name='تصویر')
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ایجاد')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')

    class Meta:
        verbose_name = 'قطعه'
        verbose_name_plural = 'قطعات'
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            self.slug = slugify(self.name, allow_unicode=True)
        super().save(*args, **kwargs)

    @property
    def is_in_stock(self):
        return self.is_active and self.stock > 0

    def __str__(self):
        return self.name


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', 'در انتظار پرداخت'),
        ('paid', 'پرداخت شده'),
        ('processing', 'در حال آماده‌سازی'),
        ('shipped', 'ارسال شده'),
        ('completed', 'تکمیل شده'),
        ('cancelled', 'لغو شده'),
    ]

    client = models.ForeignKey(
        'Home.Client',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='orders',
        verbose_name='مشتری',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='product_orders',
        verbose_name='کاربر',
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name='وضعیت سفارش',
    )
    mobile = models.CharField(max_length=11, verbose_name='موبایل')
    recipient_name = models.CharField(max_length=150, verbose_name='نام گیرنده')
    city = models.CharField(max_length=100, verbose_name='شهر')
    address = models.TextField(verbose_name='آدرس ارسال')
    postal_code = models.CharField(max_length=20, blank=True, verbose_name='کد پستی')
    note = models.TextField(blank=True, verbose_name='یادداشت سفارش')
    subtotal = models.PositiveBigIntegerField(default=0, verbose_name='جمع کالاها')
    discount_amount = models.PositiveBigIntegerField(default=0, verbose_name='مبلغ تخفیف')
    shipping_amount = models.PositiveBigIntegerField(default=0, verbose_name='هزینه ارسال')
    total_amount = models.PositiveBigIntegerField(default=0, verbose_name='مبلغ نهایی')
    coupon = models.ForeignKey(
        'coupon.Coupons',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders',
        verbose_name='کوپن تخفیف',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='زمان ثبت')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='آخرین ویرایش')

    class Meta:
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش‌ها'
        ordering = ['-created_at']

    def __str__(self):
        return f'سفارش #{self.pk}'


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='سفارش',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name='order_items',
        verbose_name='قطعه',
    )
    product_name = models.CharField(max_length=200, verbose_name='نام قطعه در سفارش')
    sku = models.CharField(max_length=80, verbose_name='کد کالا در سفارش')
    unit_price = models.PositiveBigIntegerField(verbose_name='قیمت واحد')
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        verbose_name='تعداد',
    )
    total_price = models.PositiveBigIntegerField(default=0, verbose_name='مبلغ کل')

    class Meta:
        verbose_name = 'قلم سفارش'
        verbose_name_plural = 'اقلام سفارش'

    def save(self, *args, **kwargs):
        if self.product_id:
            if not self.product_name:
                self.product_name = self.product.name
            if not self.sku:
                self.sku = self.product.sku
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.product_name} × {self.quantity}'
