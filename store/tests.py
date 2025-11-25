from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from decimal import Decimal
from .models import Category, Product, Attribute, ProductVariant, VariantAttributeValue, Order, OrderItem


class CategoryModelTest(TestCase):
    """Test Category model and hierarchical structure"""
    
    def setUp(self):
        self.parent_category = Category.objects.create(name='Bathroom', slug='bathroom')
        self.child_category = Category.objects.create(
            name='Faucets', 
            slug='faucets',
            parent=self.parent_category
        )
    
    def test_category_creation(self):
        """Test basic category creation"""
        self.assertEqual(self.parent_category.name, 'Bathroom')
        self.assertEqual(self.parent_category.slug, 'bathroom')
        self.assertIsNone(self.parent_category.parent)
    
    def test_category_hierarchy(self):
        """Test parent-child relationship"""
        self.assertEqual(self.child_category.parent, self.parent_category)
        self.assertIn(self.child_category, self.parent_category.children.all())
    
    def test_category_string_representation(self):
        """Test __str__ method shows full path"""
        expected = 'Bathroom -> Faucets'
        self.assertEqual(str(self.child_category), expected)


class ProductModelTest(TestCase):
    """Test Product model"""
    
    def setUp(self):
        self.category = Category.objects.create(name='Faucets', slug='faucets')
        self.product = Product.objects.create(
            category=self.category,
            name='Luxury Chrome Faucet',
            slug='luxury-chrome-faucet',
            description='Premium quality faucet',
            base_price=Decimal('299.99')
        )
    
    def test_product_creation(self):
        """Test product is created correctly"""
        self.assertEqual(self.product.name, 'Luxury Chrome Faucet')
        self.assertEqual(self.product.base_price, Decimal('299.99'))
        self.assertEqual(self.product.category, self.category)
    
    def test_product_string_representation(self):
        """Test __str__ method"""
        self.assertEqual(str(self.product), 'Luxury Chrome Faucet')


class EAVModelTest(TestCase):
    """Test EAV (Entity-Attribute-Value) architecture"""
    
    def setUp(self):
        # Create product
        category = Category.objects.create(name='Faucets', slug='faucets')
        self.product = Product.objects.create(
            category=category,
            name='Test Faucet',
            slug='test-faucet',
            base_price=Decimal('299.99')
        )
        
        # Create attributes
        self.finish_attr = Attribute.objects.create(name='Finish')
        self.material_attr = Attribute.objects.create(name='Material')
        
        # Create variant
        self.variant = ProductVariant.objects.create(
            product=self.product,
            sku='TF-CHROME-BRASS',
            price_adjustment=Decimal('0.00'),
            stock_quantity=10
        )
        
        # Create attribute values
        self.finish_value = VariantAttributeValue.objects.create(
            variant=self.variant,
            attribute=self.finish_attr,
            value='Chrome'
        )
        self.material_value = VariantAttributeValue.objects.create(
            variant=self.variant,
            attribute=self.material_attr,
            value='Brass'
        )
    
    def test_attribute_creation(self):
        """Test attribute creation"""
        self.assertEqual(self.finish_attr.name, 'Finish')
        self.assertEqual(str(self.finish_attr), 'Finish')
    
    def test_variant_creation(self):
        """Test product variant creation"""
        self.assertEqual(self.variant.product, self.product)
        self.assertEqual(self.variant.sku, 'TF-CHROME-BRASS')
        self.assertEqual(self.variant.stock_quantity, 10)
    
    def test_variant_attribute_values(self):
        """Test variant has correct attribute values"""
        values = self.variant.attribute_values.all()
        self.assertEqual(values.count(), 2)
        
        # Check finish value
        finish = values.get(attribute=self.finish_attr)
        self.assertEqual(finish.value, 'Chrome')
        
        # Check material value
        material = values.get(attribute=self.material_attr)
        self.assertEqual(material.value, 'Brass')
    
    def test_variant_final_price_no_adjustment(self):
        """Test final price calculation with no adjustment"""
        expected_price = Decimal('299.99')
        self.assertEqual(self.variant.final_price, expected_price)
    
    def test_variant_final_price_with_adjustment(self):
        """Test final price calculation with price adjustment"""
        # Create gold variant with +$150 adjustment
        gold_variant = ProductVariant.objects.create(
            product=self.product,
            sku='TF-GOLD-BRASS',
            price_adjustment=Decimal('150.00'),
            stock_quantity=5
        )
        
        expected_price = Decimal('299.99') + Decimal('150.00')
        self.assertEqual(gold_variant.final_price, expected_price)
    
    def test_variant_string_representation(self):
        """Test variant __str__ method"""
        expected = 'Test Faucet - TF-CHROME-BRASS'
        self.assertEqual(str(self.variant), expected)
    
    def test_unique_attribute_per_variant(self):
        """Test that a variant can't have duplicate attributes"""
        from django.db import IntegrityError
        
        with self.assertRaises(IntegrityError):
            VariantAttributeValue.objects.create(
                variant=self.variant,
                attribute=self.finish_attr,
                value='Gold'  # Trying to add second finish value
            )


class OrderModelTest(TestCase):
    """Test Order and OrderItem models"""
    
    def setUp(self):
        # Create user
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        
        # Create product and variant
        category = Category.objects.create(name='Faucets', slug='faucets')
        product = Product.objects.create(
            category=category,
            name='Test Faucet',
            slug='test-faucet',
            base_price=Decimal('299.99')
        )
        self.variant1 = ProductVariant.objects.create(
            product=product,
            sku='TF-001',
            price_adjustment=Decimal('0.00'),
            stock_quantity=10
        )
        self.variant2 = ProductVariant.objects.create(
            product=product,
            sku='TF-002',
            price_adjustment=Decimal('50.00'),
            stock_quantity=5
        )
        
        # Create order
        self.order = Order.objects.create(
            user=self.user,
            full_name='Test User',
            address='123 Test St',
            city='Test City',
            postal_code='12345',
            status='Pending'
        )
    
    def test_order_creation(self):
        """Test order is created correctly"""
        self.assertEqual(self.order.user, self.user)
        self.assertEqual(self.order.full_name, 'Test User')
        self.assertEqual(self.order.status, 'Pending')
    
    def test_order_item_creation(self):
        """Test order item creation"""
        order_item = OrderItem.objects.create(
            order=self.order,
            variant=self.variant1,
            quantity=2,
            price_at_purchase=self.variant1.final_price
        )
        
        self.assertEqual(order_item.quantity, 2)
        self.assertEqual(order_item.price_at_purchase, Decimal('299.99'))
    
    def test_order_item_total_price(self):
        """Test order item total price calculation"""
        order_item = OrderItem.objects.create(
            order=self.order,
            variant=self.variant1,
            quantity=3,
            price_at_purchase=Decimal('299.99')
        )
        
        expected_total = Decimal('299.99') * 3
        self.assertEqual(order_item.total_price, expected_total)
    
    def test_order_total_cost(self):
        """Test order total cost with multiple items"""
        # Add first item
        OrderItem.objects.create(
            order=self.order,
            variant=self.variant1,
            quantity=2,
            price_at_purchase=Decimal('299.99')
        )
        
        # Add second item
        OrderItem.objects.create(
            order=self.order,
            variant=self.variant2,
            quantity=1,
            price_at_purchase=Decimal('349.99')
        )
        
        # Total: (299.99 * 2) + (349.99 * 1) = 949.97
        expected_total = Decimal('949.97')
        self.assertEqual(self.order.total_cost, expected_total)
    
    def test_order_string_representation(self):
        """Test order __str__ method"""
        expected = f'Order #{self.order.id} - testuser'
        self.assertEqual(str(self.order), expected)


class ProductListViewTest(TestCase):
    """Test product list view"""
    
    def setUp(self):
        self.client = Client()
        category = Category.objects.create(name='Faucets', slug='faucets')
        
        # Create test products
        Product.objects.create(
            category=category,
            name='Product 1',
            slug='product-1',
            base_price=Decimal('199.99')
        )
        Product.objects.create(
            category=category,
            name='Product 2',
            slug='product-2',
            base_price=Decimal('299.99')
        )
    
    def test_product_list_view_status_code(self):
        """Test product list view returns 200"""
        response = self.client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 200)
    
    def test_product_list_view_template(self):
        """Test correct template is used"""
        response = self.client.get(reverse('product_list'))
        self.assertTemplateUsed(response, 'store/product_list.html')
    
    def test_product_list_view_contains_products(self):
        """Test view contains all products"""
        response = self.client.get(reverse('product_list'))
        self.assertEqual(len(response.context['products']), 2)


class ProductDetailViewTest(TestCase):
    """Test product detail view"""
    
    def setUp(self):
        self.client = Client()
        category = Category.objects.create(name='Faucets', slug='faucets')
        self.product = Product.objects.create(
            category=category,
            name='Test Faucet',
            slug='test-faucet',
            base_price=Decimal('299.99')
        )
        
        # Create attributes
        finish_attr = Attribute.objects.create(name='Finish')
        
        # Create variants
        self.variant1 = ProductVariant.objects.create(
            product=self.product,
            sku='TF-CHROME',
            price_adjustment=Decimal('0.00'),
            stock_quantity=10
        )
        VariantAttributeValue.objects.create(
            variant=self.variant1,
            attribute=finish_attr,
            value='Chrome'
        )
        
        self.variant2 = ProductVariant.objects.create(
            product=self.product,
            sku='TF-GOLD',
            price_adjustment=Decimal('150.00'),
            stock_quantity=3
        )
        VariantAttributeValue.objects.create(
            variant=self.variant2,
            attribute=finish_attr,
            value='Gold'
        )
    
    def test_product_detail_view_status_code(self):
        """Test product detail view returns 200"""
        response = self.client.get(reverse('product_detail', args=[self.product.slug]))
        self.assertEqual(response.status_code, 200)
    
    def test_product_detail_view_template(self):
        """Test correct template is used"""
        response = self.client.get(reverse('product_detail', args=[self.product.slug]))
        self.assertTemplateUsed(response, 'store/product_detail.html')
    
    def test_product_detail_view_contains_variants(self):
        """Test view serializes variant data for JavaScript"""
        response = self.client.get(reverse('product_detail', args=[self.product.slug]))
        
        # Check variants_data is in context
        self.assertIn('variants_data', response.context)
        
        # Check available_attributes
        self.assertIn('available_attributes', response.context)
        attributes = response.context['available_attributes']
        self.assertIn('Finish', attributes)
        self.assertEqual(len(attributes['Finish']), 2)  # Chrome and Gold
    
    def test_product_detail_404_for_invalid_slug(self):
        """Test 404 is returned for non-existent product"""
        response = self.client.get(reverse('product_detail', args=['invalid-slug']))
        self.assertEqual(response.status_code, 404)


class CartViewTest(TestCase):
    """Test cart functionality"""
    
    def setUp(self):
        self.client = Client()
        category = Category.objects.create(name='Faucets', slug='faucets')
        product = Product.objects.create(
            category=category,
            name='Test Faucet',
            slug='test-faucet',
            base_price=Decimal('299.99')
        )
        self.variant = ProductVariant.objects.create(
            product=product,
            sku='TF-001',
            price_adjustment=Decimal('0.00'),
            stock_quantity=10
        )
    
    def test_add_to_cart(self):
        """Test adding item to cart"""
        response = self.client.get(reverse('add_to_cart', args=[self.variant.id]))
        
        # Should redirect to cart detail
        self.assertEqual(response.status_code, 302)
        
        # Check session contains cart
        session = self.client.session
        self.assertIn('cart', session)
        self.assertEqual(session['cart'][str(self.variant.id)], 1)
    
    def test_add_to_cart_increments_quantity(self):
        """Test adding same item twice increments quantity"""
        # Add first time
        self.client.get(reverse('add_to_cart', args=[self.variant.id]))
        
        # Add second time
        self.client.get(reverse('add_to_cart', args=[self.variant.id]))
        
        # Check quantity is 2
        session = self.client.session
        self.assertEqual(session['cart'][str(self.variant.id)], 2)
    
    def test_cart_detail_view(self):
        """Test cart detail view displays items correctly"""
        # Add item to cart
        self.client.get(reverse('add_to_cart', args=[self.variant.id]))
        
        # View cart
        response = self.client.get(reverse('cart_detail'))
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'store/cart.html')
        
        # Check cart items in context
        cart_items = response.context['cart_items']
        self.assertEqual(len(cart_items), 1)
        self.assertEqual(cart_items[0]['variant'], self.variant)
        self.assertEqual(cart_items[0]['quantity'], 1)
    
    def test_cart_total_price_calculation(self):
        """Test cart calculates total price correctly"""
        # Add item to cart
        self.client.get(reverse('add_to_cart', args=[self.variant.id]))
        self.client.get(reverse('add_to_cart', args=[self.variant.id]))  # Add twice
        
        # View cart
        response = self.client.get(reverse('cart_detail'))
        
        # Total should be 299.99 * 2 = 599.98
        expected_total = Decimal('599.98')
        self.assertEqual(response.context['total_price'], expected_total)


class CheckoutViewTest(TestCase):
    """Test checkout functionality"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        
        category = Category.objects.create(name='Faucets', slug='faucets')
        product = Product.objects.create(
            category=category,
            name='Test Faucet',
            slug='test-faucet',
            base_price=Decimal('299.99')
        )
        self.variant = ProductVariant.objects.create(
            product=product,
            sku='TF-001',
            price_adjustment=Decimal('0.00'),
            stock_quantity=10
        )
    
    def test_checkout_requires_login(self):
        """Test checkout redirects to login if not authenticated"""
        response = self.client.get(reverse('checkout'))
        self.assertEqual(response.status_code, 302)  # Redirect
        self.assertIn('/accounts/login/', response.url)
    
    def test_checkout_get_authenticated(self):
        """Test checkout GET request when authenticated"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('checkout'))
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'store/checkout.html')
    
    def test_checkout_post_creates_order(self):
        """Test checkout POST creates order and order items"""
        # Login
        self.client.login(username='testuser', password='testpass123')
        
        # Add item to cart
        session = self.client.session
        session['cart'] = {str(self.variant.id): 2}
        session.save()
        
        # Submit checkout form
        response = self.client.post(reverse('checkout'), {
            'full_name': 'Test User',
            'address': '123 Test St',
            'city': 'Test City',
            'postal_code': '12345'
        })
        
        # Check order was created
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.full_name, 'Test User')
        self.assertEqual(order.status, 'Pending')
        
        # Check order item was created
        self.assertEqual(OrderItem.objects.count(), 1)
        order_item = OrderItem.objects.first()
        self.assertEqual(order_item.variant, self.variant)
        self.assertEqual(order_item.quantity, 2)
        self.assertEqual(order_item.price_at_purchase, self.variant.final_price)
    
    def test_checkout_clears_cart(self):
        """Test checkout clears the cart after order creation"""
        # Login
        self.client.login(username='testuser', password='testpass123')
        
        # Add item to cart
        session = self.client.session
        session['cart'] = {str(self.variant.id): 1}
        session.save()
        
        # Submit checkout
        self.client.post(reverse('checkout'), {
            'full_name': 'Test User',
            'address': '123 Test St',
            'city': 'Test City',
            'postal_code': '12345'
        })
        
        # Check cart is empty
        session = self.client.session
        self.assertEqual(session['cart'], {})


class IntegrationTest(TestCase):
    """Integration tests for complete shopping flow"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='testpass123')
        
        # Create category hierarchy
        bathroom = Category.objects.create(name='Bathroom', slug='bathroom')
        faucets = Category.objects.create(name='Faucets', slug='faucets', parent=bathroom)
        
        # Create product
        self.product = Product.objects.create(
            category=faucets,
            name='Luxury Faucet',
            slug='luxury-faucet',
            base_price=Decimal('299.99')
        )
        
        # Create attributes
        finish_attr = Attribute.objects.create(name='Finish')
        material_attr = Attribute.objects.create(name='Material')
        
        # Create Chrome variant
        self.chrome_variant = ProductVariant.objects.create(
            product=self.product,
            sku='LF-CHROME-BRASS',
            price_adjustment=Decimal('0.00'),
            stock_quantity=10
        )
        VariantAttributeValue.objects.create(
            variant=self.chrome_variant,
            attribute=finish_attr,
            value='Chrome'
        )
        VariantAttributeValue.objects.create(
            variant=self.chrome_variant,
            attribute=material_attr,
            value='Brass'
        )
        
        # Create Gold variant
        self.gold_variant = ProductVariant.objects.create(
            product=self.product,
            sku='LF-GOLD-BRASS',
            price_adjustment=Decimal('150.00'),
            stock_quantity=3
        )
        VariantAttributeValue.objects.create(
            variant=self.gold_variant,
            attribute=finish_attr,
            value='Gold'
        )
        VariantAttributeValue.objects.create(
            variant=self.gold_variant,
            attribute=material_attr,
            value='Brass'
        )
    
    def test_complete_shopping_flow(self):
        """Test complete flow: browse -> add to cart -> checkout"""
        # 1. Browse products
        response = self.client.get(reverse('product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Luxury Faucet')
        
        # 2. View product detail
        response = self.client.get(reverse('product_detail', args=['luxury-faucet']))
        self.assertEqual(response.status_code, 200)
        
        # 3. Add gold variant to cart
        response = self.client.get(reverse('add_to_cart', args=[self.gold_variant.id]))
        self.assertEqual(response.status_code, 302)
        
        # 4. View cart
        response = self.client.get(reverse('cart_detail'))
        self.assertEqual(response.status_code, 200)
        
        # Verify cart shows gold variant with correct price
        cart_items = response.context['cart_items']
        self.assertEqual(len(cart_items), 1)
        self.assertEqual(cart_items[0]['variant'].sku, 'LF-GOLD-BRASS')
        
        # Gold variant price should be 299.99 + 150.00 = 449.99
        expected_price = Decimal('449.99')
        self.assertEqual(cart_items[0]['variant'].final_price, expected_price)
        
        # 5. Login
        self.client.login(username='testuser', password='testpass123')
        
        # 6. Checkout
        response = self.client.post(reverse('checkout'), {
            'full_name': 'Test User',
            'address': '123 Test St',
            'city': 'Test City',
            'postal_code': '12345'
        })
        
        # Verify order was created
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        
        # Verify order item has correct variant and price
        order_item = order.items.first()
        self.assertEqual(order_item.variant, self.gold_variant)
        self.assertEqual(order_item.price_at_purchase, expected_price)
        
        # Verify cart is cleared
        session = self.client.session
        self.assertEqual(session['cart'], {})
    
    def test_eav_price_adjustment(self):
        """Test EAV system correctly applies price adjustments"""
        # Chrome variant (no adjustment)
        self.assertEqual(self.chrome_variant.final_price, Decimal('299.99'))
        
        # Gold variant (+$150 adjustment)
        self.assertEqual(self.gold_variant.final_price, Decimal('449.99'))
        
        # Verify attribute values are correct
        chrome_finish = self.chrome_variant.attribute_values.get(attribute__name='Finish')
        self.assertEqual(chrome_finish.value, 'Chrome')
        
        gold_finish = self.gold_variant.attribute_values.get(attribute__name='Finish')
        self.assertEqual(gold_finish.value, 'Gold')
