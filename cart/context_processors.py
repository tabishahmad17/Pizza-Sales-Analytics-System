from .models import Cart

def cart_processor(request):
    cart = None
    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
    else:
        session_key = request.session.session_key
        if session_key:
            cart = Cart.objects.filter(session_key=session_key).first()

    total_count = cart.total_items if cart else 0
    return {
        'cart_count': total_count,
        'cart_instance': cart
    }
