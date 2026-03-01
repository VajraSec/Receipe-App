from django.shortcuts import render

def home(request):
    context = {'page': 'index'}
    return render(request, "home/index.html", context)


def contact(request):
    context = {'page' : 'contact'}
    return render(request, "home/contact.html", context)


def about(request):
    context = {'page' : 'about'}
    return render(request, "home/about.html",context)

