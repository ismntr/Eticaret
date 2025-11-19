import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ceramico_project.settings')
django.setup()

from store.models import Product, Category
from decimal import Decimal

# Get or create categories
faucet_category, _ = Category.objects.get_or_create(
    name='Faucets',
    defaults={'slug': 'faucets'}
)

sink_category, _ = Category.objects.get_or_create(
    name='Sinks',
    defaults={'slug': 'sinks'}
)

# Simple product data (without variants for now - those can be added via admin)
products_data = [
    {
        'name': 'Luxury Chrome Faucet',
        'slug': 'luxury-chrome-faucet',
        'description': 'Premium chrome-finished ceramic faucet with modern minimalist design. Perfect for contemporary bathrooms.',
        'base_price': Decimal('299.99'),
        'category': faucet_category,
        'image': 'products/faucet_chrome.png',
    },
    {
        'name': 'Matte Black Faucet',
        'slug': 'matte-black-faucet',
        'description': 'Sophisticated matte black ceramic faucet. A bold statement piece for luxury bathrooms.',
        'base_price': Decimal('349.99'),
        'category': faucet_category,
        'image': 'products/faucet_black.png',
    },
    {
        'name': 'Brushed Gold Faucet',
        'slug': 'brushed-gold-faucet',
        'description': 'Elegant brushed gold ceramic faucet. Timeless luxury for discerning homeowners.',
        'base_price': Decimal('449.99'),
        'category': faucet_category,
        'image': 'products/faucet_gold.png',
    },
    {
        'name': 'Premium Ceramic Sink',
        'slug': 'premium-ceramic-sink',
        'description': 'Luxury white ceramic sink with elegant oval design. Crafted for modern bathrooms.',
        'base_price': Decimal('199.99'),
        'category': sink_category,
        'image': 'products/sink_white.png',
    },
]

# Create or update products
for product_data in products_data:
    product, created = Product.objects.update_or_create(
        slug=product_data['slug'],
        defaults=product_data
    )
    
    if created:
        print(f"✓ Created product: {product.name}")
    else:
        print(f"✓ Updated product: {product.name}")

print("\n" + "="*60)
print("SUMMARY")
print("="*60)
print(f"Total products: {Product.objects.count()}")
print("\nProducts:")
for product in Product.objects.all():
    print(f"  • {product.name} - ${product.base_price}")
    print(f"    Image: {product.image}")
    print()
