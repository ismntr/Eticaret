import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ceramico_project.settings')
django.setup()

from store.models import Product, Category, ProductVariant, Attribute, VariantAttributeValue
from decimal import Decimal

# Get or create a category
category, _ = Category.objects.get_or_create(
    name='Faucets',
    defaults={'slug': 'faucets'}
)

sink_category, _ = Category.objects.get_or_create(
    name='Sinks',
    defaults={'slug': 'sinks'}
)

# Get or create attributes
color_attr, _ = Attribute.objects.get_or_create(name='Color')
finish_attr, _ = Attribute.objects.get_or_create(name='Finish')
size_attr, _ = Attribute.objects.get_or_create(name='Size')

# Create products
products_data = [
    {
        'name': 'Luxury Chrome Faucet',
        'slug': 'luxury-chrome-faucet',
        'description': 'Premium chrome-finished ceramic faucet with modern minimalist design. Perfect for contemporary bathrooms.',
        'base_price': Decimal('299.99'),
        'category': category,
        'image': 'products/faucet_chrome.png',
        'variants': [
            {'color': 'Chrome', 'finish': 'Polished', 'stock_quantity': 15, 'price_adj': Decimal('0.00')},
            {'color': 'Chrome', 'finish': 'Brushed', 'stock_quantity': 12, 'price_adj': Decimal('20.00')},
        ]
    },
    {
        'name': 'Matte Black Faucet',
        'slug': 'matte-black-faucet',
        'description': 'Sophisticated matte black ceramic faucet. A bold statement piece for luxury bathrooms.',
        'base_price': Decimal('349.99'),
        'category': category,
        'image': 'products/faucet_black.png',
        'variants': [
            {'color': 'Black', 'finish': 'Matte', 'stock_quantity': 10, 'price_adj': Decimal('0.00')},
            {'color': 'Black', 'finish': 'Satin', 'stock_quantity': 8, 'price_adj': Decimal('25.00')},
        ]
    },
    {
        'name': 'Brushed Gold Faucet',
        'slug': 'brushed-gold-faucet',
        'description': 'Elegant brushed gold ceramic faucet. Timeless luxury for discerning homeowners.',
        'base_price': Decimal('449.99'),
        'category': category,
        'image': 'products/faucet_gold.png',
        'variants': [
            {'color': 'Gold', 'finish': 'Brushed', 'stock_quantity': 8, 'price_adj': Decimal('0.00')},
            {'color': 'Gold', 'finish': 'Polished', 'stock_quantity': 6, 'price_adj': Decimal('30.00')},
        ]
    },
    {
        'name': 'Premium Ceramic Sink',
        'slug': 'premium-ceramic-sink',
        'description': 'Luxury white ceramic sink with elegant oval design. Crafted for modern bathrooms.',
        'base_price': Decimal('199.99'),
        'category': sink_category,
        'image': 'products/sink_white.png',
        'variants': [
            {'color': 'White', 'size': 'Medium', 'stock_quantity': 20, 'price_adj': Decimal('0.00')},
            {'color': 'White', 'size': 'Large', 'stock_quantity': 15, 'price_adj': Decimal('50.00')},
        ]
    },
]

# Create or update products
for product_data in products_data:
    variants_data = product_data.pop('variants')
    
    # Create or update product
    product, created = Product.objects.update_or_create(
        slug=product_data['slug'],
        defaults=product_data
    )
    
    if created:
        print(f"✓ Created product: {product.name}")
    else:
        print(f"✓ Updated product: {product.name}")
    
    # Create variants
    for variant_data in variants_data:
        # Create variant
        variant, v_created = ProductVariant.objects.get_or_create(
            product=product,
            sku=f"{product.slug}-{'-'.join(variant_data.values().__str__()[:20])}",
            defaults={
                'price_adjustment': variant_data.get('price_adj', Decimal('0.00')),
                'stock_quantity': variant_data.get('stock_quantity', 10)
            }
        )
        
        # Add attributes to variant
        for attr_name, attr_value in variant_data.items():
            if attr_name not in ['stock_quantity', 'price_adj']:
                attr = Attribute.objects.get(name=attr_name.capitalize())
                VariantAttributeValue.objects.get_or_create(
                    variant=variant,
                    attribute=attr,
                    value=attr_value
                )
        
        if v_created:
            print(f"  → Created variant: {variant_data}")

print("\n" + "="*50)
print("SUMMARY")
print("="*50)
print(f"Total products: {Product.objects.count()}")
print(f"Total variants: {ProductVariant.objects.count()}")
print("\nProducts:")
for product in Product.objects.all():
    print(f"  • {product.name} - ${product.base_price} ({product.variants.count()} variants)")
