from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.db.models import Sum
from django.utils.html import format_html, mark_safe
from django import forms
from .models import Product, Category, CustomUser, Order, OrderDetail


# Form tùy chỉnh cho Category để chỉnh sửa ID
class CategoryForm(forms.ModelForm):
    id = forms.IntegerField(required=False, label='ID', help_text='ID của danh mục (để trống khi tạo mới)')
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description']
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        # Nếu có ID mới và khác ID hiện tại
        new_id = self.cleaned_data.get('id')
        if new_id and instance.pk and new_id != instance.pk:
            # Lưu ID cũ
            old_id = instance.pk
            # Tạo bản ghi mới với ID mới
            instance.pk = new_id
            if commit:
                instance.save()
                # Cập nhật các sản phẩm liên quan
                from .models import Product
                Product.objects.filter(category_id=old_id).update(category_id=new_id)
                # Xóa bản ghi cũ
                Category.objects.filter(pk=old_id).delete()
        elif commit:
            instance.save()
        return instance


# Custom Admin Site để truyền dữ liệu vào dashboard
class CustomAdminSite(admin.AdminSite):
    site_header = '🛒 Shope Admin'
    site_title = 'Shope Admin'
    index_title = 'Dashboard'


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Quản lý người dùng"""
    list_display = ['username', 'email', 'role', 'phone', 'order_count', 'is_active', 'date_joined', 'actions_buttons']
    list_filter = ['role', 'is_active', 'is_staff', 'date_joined']
    search_fields = ['username', 'email', 'phone']
    list_editable = ['is_active']
    ordering = ['-date_joined']
    actions = ['delete_selected', 'activate_users', 'deactivate_users']
    
    fieldsets = (
        ('Thông tin đăng nhập', {'fields': ('username', 'password')}),
        ('Thông tin cá nhân', {'fields': ('first_name', 'last_name', 'email', 'phone')}),
        ('Phân quyền', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Ngày quan trọng', {'fields': ('last_login', 'date_joined')}),
    )
    
    add_fieldsets = (
        ('Tạo người dùng mới', {
            'classes': ('wide',),
            'fields': ('username', 'email', 'phone', 'role', 'password1', 'password2'),
        }),
    )
    
    def order_count(self, obj):
        count = obj.orders.count()
        return format_html('<span class="badge badge-info">{} đơn</span>', count)
    order_count.short_description = 'Đơn hàng'
    
    def actions_buttons(self, obj):
        return format_html(
            '<a class="btn btn-sm btn-info" href="/admin/main/customuser/{}/change/">✏️</a> '
            '<a class="btn btn-sm btn-danger" href="/admin/main/customuser/{}/delete/" onclick="return confirm(\'Bạn có chắc muốn xóa?\')">🗑️</a>',
            obj.id, obj.id
        )
    actions_buttons.short_description = 'Thao tác'
    
    def activate_users(self, request, queryset):
        queryset.update(is_active=True)
        self.message_user(request, f'Đã kích hoạt {queryset.count()} người dùng.')
    activate_users.short_description = '✅ Kích hoạt người dùng đã chọn'
    
    def deactivate_users(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, f'Đã vô hiệu hóa {queryset.count()} người dùng.')
    deactivate_users.short_description = '❌ Vô hiệu hóa người dùng đã chọn'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Quản lý danh mục sản phẩm"""
    form = CategoryForm
    list_display = ['id', 'name', 'product_count_badge', 'actions_buttons']
    search_fields = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}
    actions = ['delete_selected']
    
    fieldsets = (
        ('Thông tin danh mục', {
            'fields': ('id', 'name', 'slug', 'description')
        }),
    )
    
    def product_count_badge(self, obj):
        count = obj.products.count()
        return format_html('<span class="badge badge-primary">{} sản phẩm</span>', count)
    product_count_badge.short_description = 'Số sản phẩm'
    
    def actions_buttons(self, obj):
        return format_html(
            '<a class="btn btn-sm btn-info" href="/admin/main/category/{}/change/">✏️</a> '
            '<a class="btn btn-sm btn-danger" href="/admin/main/category/{}/delete/" onclick="return confirm(\'Bạn có chắc muốn xóa?\')">🗑️</a>',
            obj.id, obj.id
        )
    actions_buttons.short_description = 'Thao tác'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Quản lý sản phẩm"""
    list_display = ['id', 'image_preview', 'name', 'category_badge', 'price_display', 'actions_buttons']
    list_filter = ['category', 'quantity']
    search_fields = ['name', 'description']
    list_editable = []
    ordering = ['-id']
    list_per_page = 20
    actions = ['delete_selected', 'reset_views', 'set_out_of_stock']
    
    fieldsets = (
        ('Thông tin cơ bản', {
            'fields': ('name', 'category', 'description')
        }),
        ('Hình ảnh', {
            'fields': ('image_file', 'image'),
            'description': 'Upload ảnh từ thiết bị hoặc nhập URL ảnh (ưu tiên file upload)'
        }),
        ('Giá & Kho', {
            'fields': ('price', 'quantity')
        }),
        ('Thống kê', {
            'fields': ('view',),
            'classes': ('collapse',)
        }),
    )
    
    def image_preview(self, obj):
        image_url = obj.image_url
        if image_url:
            return format_html('<img src="{}" style="width:50px; height:50px; object-fit:cover; border-radius:5px;">', image_url)
        return mark_safe('<div style="width:50px; height:50px; background:#4a5568; border-radius:5px;"></div>')
    image_preview.short_description = 'Hình ảnh'
    
    def category_badge(self, obj):
        if obj.category:
            return format_html('<span class="badge badge-success">{}</span>', obj.category.name)
        return mark_safe('<span class="badge badge-secondary">Chưa có</span>')
    category_badge.short_description = 'Danh mục'
    
    def price_display(self, obj):
        price_formatted = '{:,.0f}'.format(obj.price)
        return format_html('<span style="color:#48bb78; font-weight:bold;">{}đ</span>', price_formatted)
    price_display.short_description = 'Giá'
    price_display.admin_order_field = 'price'
    
    def actions_buttons(self, obj):
        return format_html(
            '<a class="btn btn-sm btn-info" href="/admin/main/product/{}/change/">✏️</a> '
            '<a class="btn btn-sm btn-danger" href="/admin/main/product/{}/delete/" onclick="return confirm(\'Bạn có chắc muốn xóa?\')">🗑️</a>',
            obj.id, obj.id
        )
    actions_buttons.short_description = 'Thao tác'
    
    def reset_views(self, request, queryset):
        queryset.update(view=0)
        self.message_user(request, f'Đã reset lượt xem cho {queryset.count()} sản phẩm.')
    reset_views.short_description = '🔄 Reset lượt xem'
    
    def set_out_of_stock(self, request, queryset):
        queryset.update(quantity=0)
        self.message_user(request, f'Đã đặt hết hàng cho {queryset.count()} sản phẩm.')
    set_out_of_stock.short_description = '📦 Đặt hết hàng'


class OrderDetailInline(admin.TabularInline):
    """Inline chi tiết đơn hàng"""
    model = OrderDetail
    extra = 1
    fields = ['product', 'quantity', 'price']
    readonly_fields = []


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Quản lý đơn hàng"""
    list_display = ['order_code', 'customer_info', 'item_count_display', 'total_display', 'status', 'created_at', 'actions_buttons']
    list_editable = ['status']
    list_filter = ['status', 'created_at']
    search_fields = ['order_code', 'customer__username', 'customer__phone']
    ordering = ['-created_at']
    list_per_page = 20
    actions = ['delete_selected', 'mark_processing', 'mark_shipped', 'mark_delivered', 'mark_cancelled']
    inlines = [OrderDetailInline]
    
    fieldsets = (
        ('Thông tin đơn hàng', {
            'fields': ('customer', 'status', 'total_amount')
        }),
        ('Ghi chú', {
            'fields': ('note',),
            'classes': ('collapse',)
        }),
    )
    
    def customer_info(self, obj):
        return format_html(
            '<strong>{}</strong><br><small style="color:#a0aec0;">{}</small>',
            obj.customer.username,
            obj.customer.phone or 'Chưa có SĐT'
        )
    customer_info.short_description = 'Khách hàng'
    
    def item_count_display(self, obj):
        return obj.item_count
    item_count_display.short_description = 'Số SP'
    
    def total_display(self, obj):
        total_formatted = '{:,.0f}'.format(obj.total_amount)
        return format_html('<span style="color:#f6ad55; font-weight:bold;">{}đ</span>', total_formatted)
    total_display.short_description = 'Tổng tiền'
    
    def status_badge(self, obj):
        colors = {
            'pending': '#f6ad55',
            'processing': '#4299e1',
            'shipped': '#9f7aea',
            'delivered': '#48bb78',
            'cancelled': '#fc8181',
        }
        color = colors.get(obj.status, '#a0aec0')
        return format_html(
            '<span style="background:{}; color:white; padding:3px 10px; border-radius:3px; font-size:0.8em;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Trạng thái'
    
    def actions_buttons(self, obj):
        return format_html(
            '<a class="btn btn-sm btn-info" href="/admin/main/order/{}/change/" title="Xem chi tiết">👁️</a> '
            '<a class="btn btn-sm btn-danger" href="/admin/main/order/{}/delete/" onclick="return confirm(\'Bạn có chắc muốn xóa?\')">🗑️</a>',
            obj.id, obj.id
        )
    actions_buttons.short_description = 'Thao tác'
    
    def mark_processing(self, request, queryset):
        queryset.update(status='processing')
        self.message_user(request, f'Đã cập nhật {queryset.count()} đơn hàng.')
    mark_processing.short_description = '🔄 Đánh dấu đang xử lý'
    
    def mark_shipped(self, request, queryset):
        queryset.update(status='shipped')
        self.message_user(request, f'Đã cập nhật {queryset.count()} đơn hàng.')
    mark_shipped.short_description = '🚚 Đánh dấu đang giao'
    
    def mark_delivered(self, request, queryset):
        queryset.update(status='delivered')
        self.message_user(request, f'Đã cập nhật {queryset.count()} đơn hàng.')
    mark_delivered.short_description = '✅ Đánh dấu đã giao'
    
    def mark_cancelled(self, request, queryset):
        queryset.update(status='cancelled')
        self.message_user(request, f'Đã cập nhật {queryset.count()} đơn hàng.')
    mark_cancelled.short_description = '❌ Đánh dấu đã hủy'


# Cấu hình admin site
admin.site.site_header = '🛒 Shope Admin'
admin.site.site_title = 'Shope Admin'
admin.site.index_title = 'Dashboard'