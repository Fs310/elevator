from django.contrib import messages
from django.shortcuts import redirect, render

from Home.models import Client

from .forms import VisitRequestForm
from .models import VisitRequest


def visit_request(request):
    if request.method == 'POST':
        form = VisitRequestForm(request.POST)

        if form.is_valid():
            mobile = form.cleaned_data['mobile']
            full_name = form.cleaned_data['full_name'].strip()

            client = Client.objects.filter(tel=mobile).first()

            if client is None:
                client = Client.objects.create(
                    Cname=full_name,
                    tel=mobile,
                    user=request.user if request.user.is_authenticated else None,
                )
            elif request.user.is_authenticated and client.user_id is None:
                client.user = request.user
                client.save(update_fields=['user'])

            visit = form.save(commit=False)
            visit.client = client
            visit.save()

            messages.success(
                request,
                'درخواست شما با موفقیت ثبت شد. کارشناسان ما برای هماهنگی با شما تماس خواهند گرفت.',
            )
            return redirect('maintenance:visit_request')

    else:
        initial = {}
        if request.user.is_authenticated:
            full_name = request.user.get_full_name()
            profile = getattr(request.user, 'profile', None)

            if full_name:
                initial['full_name'] = full_name
            if profile and profile.tel:
                initial['mobile'] = profile.tel

        form = VisitRequestForm(initial=initial)

    return render(request, 'maintenance/visit_request.html', {'form': form})


def dashboard(request):
    return render(request, 'maintenance/dashboard.html')
