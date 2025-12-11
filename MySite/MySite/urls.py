from django.contrib import admin
from django.urls import path, include
from django.db.models import Sum
from main.models import Product, Category, CustomUser, Order

# Override admin index view để truyền dữ liệu thống kê
original_index = admin.site.index

def custom_admin_index(request, extra_context=None):
    extra_context = extra_context or {}
    
    # Thống kê
    extra_context['product_count'] = Product.objects.count()
    extra_context['category_count'] = Category.objects.count()
    extra_context['user_count'] = CustomUser.objects.count()
    extra_context['order_count'] = Order.objects.count()
    extra_context['total_revenue'] = Order.objects.filter(status='delivered').aggregate(total=Sum('total_amount'))['total'] or 0
    
    # Dữ liệu gần đây
    extra_context['recent_orders'] = Order.objects.order_by('-created_at')[:5]
    extra_context['latest_products'] = Product.objects.order_by('-id')[:5]
    extra_context['categories'] = Category.objects.all()
    
    return original_index(request, extra_context=extra_context)

admin.site.index = custom_admin_index

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls')),
]

# Serve media files trong development
from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
