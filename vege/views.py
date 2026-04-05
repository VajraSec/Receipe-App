from django.shortcuts import render, redirect, get_object_or_404
from .models import Receipe, RecipeReview
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Avg, Count, F, Q
from django.db.models.functions import Coalesce
from django.views.decorators.http import require_POST


def _normalize_sort(sort_value):
    valid_sorts = {'recent', 'popular', 'quickest', 'favorites', 'toprated'}
    if sort_value in valid_sorts:
        return sort_value
    return 'recent'


def _normalize_category(category_value):
    valid_categories = {item[0] for item in Receipe.CATEGORY_CHOICES}
    if category_value in valid_categories:
        return category_value
    return ''


def _apply_recipe_filters(queryset, request):
    search_query = request.GET.get('search', '').strip()
    category_query = _normalize_category(request.GET.get('category', '').strip())
    sort_query = _normalize_sort(request.GET.get('sort', 'recent').strip())

    if search_query:
        queryset = queryset.filter(
            Q(receipe_name__icontains=search_query)
            | Q(receipe_description__icontains=search_query)
        )

    if category_query:
        queryset = queryset.filter(category=category_query)

    if sort_query == 'popular':
        queryset = queryset.order_by('-receipe_view_count', '-id')
    elif sort_query == 'quickest':
        queryset = queryset.order_by('cooking_time_minutes', '-id')
    elif sort_query == 'favorites':
        queryset = queryset.order_by('-favorites_total', '-id')
    elif sort_query == 'toprated':
        queryset = queryset.order_by('-avg_rating', '-reviews_total', '-id')
    else:
        queryset = queryset.order_by('-id')

    return queryset, search_query, category_query, sort_query

@login_required(login_url='/login/')
def receipes(request):
    if request.method == "POST":
        data = request.POST
        receipe_name = data.get('receipe_name', '').strip()
        receipe_description = data.get('receipe_description', '').strip()
        receipe_image = request.FILES.get('receipe_image')
        category = _normalize_category(data.get('category', '').strip())
        is_public = data.get('is_public') == 'on'

        try:
            cooking_time_minutes = int(data.get('cooking_time_minutes', '0'))
        except ValueError:
            cooking_time_minutes = 0

        if not receipe_name or not receipe_description:
            messages.error(request, "Recipe name and description are required")
            return redirect('/receipes/')

        if not category:
            messages.error(request, "Please select a valid category")
            return redirect('/receipes/')

        if cooking_time_minutes <= 0:
            messages.error(request, "Cooking time must be a positive number")
            return redirect('/receipes/')

        Receipe.objects.create(
            receipe_image=receipe_image,
            receipe_name=receipe_name,
            receipe_description=receipe_description,
            category=category,
            cooking_time_minutes=cooking_time_minutes,
            is_public=is_public,
            user=request.user
        )

        messages.success(request, "Recipe created successfully")
        return redirect('/receipes/')

    queryset = Receipe.objects.filter(user=request.user).annotate(
        favorites_total=Count('favorites', distinct=True),
        reviews_total=Count('reviews', distinct=True),
        avg_rating=Coalesce(Avg('reviews__rating'), 0.0),
    )
    queryset, search_query, category_query, sort_query = _apply_recipe_filters(queryset, request)

    paginator = Paginator(queryset, 5)
    page_obj = paginator.get_page(request.GET.get('page'))
    favorite_ids = set(request.user.favorite_receipes.values_list('id', flat=True))

    context = {
        'receipes': page_obj.object_list,
        'page_obj': page_obj,
        'search_query': search_query,
        'category_query': category_query,
        'sort_query': sort_query,
        'category_choices': Receipe.CATEGORY_CHOICES,
        'favorite_ids': favorite_ids,
    }
    return render(request, 'receipes.html', context)


@login_required(login_url='/login/')
def update_receipe(request, id):
    queryset = get_object_or_404(Receipe, id=id, user=request.user)

    if request.method == "POST":
        data = request.POST
        receipe_name = data.get('receipe_name', '').strip()
        receipe_description = data.get('receipe_description', '').strip()
        receipe_image = request.FILES.get('receipe_image')
        category = _normalize_category(data.get('category', '').strip())
        is_public = data.get('is_public') == 'on'

        try:
            cooking_time_minutes = int(data.get('cooking_time_minutes', '0'))
        except ValueError:
            cooking_time_minutes = 0

        if not receipe_name or not receipe_description:
            messages.error(request, "Recipe name and description are required")
            return redirect(f'/update-receipe/{id}/')

        if not category:
            messages.error(request, "Please select a valid category")
            return redirect(f'/update-receipe/{id}/')

        if cooking_time_minutes <= 0:
            messages.error(request, "Cooking time must be a positive number")
            return redirect(f'/update-receipe/{id}/')

        queryset.receipe_name = receipe_name
        queryset.receipe_description = receipe_description
        queryset.category = category
        queryset.cooking_time_minutes = cooking_time_minutes
        queryset.is_public = is_public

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


@login_required(login_url='/login/')
def explore_receipes(request):
    queryset = Receipe.objects.filter(is_public=True).select_related('user').annotate(
        favorites_total=Count('favorites', distinct=True),
        reviews_total=Count('reviews', distinct=True),
        avg_rating=Coalesce(Avg('reviews__rating'), 0.0),
    )
    queryset, search_query, category_query, sort_query = _apply_recipe_filters(queryset, request)

    paginator = Paginator(queryset, 6)
    page_obj = paginator.get_page(request.GET.get('page'))
    favorite_ids = set(request.user.favorite_receipes.values_list('id', flat=True))

    context = {
        'receipes': page_obj.object_list,
        'page_obj': page_obj,
        'search_query': search_query,
        'category_query': category_query,
        'sort_query': sort_query,
        'category_choices': Receipe.CATEGORY_CHOICES,
        'favorite_ids': favorite_ids,
    }
    return render(request, 'explore_receipes.html', context)


@login_required(login_url='/login/')
def receipe_detail(request, id):
    receipe = get_object_or_404(Receipe.objects.select_related('user'), id=id)

    if not receipe.is_public and receipe.user != request.user:
        messages.error(request, "You do not have permission to view this recipe")
        return redirect('/explore/')

    if receipe.user != request.user:
        Receipe.objects.filter(id=receipe.id).update(
            receipe_view_count=F('receipe_view_count') + 1
        )
        receipe.refresh_from_db()

    reviews = receipe.reviews.select_related('user').all()
    user_review = reviews.filter(user=request.user).first()

    context = {
        'receipe': receipe,
        'is_favorite': receipe.favorites.filter(id=request.user.id).exists(),
        'reviews': reviews,
        'user_review': user_review,
        'average_rating': receipe.average_rating(),
        'review_count': receipe.review_count(),
    }
    return render(request, 'recipe_detail.html', context)


@require_POST
@login_required(login_url='/login/')
def toggle_favorite(request, id):
    receipe = get_object_or_404(Receipe, id=id)

    if not receipe.is_public and receipe.user != request.user:
        messages.error(request, "You do not have permission to modify this recipe")
        return redirect('/receipes/')

    if receipe.favorites.filter(id=request.user.id).exists():
        receipe.favorites.remove(request.user)
        messages.success(request, "Recipe removed from favorites")
    else:
        receipe.favorites.add(request.user)
        messages.success(request, "Recipe added to favorites")

    next_url = request.POST.get('next', '').strip()
    if not next_url:
        next_url = request.META.get('HTTP_REFERER', '/explore/')
    return redirect(next_url)


@require_POST
@login_required(login_url='/login/')
def submit_review(request, id):
    receipe = get_object_or_404(Receipe, id=id)

    if not receipe.is_public and receipe.user != request.user:
        messages.error(request, "You do not have permission to review this recipe")
        return redirect('/explore/')

    try:
        rating = int(request.POST.get('rating', '0'))
    except ValueError:
        rating = 0

    comment = request.POST.get('comment', '').strip()

    if rating < 1 or rating > 5:
        messages.error(request, "Rating must be between 1 and 5")
        return redirect(f'/receipe/{id}/')

    RecipeReview.objects.update_or_create(
        receipe=receipe,
        user=request.user,
        defaults={
            'rating': rating,
            'comment': comment,
        }
    )
    messages.success(request, "Your review has been saved")

    next_url = request.POST.get('next', '').strip()
    if not next_url:
        next_url = f'/receipe/{id}/'
    return redirect(next_url)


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
