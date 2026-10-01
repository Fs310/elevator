from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.shortcuts import render, redirect, reverse
from django.utils.encoding import force_str, force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode

from .forms import *
from .models import *


User = get_user_model()


class EmailToken(default_token_generator.__class__):
    pass


def user_registration(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                first_name=form.cleaned_data['firstname'],
                last_name=form.cleaned_data['lastname'],
                email='',
                password=form.cleaned_data['password2'],
            )
            user.is_active = True
            user.save(update_fields=['is_active'])
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.tel = form.cleaned_data['tel']
            profile.save(update_fields=['tel'])
            messages.success(request, 'حساب کاربری شما با موفقیت ایجاد شد.')
            return redirect('accounts:login')
    else:
        form = UserRegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(id=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save(update_fields=['is_active'])
        messages.success(request, 'حساب کاربری شما فعال شد.')
        return redirect('accounts:login')

    messages.error(request, 'لینک فعال‌سازی معتبر نیست یا منقضی شده است.')
    return redirect('accounts:user_registration')


def login_user(request):
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            user = authenticate(
                request,
                username=data['username'],
                password=data['password']
            )

            if user is None:
                try:
                    username = User.objects.get(email=data['username']).username
                except User.DoesNotExist:
                    username = None

                if username:
                    user = authenticate(
                        request,
                        username=username,
                        password=data['password']
                    )

            if user is not None:
                login(request, user)
                return redirect('home:homes')

            form.add_error(None, 'نام کاربری، ایمیل یا رمز عبور صحیح نیست.')
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    logout(request)
    return redirect('accounts:login')


@login_required(login_url='accounts:login')
def profile(request):
    user = request.user
    profiles, _ = Profile.objects.get_or_create(user=user)

    if request.method == 'POST':
        form_profile = FormProfile(request.POST, request.FILES, instance=profiles)
        form_user = FormUser(request.POST, instance=user)

        if form_profile.is_valid() and form_user.is_valid():
            form_user.save()
            form_profile.save()
            messages.success(request, 'اطلاعات حساب کاربری با موفقیت ذخیره شد.')
            return redirect('accounts:profile')
    else:
        form_profile = FormProfile(instance=profiles)
        form_user = FormUser(instance=user)

    return render(request, 'accounts/Profile.html', {
        'profiles': profiles,
        'form_user': form_user,
        'form_profile': form_profile,
    })


@login_required(login_url='accounts:login')
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'رمز عبور با موفقیت تغییر کرد.')
            return redirect('accounts:profile')
    else:
        form = PasswordChangeForm(request.user)

    return render(request, 'accounts/change_pass.html', {'form': form})


def custom_password_reset_request(request):
    if request.method == 'POST':
        form = CustomPasswordResetForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data['email']
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                user = None

            if user:
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = default_token_generator.make_token(user)
                reset_link = request.build_absolute_uri(
                    reverse('accounts:password_reset_confirm', args=[uid, token])
                )
                send_mail(
                    'بازیابی رمز عبور سانا صنعت',
                    f'برای تغییر رمز عبور از لینک زیر استفاده کنید:\n{reset_link}',
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )

            return render(request, 'accounts/password_reset_done.html')
    else:
        form = CustomPasswordResetForm()

    return render(request, 'accounts/password_reset_form.html', {'form': form})


def password_reset_confirm(request, uidb64, token, password=None):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (User.DoesNotExist, ValueError, TypeError, OverflowError):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = CustomSetPasswordForm(request.POST)
            if form.is_valid():
                user.set_password(form.cleaned_data['new_pass1'])
                user.save()
                return render(request, 'accounts/password_reset_complete.html')
        else:
            form = CustomSetPasswordForm()

        return render(request, 'accounts/password_reset_confirm.html', {'form': form})

    return redirect('accounts:login')
