from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import PizzaType, Pizza, Review

def home(request):
    featured_categories = ['Classic', 'Supreme', 'Veggie', 'Chicken']
    featured_pizzas = PizzaType.objects.all()[:6]
    return render(request, 'menu/home.html', {
        'featured_pizzas': featured_pizzas,
        'categories': featured_categories,
    })

def menu_view(request):
    category = request.GET.get('category', 'All')
    search_query = request.GET.get('q', '')

    pizza_types = PizzaType.objects.all()
    if category != 'All':
        pizza_types = pizza_types.filter(pizza_category__iexact=category)
    if search_query:
        pizza_types = pizza_types.filter(pizza_name__icontains=search_query)

    categories = ['All', 'Classic', 'Supreme', 'Veggie', 'Chicken']
    
    return render(request, 'menu/menu.html', {
        'pizza_types': pizza_types,
        'categories': categories,
        'selected_category': category,
        'search_query': search_query,
    })

def pizza_detail(request, pizza_type_id):
    pizza_type = get_object_or_404(PizzaType, pizza_type_id=pizza_type_id)
    pizzas = pizza_type.pizzas.all().order_by('price')

    if request.method == 'POST' and 'rating' in request.POST:
        if not request.user.is_authenticated:
            messages.warning(request, 'Please login to submit a review!')
            return redirect('login')

        rating = int(request.POST.get('rating', 5))
        review_text = request.POST.get('review', '')
        Review.objects.create(
            user=request.user,
            pizza_type=pizza_type,
            rating=rating,
            review=review_text
        )
        messages.success(request, 'Thank you for your review!')
        return redirect('pizza_detail', pizza_type_id=pizza_type_id)

    reviews = pizza_type.reviews.all()[:10]

    return render(request, 'menu/pizza_detail.html', {
        'pizza_type': pizza_type,
        'pizzas': pizzas,
        'reviews': reviews,
    })
