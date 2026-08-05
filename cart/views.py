from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from menu.models import Pizza
from .models import Cart, CartItem
from orders.models import Order, OrderDetail, Payment
from decimal import Decimal
import datetime

def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        session_key = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_key=session_key)
    return cart

def cart_detail(request):
    cart = get_or_create_cart(request)
    delivery_fee = Decimal('3.99') if cart.items.exists() else Decimal('0.00')
    grand_total = cart.total_price + delivery_fee
    return render(request, 'cart/cart.html', {
        'cart': cart,
        'delivery_fee': delivery_fee,
        'grand_total': grand_total
    })

def add_to_cart(request):
    if request.method == 'POST':
        pizza_id = request.POST.get('pizza_id')
        quantity = int(request.POST.get('quantity', 1))
        crust_type = request.POST.get('crust_type', 'Hand Tossed')
        instructions = request.POST.get('special_instructions', '')

        pizza = get_object_or_404(Pizza, pizza_id=pizza_id)
        cart = get_or_create_cart(request)
        
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart, 
            pizza=pizza,
            crust_type=crust_type,
            defaults={'special_instructions': instructions, 'quantity': quantity}
        )

        if not created:
            cart_item.quantity += quantity
            if instructions:
                cart_item.special_instructions = instructions
            cart_item.save()

        messages.success(request, f"Added {pizza.pizza_type.pizza_name} ({pizza.size}, {crust_type}) to your cart!")
        return redirect('cart_detail')
    return redirect('menu')

def update_cart_item(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'increase':
            cart_item.quantity += 1
            cart_item.save()
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
            else:
                cart_item.delete()
        elif action == 'remove':
            cart_item.delete()
    return redirect('cart_detail')

def apply_coupon(request):
    if request.method == 'POST':
        code = request.POST.get('coupon_code', '').strip().upper()
        cart = get_or_create_cart(request)
        raw_total = cart.raw_total

        if code == 'PIZZA20':
            discount = round(raw_total * Decimal('0.20'), 2)
            cart.discount_code = code
            cart.discount_amount = discount
            cart.save()
            messages.success(request, f"Coupon '{code}' applied! You saved ${discount} (20% Off).")
        elif code == 'WELCOME10':
            discount = min(Decimal('10.00'), raw_total)
            cart.discount_code = code
            cart.discount_amount = discount
            cart.save()
            messages.success(request, f"Coupon '{code}' applied! You saved ${discount}.")
        else:
            messages.error(request, f"Invalid coupon code '{code}'. Try PIZZA20 or WELCOME10.")

    return redirect('cart_detail')

def checkout(request):
    cart = get_or_create_cart(request)
    if not cart.items.exists():
        messages.warning(request, "Your cart is empty!")
        return redirect('menu')
    
    delivery_fee = Decimal('3.99')
    grand_total = cart.total_price + delivery_fee

    if request.method == 'POST':
        name = request.POST.get('customer_name')
        email = request.POST.get('customer_email')
        phone = request.POST.get('customer_phone')
        address = request.POST.get('delivery_address')
        payment_method = request.POST.get('payment_method', 'Credit Card')

        now = datetime.datetime.now()
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            order_date=now.date(),
            order_time=now.time(),
            total_amount=grand_total,
            discount_amount=cart.discount_amount,
            estimated_delivery_minutes=30,
            status='Pending',
            customer_name=name,
            customer_email=email,
            customer_phone=phone,
            delivery_address=address
        )

        for item in cart.items.all():
            OrderDetail.objects.create(
                order=order,
                pizza=item.pizza,
                quantity=item.quantity,
                crust_type=item.crust_type,
                special_instructions=item.special_instructions
            )

        # Create Payment Record
        Payment.objects.create(
            order=order,
            payment_method=payment_method,
            payment_status='Completed' if payment_method != 'Cash on Delivery' else 'Pending',
            amount=grand_total
        )

        # Clear cart and discount
        cart.items.all().delete()
        cart.discount_code = ''
        cart.discount_amount = Decimal('0.00')
        cart.save()

        messages.success(request, f"Order #{order.order_id} placed successfully using {payment_method}!")
        return redirect('order_confirmation', order_id=order.order_id)

    return render(request, 'cart/checkout.html', {
        'cart': cart,
        'delivery_fee': delivery_fee,
        'grand_total': grand_total
    })
