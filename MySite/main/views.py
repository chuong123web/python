
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Product, Category, CustomUser, Order

# API search cho live search
def search_api(request):
    query = request.GET.get('q', '')
    products = []
    if query and len(query) >= 1:
        results = Product.objects.filter(name__icontains=query)[:10]
        products = [{'id': p.id, 'name': p.name, 'price': float(p.price), 'image': p.image_url or ''} for p in results]
    return JsonResponse({'products': products})


# Trang chi tiết sản phẩm
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    # Tăng lượt xem
    product.view += 1
    product.save()
    # Lấy sản phẩm cùng danh mục (trừ sản phẩm hiện tại)
    related_products = []
    if product.category:
        related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:8]
    return render(request, 'main/product_detail.html', {
        'product': product,
        'related_products': related_products
    })


def category_page(request):
    categories = Category.objects.all()
    return render(request, 'main/category.html', {'categories': categories})


# Trang sản phẩm theo danh mục
def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category)
    return render(request, 'main/category_detail.html', {
        'category': category,
        'products': products
    })

def register_page(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        # Kiểm tra mật khẩu khớp nhau
        if password1 != password2:
            messages.error(request, 'Mật khẩu không khớp!')
            return render(request, 'main/register.html')
        
        # Kiểm tra email đã tồn tại
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, 'Email này đã được sử dụng!')
            return render(request, 'main/register.html')
        
        # Tạo tài khoản mới (dùng email làm username)
        user = CustomUser.objects.create_user(
            username=email,
            email=email,
            password=password1,
            role='customer'
        )
        
        messages.success(request, 'Đăng ký thành công! Bạn có thể đăng nhập ngay.')
        return render(request, 'main/register.html')
    
    return render(request, 'main/register.html')

def search_page(request):
    query = request.GET.get('q', '')
    results = []
    if query:
        results = Product.objects.filter(name__icontains=query)
    return render(request, 'main/search.html', {'results': results, 'request': request})

def home_page(request):
    products = Product.objects.all()[:5]
    # In QuerySet
    print("--- 1. In QuerySet ---")
    print(products)
    
    context = {
        'products': products,
        'title': 'Trang chủ MySite',
        'description': 'Chào mừng đến với website Django của bạn!',
        'total_products': Product.objects.count()
    }
    return render(request, 'main/home.html', context)

def about_page(request):
    context = {
        'title': 'Giới thiệu',
        'description': 'Website được xây dựng bằng Django'
    }
    return render(request, 'main/about.html', context)

def login_page(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            
            # Kiểm tra nếu là admin thì chuyển đến trang admin
            if user.is_staff or user.role == 'admin':
                return redirect('/admin/')
            else:
                # Khách hàng thường chuyển về trang chủ
                return redirect('/')
        else:
            messages.error(request, 'Tên đăng nhập hoặc mật khẩu không đúng!')
    
    return render(request, 'main/login.html')

def logout_page(request):
    logout(request)
    return redirect('/')


# ===== GIỎI HÀNG (Session-based) =====

def add_to_cart(request, product_id):
    """Thêm sản phẩm vào giỏ hàng"""
    product = get_object_or_404(Product, id=product_id)
    cart = request.session.get('cart', {})
    
    product_id_str = str(product_id)
    if product_id_str in cart:
        cart[product_id_str]['quantity'] += 1
    else:
        cart[product_id_str] = {
            'name': product.name,
            'price': float(product.price),
            'image': product.image_url or '',
            'quantity': 1
        }
    
    request.session['cart'] = cart
    request.session.modified = True
    
    # Trả về JSON nếu là AJAX request
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        total_items = sum(item['quantity'] for item in cart.values())
        return JsonResponse({'success': True, 'total_items': total_items, 'message': 'Đã thêm vào giỏ hàng!'})
    
    return redirect('cart')


def cart_page(request):
    """Xem giỏ hàng"""
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    
    for product_id, item in cart.items():
        subtotal = item['price'] * item['quantity']
        total += subtotal
        cart_items.append({
            'id': product_id,
            'name': item['name'],
            'price': item['price'],
            'image': item['image'],
            'quantity': item['quantity'],
            'subtotal': subtotal
        })
    
    return render(request, 'main/cart.html', {
        'cart_items': cart_items,
        'total': total
    })


def remove_from_cart(request, product_id):
    """Xóa sản phẩm khỏi giỏ hàng"""
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        del cart[product_id_str]
        request.session['cart'] = cart
        request.session.modified = True
    
    total = sum(item['price'] * item['quantity'] for item in cart.values())
    total_items = sum(item['quantity'] for item in cart.values())
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'total': total,
            'total_items': total_items,
            'cart_empty': len(cart) == 0
        })
    return redirect('cart')


def cart_count_api(request):
    """API trả về số lượng sản phẩm trong giỏ"""
    cart = request.session.get('cart', {})
    total_items = sum(item['quantity'] for item in cart.values())
    return JsonResponse({'count': total_items})


def increase_quantity(request, product_id):
    """Tăng số lượng sản phẩm"""
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)
    new_quantity = 0
    subtotal = 0
    
    if product_id_str in cart:
        cart[product_id_str]['quantity'] += 1
        new_quantity = cart[product_id_str]['quantity']
        subtotal = cart[product_id_str]['price'] * new_quantity
        request.session['cart'] = cart
        request.session.modified = True
    
    # Tính tổng
    total = sum(item['price'] * item['quantity'] for item in cart.values())
    total_items = sum(item['quantity'] for item in cart.values())
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'quantity': new_quantity,
            'subtotal': subtotal,
            'total': total,
            'total_items': total_items
        })
    return redirect('cart')


def decrease_quantity(request, product_id):
    """Giảm số lượng sản phẩm"""
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)
    new_quantity = 0
    subtotal = 0
    removed = False
    
    if product_id_str in cart:
        if cart[product_id_str]['quantity'] > 1:
            cart[product_id_str]['quantity'] -= 1
            new_quantity = cart[product_id_str]['quantity']
            subtotal = cart[product_id_str]['price'] * new_quantity
        else:
            del cart[product_id_str]
            removed = True
        request.session['cart'] = cart
        request.session.modified = True
    
    # Tính tổng
    total = sum(item['price'] * item['quantity'] for item in cart.values())
    total_items = sum(item['quantity'] for item in cart.values())
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'quantity': new_quantity,
            'subtotal': subtotal,
            'total': total,
            'total_items': total_items,
            'removed': removed
        })
    return redirect('cart')


def remove_item_ajax(request, product_id):
    """Xóa sản phẩm khỏi giỏ (AJAX)"""
    cart = request.session.get('cart', {})
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        del cart[product_id_str]
        request.session['cart'] = cart
        request.session.modified = True
    
    total = sum(item['price'] * item['quantity'] for item in cart.values())
    total_items = sum(item['quantity'] for item in cart.values())
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'total': total,
            'total_items': total_items,
            'cart_empty': len(cart) == 0
        })
    return redirect('cart')


def clear_cart(request):
    """Xóa tất cả giỏ hàng"""
    request.session['cart'] = {}
    request.session.modified = True
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'cart_empty': True})
    return redirect('cart')


@login_required(login_url='/login/')
def order_page(request):
    """Trang đơn hàng của người dùng"""
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'main/orders.html', {'orders': orders})


import json
from .models import OrderDetail
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

@require_POST
def place_order(request):
    """Đặt hàng từ giỏ hàng"""
    try:
        # Lấy dữ liệu từ request
        data = json.loads(request.body)
        address = data.get('address', '')
        email = data.get('email', '')
        phone = data.get('phone', '')
        
        # Lấy giỏ hàng
        cart = request.session.get('cart', {})
        if not cart:
            return JsonResponse({'success': False, 'message': 'Giỏ hàng trống!'})
        
        # Tính tổng tiền
        total = sum(item['price'] * item['quantity'] for item in cart.values())
        
        # Tạo đơn hàng
        if request.user.is_authenticated:
            customer = request.user
        else:
            # Tạo user tạm hoặc dùng user mặc định
            customer, created = CustomUser.objects.get_or_create(
                username=email,
                defaults={'email': email, 'phone': phone, 'role': 'customer'}
            )
        
        # Cập nhật thông tin người dùng
        if phone:
            customer.phone = phone
            customer.save()
        
        order = Order.objects.create(
            customer=customer,
            total_amount=total,
            note=f"Địa chỉ: {address}\nEmail: {email}\nSĐT: {phone}",
            status='pending'
        )
        
        # Tạo chi tiết đơn hàng
        for product_id, item in cart.items():
            try:
                product = Product.objects.get(id=product_id)
                OrderDetail.objects.create(
                    order=order,
                    product=product,
                    quantity=item['quantity'],
                    price=item['price']
                )
            except Product.DoesNotExist:
                pass
        
        # Xóa giỏ hàng sau khi đặt hàng thành công
        request.session['cart'] = {}
        request.session.modified = True
        
        return JsonResponse({
            'success': True, 
            'message': 'Đặt hàng thành công!',
            'order_code': order.order_code
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)})
