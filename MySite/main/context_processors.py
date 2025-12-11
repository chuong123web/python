from .models import Category

def categories_processor(request):
    """Context processor để truyền danh mục vào tất cả templates"""
    categories = Category.objects.all()
    return {'nav_categories': categories}
