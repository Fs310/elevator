from django.contrib import admin

from .models import Order, OrderItem, Product, ProductCategory


@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'is_featured', 'is_active', 'created_at')
    list_filter = ('is_featured', 'is_active')
    search_fields = ('name', 'description', 'parent__name')
    prepopulated_fields = {'slug': ('name',)}
    autocomplete_fields = ('parent',)
    list_editable = ('is_featured', 'is_active')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'sku', 'price', 'stock', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'sku', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('price', 'stock', 'is_active')


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product_name', 'sku', 'unit_price', 'total_price')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'recipient_name', 'mobile', 'status',
        'subtotal', 'discount_amount', 'shipping_amount',
        'total_amount', 'created_at',
    )
    list_filter = ('status', 'created_at')
    search_fields = (
        'recipient_name', 'mobile', 'address',
        'client__Cname', 'client__tel',
    )
    readonly_fields = ('created_at', 'updated_at')
    inlines = [OrderItemInline]
