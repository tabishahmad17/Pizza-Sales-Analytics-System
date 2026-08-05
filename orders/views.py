from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Order

@login_required
def orders_list(request):
    user_orders = Order.objects.filter(user=request.user)
    return render(request, 'orders/orders.html', {
        'orders': user_orders
    })

def order_confirmation(request, order_id):
    order = get_object_or_404(Order, order_id=order_id)
    
    # Calculate status step index (0 to 3) for live tracker progress
    status_steps = {
        'Pending': 1,
        'Preparing': 2,
        'Out for Delivery': 3,
        'Completed': 4,
        'Cancelled': 0
    }
    current_step = status_steps.get(order.status, 1)

    return render(request, 'orders/order_confirmation.html', {
        'order': order,
        'current_step': current_step,
    })

@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    if order.status == 'Pending':
        order.status = 'Cancelled'
        order.save()
        messages.success(request, f"Order #{order.order_id} has been cancelled.")
    else:
        messages.error(request, f"Order #{order.order_id} cannot be cancelled because it is already {order.status}.")
    return redirect('order_confirmation', order_id=order.order_id)
