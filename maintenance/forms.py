from django import forms

from .models import VisitRequest


def normalize_phone(value):
    value = value.strip()
    value = value.translate(
        str.maketrans(
            '۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩',
            '01234567890123456789',
        )
    )

    if value.startswith('+98'):
        value = '0' + value[3:]
    elif value.startswith('98'):
        value = '0' + value[2:]

    return value


class VisitRequestForm(forms.ModelForm):
    class Meta:
        model = VisitRequest
        fields = ['full_name', 'mobile', 'request_type']
        labels = {
            'full_name': 'نام و نام خانوادگی',
            'mobile': 'شماره موبایل',
            'request_type': 'موضوع درخواست',
        }
        widgets = {
            'full_name': forms.TextInput(attrs={
                'autocomplete': 'name',
                'placeholder': 'نام و نام خانوادگی',
            }),
            'mobile': forms.TelInput(attrs={
                'autocomplete': 'tel',
                'inputmode': 'tel',
                'placeholder': 'شماره موبایل',
            }),
            'request_type': forms.RadioSelect,
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['request_type'].choices = [
            (value, label)
            for value, label in self.fields['request_type'].choices
            if value not in ('', None)
        ]

    def clean_mobile(self):
        mobile = normalize_phone(self.cleaned_data['mobile'])

        if not mobile.startswith('09') or len(mobile) != 11 or not mobile.isdigit():
            raise forms.ValidationError('شماره موبایل معتبر وارد کنید.')

        return mobile
