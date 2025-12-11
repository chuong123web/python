from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_page, name='home'),
    path('about/', views.about_page, name='about'),
    path('login/', views.login_page, name='login'),
    path('logout/', views.logout_page, name='logout'),
    path('register/', views.register_page, name='register'),
    path('tim-kiem/', views.search_page, name='search'),
    path('api/search/', views.search_api, name='search_api'),
    path('san-pham/<int:product_id>/', views.product_detail, name='product_detail'),
    path('danh-muc/', views.category_page, name='category'),
    path('danh-muc/<slug:slug>/', views.category_detail, name='category_detail'),
    # Giỏ hàng
    path('gio-hang/', views.cart_page, name='cart'),
    path('gio-hang/them/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('gio-hang/xoa/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('gio-hang/tang/<int:product_id>/', views.increase_quantity, name='increase_quantity'),
    path('gio-hang/giam/<int:product_id>/', views.decrease_quantity, name='decrease_quantity'),
    path('gio-hang/xoa-tat-ca/', views.clear_cart, name='clear_cart'),
    path('api/cart-count/', views.cart_count_api, name='cart_count'),
    # Đơn hàng
    path('don-hang/', views.order_page, name='orders'),
    path('dat-hang/', views.place_order, name='place_order'),
]

