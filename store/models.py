from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    parent = models.ForeignKey('self', null=True, blank=True, related_name='children', on_delete=models.CASCADE)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        full_path = [self.name]
        k = self.parent
        while k is not None:
            full_path.append(k.name)
            k = k.parent
        return ' -> '.join(full_path[::-1])

class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products/', blank=True, null=True) # Basic image for the product

    def __str__(self):
        return self.name

class Attribute(models.Model):
    """
    Defines a type of variation, e.g., 'Color', 'Material', 'Size'.
    """
    name = models.CharField(max_length=50) # e.g., "Color"

    def __str__(self):
        return self.name

class ProductVariant(models.Model):
    """
    A specific combination of attributes for a product.
    """
    product = models.ForeignKey(Product, related_name='variants', on_delete=models.CASCADE)
    sku = models.CharField(max_length=50, unique=True)
    price_adjustment = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    stock_quantity = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.product.name} - {self.sku}"
    
    @property
    def final_price(self):
        return self.product.base_price + self.price_adjustment

class VariantAttributeValue(models.Model):
    """
    The value of an attribute for a specific variant.
    e.g., Variant: SKU-123, Attribute: Color, Value: Gold
    """
    variant = models.ForeignKey(ProductVariant, related_name='attribute_values', on_delete=models.CASCADE)
    attribute = models.ForeignKey(Attribute, related_name='values', on_delete=models.CASCADE)
    value = models.CharField(max_length=50) # e.g., "Gold", "Brushed Nickel"

    class Meta:
        unique_together = ('variant', 'attribute')

    def __str__(self):
        return f"{self.attribute.name}: {self.value}"

class Order(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('Shipped', 'Shipped'),
        ('Completed', 'Completed'),
        ('Cancelled', 'Cancelled'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    address = models.TextField()
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')

    def __str__(self):
        return f"Order #{self.id} - {self.user.username}"

    @property
    def total_cost(self):
        return sum(item.total_price for item in self.items.all())

class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    variant = models.ForeignKey(ProductVariant, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    price_at_purchase = models.DecimalField(max_digits=10, decimal_places=2) # Store price at time of purchase

    def __str__(self):
        return f"{self.quantity} x {self.variant.product.name} ({self.variant.sku})"

    @property
    def total_price(self):
        return self.price_at_purchase * self.quantity
