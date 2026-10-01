from django.contrib import admin

from .models import Invoice, InvoiceItem


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 1
    fields = ('title', 'description', 'quantity', 'unit_price', 'total_price')
    readonly_fields = ('total_price',)


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = (
        'invoice_number',
        'client',
        'invoice_type',
        'status',
        'subtotal',
        'tax_amount',
        'total_amount',
        'issue_date',
    )
    list_filter = ('invoice_type', 'status', 'issue_date')
    search_fields = (
        'invoice_number',
        'client__Cname',
        'client__tel',
        'order__id',
        'project__title',
        'maintenance_contract__contract_number',
    )
    readonly_fields = (
        'subtotal',
        'tax_amount',
        'total_amount',
        'created_at',
        'updated_at',
    )
    inlines = [InvoiceItemInline]


@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):
    list_display = ('invoice', 'title', 'quantity', 'unit_price', 'total_price')
    search_fields = ('title', 'invoice__invoice_number')
    readonly_fields = ('total_price',)
