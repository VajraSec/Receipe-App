from django.shortcuts import render, redirect, get_object_or_404
from .models import Receipe
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

@login_required(login_url='/login/')
def receipes(request):
    if request.method == "POST":
        data = request.POST
        receipe_name = data.get('receipe_name')
        receipe_description = data.get('receipe_description')
        receipe_image = request.FILES.get('receipe_image')

        Receipe.objects.create(
            receipe_image=receipe_image,
            receipe_name=receipe_name,
            receipe_description=receipe_description,
            user=request.user
        )

        messages.success(request, "Recipe created successfully")
        return redirect('/receipes/')

    # Show only current user's recipes
    queryset = Receipe.objects.filter(user=request.user).order_by('-id')

    if request.GET.get('search'):
        search_query = request.GET.get('search')
        queryset = queryset.filter(receipe_name__icontains=search_query)

    context = {'receipes': queryset}
    return render(request, 'receipes.html', context)


@login_required(login_url='/login/')
def update_receipe(request, id):
    queryset = get_object_or_404(Receipe, id=id, user=request.user)

    if request.method == "POST":
        data = request.POST
        receipe_name = data.get('receipe_name')
        receipe_description = data.get('receipe_description')
        receipe_image = request.FILES.get('receipe_image')

        queryset.receipe_name = receipe_name
        queryset.receipe_description = receipe_description

        if receipe_image:
            queryset.receipe_image = receipe_image

        queryset.save()
        messages.success(request, "Recipe updated successfully")
        return redirect('/receipes/')

    context = {'receipe': queryset}
    return render(request, 'update_receipes.html', context)


@login_required(login_url='/login/')
def delete_receipe(request, id):
    queryset = get_object_or_404(Receipe, id=id, user=request.user)
    queryset.delete()
    messages.success(request, "Recipe deleted successfully")
    return redirect('/receipes/')


###### Authentication Views ######
def login_page(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not User.objects.filter(username=username).exists():
            messages.error(request, "User does not exist")
            return redirect('/login/')

        user = authenticate(username=username, password=password)

        if user is None:
            messages.error(request, "Invalid username or password")
            return redirect('/login/')
        else:
            login(request, user)
            return redirect('/receipes/')

    return render(request, 'login.html')


def logout_page(request):
    logout(request)
    return redirect('/login/')


def register(request):
    if request.method == "POST":
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        # Validation
        if not all([first_name, last_name, username, password]):
            messages.error(request, "All fields are required")
            return redirect('/register/')
        
        if len(username) < 3:
            messages.error(request, "Username must be at least 3 characters long")
            return redirect('/register/')
        
        if len(password) < 6:
            messages.error(request, "Password must be at least 6 characters long")
            return redirect('/register/')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('/register/')

        user = User.objects.create(
            first_name=first_name,
            last_name=last_name,
            username=username
        )

        user.set_password(password)
        user.save()
        messages.success(request, "Account created successfully! Please login.")
        return redirect('/login/')

    return render(request, 'register.html')
