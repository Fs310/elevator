from django import forms


class AddToCartForm(forms.Form):
    quantity = forms.IntegerField(
        min_value=1,
        initial=1,
        label='تعداد',
        widget=forms.NumberInput(attrs={'min': 1}),
    )


class CheckoutForm(forms.Form):
    recipient_name = forms.CharField(max_length=150, label='نام گیرنده')
    mobile = forms.CharField(max_length=11, label='شماره موبایل')
    city = forms.CharField(max_length=100, label='شهر')
    address = forms.CharField(
        label='آدرس',
        widget=forms.Textarea(attrs={'rows': 4}),
    )
    postal_code = forms.CharField(max_length=20, required=False, label='کد پستی')
    note = forms.CharField(
        required=False,
        label='توضیحات سفارش',
        widget=forms.Textarea(attrs={'rows': 3}),
    )
    coupon_code = forms.CharField(
        max_length=100,
        required=False,
        label='کد تخفیف',
    )

    def clean_mobile(self):
        mobile = self.cleaned_data['mobile'].strip()
        mobile = mobile.translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789'))

        if mobile.startswith('+98'):
            mobile = '0' + mobile[3:]
        elif mobile.startswith('98'):
            mobile = '0' + mobile[2:]

        if not mobile.startswith('09') or len(mobile) != 11 or not mobile.isdigit():
            raise forms.ValidationError('شماره موبایل معتبر وارد کنید.')

        return mobile
