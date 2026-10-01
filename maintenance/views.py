from django.shortcuts import render


def visit_request(request):
    return render(request, 'maintenance/visit_request.html')


def dashboard(request):
    return render(request, 'maintenance/dashboard.html')
