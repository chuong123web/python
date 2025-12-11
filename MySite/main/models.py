from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class CustomUser(AbstractUser):
    """Model người dùng tùy chỉnh"""
    ROLE_CHOICES = (
        ('admin', 'Quản trị viên'),
        ('customer', 'Khách hàng'),
    )
    role = models.CharField('Vai trò', max_length=10, choices=ROLE_CHOICES, default='customer')
    phone = models.CharField('Số điện thoại', max_length=20, blank=True)

    class Meta:
        db_table = 'users_custom'
        verbose_name = 'Người dùng'
        verbose_name_plural = 'Người dùng'

    def __str__(self):
        return self.username


class Category(models.Model):
    """Model danh mục sản phẩm"""
    name = models.CharField('Tên danh mục', max_length=255)
    description = models.TextField('Mô tả', blank=True)
    slug = models.SlugField('Đường dẫn', unique=True)

    class Meta:
        db_table = 'categories'
        verbose_name = 'Danh mục'
        verbose_name_plural = 'Danh mục'
        ordering = ['name']

    def __str__(self):
        return self.name


class Product(models.Model):
    """Model sản phẩm"""
    name = models.CharField('Tên sản phẩm', max_length=255)
    description = models.TextField('Mô tả', blank=True, default='')
    image = models.TextField('URL Hình ảnh', blank=True, default='', help_text='Nhập URL hình ảnh (nếu không upload)')
    image_file = models.ImageField('Upload Hình ảnh', upload_to='products/', blank=True, null=True, help_text='Hoặc upload từ thiết bị')
    price = models.DecimalField('Giá', max_digits=10, decimal_places=2, default=0)
    quantity = models.IntegerField('Số lượng', default=0)
    view = models.IntegerField('Lượt xem', default=0)
    category = models.ForeignKey(
        Category, 
        on_delete=models.CASCADE, 
        related_name='products', 
        null=True, 
        blank=True,
        verbose_name='Danh mục'
    )
    
    @property
    def image_url(self):
        """Trả về URL ảnh - ưu tiên file upload, sau đó là URL"""
        if self.image_file:
            return self.image_file.url
        return self.image

    class Meta:
        db_table = 'products'
        verbose_name = 'Sản phẩm'
        verbose_name_plural = 'Sản phẩm'
        ordering = ['-view']

    def __str__(self):
        return self.name


class Order(models.Model):
    """Model đơn hàng"""
    STATUS_CHOICES = (
        ('pending', 'Chờ xử lý'),
        ('processing', 'Đang xử lý'),
        ('shipped', 'Đang giao'),
        ('delivered', 'Đã giao'),
        ('cancelled', 'Đã hủy'),
    )
    
    order_code = models.CharField('Mã đơn hàng', max_length=20, unique=True, editable=False)
    customer = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='Khách hàng'
    )
    total_amount = models.DecimalField('Tổng tiền', max_digits=12, decimal_places=2, default=0)
    status = models.CharField('Trạng thái', max_length=20, choices=STATUS_CHOICES, default='pending')
    note = models.TextField('Ghi chú', blank=True, default='')
    created_at = models.DateTimeField('Ngày đặt', auto_now_add=True)
    updated_at = models.DateTimeField('Cập nhật', auto_now=True)
    
    class Meta:
        db_table = 'orders'
        verbose_name = 'Đơn hàng'
        verbose_name_plural = 'Đơn hàng'
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        if not self.order_code:
            import random
            import string
            self.order_code = 'DH' + ''.join(random.choices(string.digits + string.ascii_uppercase, k=12))
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f'#{self.order_code}'
    
    @property
    def item_count(self):
        return self.items.count()


class OrderDetail(models.Model):
    """Chi tiết đơn hàng"""
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Đơn hàng'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name='Sản phẩm'
    )
    quantity = models.IntegerField('Số lượng', default=1)
    price = models.DecimalField('Đơn giá', max_digits=10, decimal_places=2)
    
    class Meta:
        db_table = 'order_details'
        verbose_name = 'Chi tiết đơn hàng'
        verbose_name_plural = 'Chi tiết đơn hàng'
    
    def __str__(self):
        return f'{self.product.name} x {self.quantity}'
    
    @property
    def subtotal(self):
        return self.quantity * self.price