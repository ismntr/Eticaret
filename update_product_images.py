import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ceramico_project.settings')
django.setup()

from store.models import Product

# Get the first product (or create demo products if none exist)
products = Product.objects.all()

if products.exists():
    # Assign images to existing products
    product_images = [
        'products/faucet_chrome.png',
        'products/faucet_black.png',
        'products/faucet_gold.png',
        'products/sink_white.png',
    ]
    
    for i, product in enumerate(products[:4]):
        if i < len(product_images):
            product.image = product_images[i]
            product.save()
            print(f"Updated {product.name} with image {product_images[i]}")
else:
    print("No products found in database. Please create products via admin panel first.")

print("\nCurrent products:")
for product in Product.objects.all():
    print(f"- {product.name}: {product.image if product.image else 'No image'}")
