from django import template

register = template.Library()

@register.filter
def format_price(value):
    """Format price with thousand separators"""
    try:
        # Convert to integer and format with commas
        price = int(float(value))
        return "{:,}".format(price).replace(",", ".")
    except (ValueError, TypeError):
        return value
