import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Product, ProductVariant, Order, OrderItem

def product_list(request):
    products = Product.objects.all()
    return render(request, 'store/product_list.html', {'products': products})

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    variants = product.variants.all()
    
    # Serialize variant data for JS
    variants_data = []
    for variant in variants:
        attributes = {}
        for val in variant.attribute_values.all():
            attributes[val.attribute.name] = val.value
            
        variants_data.append({
            'id': variant.id,
            'sku': variant.sku,
            'price_adjustment': float(variant.price_adjustment),
            'stock': variant.stock_quantity,
            'attributes': attributes
        })
        
    # Get all unique attributes available for this product
    available_attributes = {}
    for variant in variants:
        for val in variant.attribute_values.all():
            if val.attribute.name not in available_attributes:
                available_attributes[val.attribute.name] = set()
            available_attributes[val.attribute.name].add(val.value)
            
    return render(request, 'store/product_detail.html', {
        'product': product,
        'variants_data': json.dumps(variants_data),
        'available_attributes': available_attributes
    })

def add_to_cart(request, variant_id):
    cart = request.session.get('cart', {})
    variant_id_str = str(variant_id)
    
    if variant_id_str in cart:
        cart[variant_id_str] += 1
    else:
        cart[variant_id_str] = 1
        
    request.session['cart'] = cart
    return redirect('cart_detail')

def cart_detail(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total_price = 0
    
    for variant_id, quantity in cart.items():
        variant = get_object_or_404(ProductVariant, id=variant_id)
        total_price += variant.final_price * quantity
        cart_items.append({
            'variant': variant,
            'quantity': quantity,
            'total_price': variant.final_price * quantity
        })
        
    return render(request, 'store/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price
    })

@login_required
def checkout(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        address = request.POST.get('address')
        city = request.POST.get('city')
        postal_code = request.POST.get('postal_code')
        
        order = Order.objects.create(
            user=request.user,
            full_name=full_name,
            address=address,
            city=city,
            postal_code=postal_code,
            status='Pending'
        )
        
        cart = request.session.get('cart', {})
        for variant_id, quantity in cart.items():
            variant = get_object_or_404(ProductVariant, id=variant_id)
            OrderItem.objects.create(
                order=order,
                variant=variant,
                quantity=quantity,
                price_at_purchase=variant.final_price
            )
            
        # Clear cart
        request.session['cart'] = {}
        return render(request, 'store/checkout_success.html', {'order': order})
        
    return render(request, 'store/checkout.html')
