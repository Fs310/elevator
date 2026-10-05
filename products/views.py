from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from coupon.models import Coupons
from Home.models import Client

from .cart import Cart
from .forms import AddToCartForm, CheckoutForm
from .models import Order, OrderItem, Product, ProductCategory


def product_list(request):
    products = Product.objects.filter(
        is_active=True,
        category__is_active=True,
    ).select_related('category')

    category_slug = request.GET.get('category')
    if category_slug:
        selected_category = get_object_or_404(
            ProductCategory,
            slug=category_slug,
            is_active=True,
        )
        category_ids = [selected_category.pk]
        current_level = [selected_category.pk]

        while current_level:
            children = list(
                ProductCategory.objects.filter(
                    parent_id__in=current_level,
                    is_active=True,
                ).values_list('pk', flat=True)
            )
            category_ids.extend(children)
            current_level = children

        products = products.filter(category_id__in=category_ids)

    categories = ProductCategory.objects.filter(
        parent__isnull=True,
        is_active=True,
    ).prefetch_related('children')
    return render(request, 'products/product_list.html', {
        'products': products,
        'categories': categories,
    })


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related('category'),
        slug=slug,
        is_active=True,
        category__is_active=True,
    )
    form = AddToCartForm()
    return render(request, 'products/product_detail.html', {
        'product': product,
        'form': form,
    })


def cart_detail(request):
    cart = Cart(request)
    items = list(cart.items())
    return render(request, 'products/cart.html', {
        'cart': cart,
        'items': items,
        'subtotal': cart.subtotal(),
    })


def cart_add(request, pk):
    if request.method != 'POST':
        return redirect('products:detail', slug=get_object_or_404(Product, pk=pk).slug)

    product = get_object_or_404(Product, pk=pk, is_active=True)
    form = AddToCartForm(request.POST)

    if form.is_valid():
        quantity = form.cleaned_data['quantity']
        if product.stock <= 0:
            messages.error(request, 'این قطعه در حال حاضر موجود نیست.')
        else:
            if quantity > product.stock:
                messages.warning(request, 'تعداد درخواستی بیشتر از موجودی است.')
            Cart(request).add(product, quantity)
            messages.success(request, 'قطعه به سبد خرید اضافه شد.')
            return redirect('products:cart')
    return render(request, 'products/product_detail.html', {'product': product, 'form': form})


def cart_update(request, pk):
    if request.method != 'POST':
        return redirect('products:cart')

    product = get_object_or_404(Product, pk=pk)
    form = AddToCartForm(request.POST)

    if form.is_valid():
        Cart(request).set_quantity(product, form.cleaned_data['quantity'])
    return redirect('products:cart')


def cart_remove(request, pk):
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=pk)
        Cart(request).remove(product)
    return redirect('products:cart')


@login_required(login_url='accounts:login')
def checkout(request):
    cart = Cart(request)
    items = list(cart.items())

    if not items:
        messages.info(request, 'سبد خرید شما خالی است.')
        return redirect('products:list')

    client = Client.objects.filter(user=request.user).first()
    profile = getattr(request.user, 'profile', None)

    initial = {}
    if request.user.get_full_name():
        initial['recipient_name'] = request.user.get_full_name()
    if profile and profile.tel:
        initial['mobile'] = profile.tel
    if profile and profile.city:
        initial['city'] = profile.city
    if profile and profile.address:
        initial['address'] = profile.address

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            coupon = None
            discount_amount = 0

            coupon_code = form.cleaned_data['coupon_code'].strip()
            if coupon_code:
                coupon = Coupons.objects.filter(code__iexact=coupon_code).first()
                if not coupon or not coupon.expire():
                    form.add_error('coupon_code', 'کد تخفیف معتبر نیست یا منقضی شده است.')
                    return render(request, 'products/checkout.html', {
                        'form': form,
                        'items': items,
                        'subtotal': cart.subtotal(),
                    })
                discount_amount = (cart.subtotal() * coupon.discount) // 100

            with transaction.atomic():
                locked_products = {
                    product.pk: product
                    for product in Product.objects.select_for_update().filter(
                        pk__in=[item['product'].pk for item in items],
                        is_active=True,
                    )
                }

                fresh_items = []
                subtotal = 0
                for item in items:
                    product = locked_products.get(item['product'].pk)
                    quantity = item['quantity']

                    if not product or quantity > product.stock:
                        messages.error(
                            request,
                            f'موجودی «{item["product"].name}» تغییر کرده است. سبد خرید را بررسی کنید.',
                        )
                        return redirect('products:cart')

                    fresh_items.append((product, quantity))
                    subtotal += product.price * quantity

                if coupon:
                    discount_amount = (subtotal * coupon.discount) // 100

                client = Client.objects.filter(user=request.user).first()
                if not client:
                    existing = Client.objects.filter(tel=form.cleaned_data['mobile']).first()
                    if existing and existing.user_id not in (None, request.user.id):
                        form.add_error('mobile', 'این شماره موبایل قبلاً به حساب دیگری متصل شده است.')
                        return render(request, 'products/checkout.html', {
                            'form': form,
                            'items': items,
                            'subtotal': subtotal,
                        })

                    client = existing or Client.objects.create(
                        Cname=form.cleaned_data['recipient_name'],
                        tel=form.cleaned_data['mobile'],
                        user=request.user,
                    )
                    if client.user_id is None:
                        client.user = request.user
                        client.save(update_fields=['user'])

                total = subtotal - discount_amount

                order = Order.objects.create(
                    client=client,
                    user=request.user,
                    recipient_name=form.cleaned_data['recipient_name'],
                    mobile=form.cleaned_data['mobile'],
                    city=form.cleaned_data['city'],
                    address=form.cleaned_data['address'],
                    postal_code=form.cleaned_data['postal_code'],
                    note=form.cleaned_data['note'],
                    subtotal=subtotal,
                    discount_amount=discount_amount,
                    shipping_amount=0,
                    total_amount=total,
                    coupon=coupon,
                )

                OrderItem.objects.bulk_create([
                    OrderItem(
                        order=order,
                        product=product,
                        product_name=product.name,
                        sku=product.sku,
                        unit_price=product.price,
                        quantity=quantity,
                        total_price=product.price * quantity,
                    )
                    for product, quantity in fresh_items
                ])

            # سفارش فعلاً در وضعیت «در انتظار پرداخت» ایجاد می‌شود.
            # کاهش موجودی باید در مرحله تأیید پرداخت و داخل تراکنش انجام شود.
            cart.clear()
            return redirect('products:order_detail', pk=order.pk)

    else:
        form = CheckoutForm(initial=initial)

    return render(request, 'products/checkout.html', {
        'form': form,
        'items': items,
        'subtotal': cart.subtotal(),
    })


@login_required(login_url='accounts:login')
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related('items'),
        pk=pk,
        user=request.user,
    )
    return render(request, 'products/order_detail.html', {'order': order})
