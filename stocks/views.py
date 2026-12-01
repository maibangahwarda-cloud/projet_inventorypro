from django.shortcuts import render


def home_stocks_view(request):
    return render (request, 'stocks/home.html')
