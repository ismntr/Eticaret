from django.contrib import admin
from .models import Category, Product, Attribute, ProductVariant, VariantAttributeValue, Order, OrderItem

class VariantAttributeValueInline(admin.TabularInline):
    model = VariantAttributeValue
    extra = 1

class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    show_change_link = True

class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'base_price')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductVariantInline]

class ProductVariantAdmin(admin.ModelAdmin):
    list_display = ('product', 'sku', 'price_adjustment', 'stock_quantity')
    inlines = [VariantAttributeValueInline]
    list_filter = ('product',)

class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent')
    prepopulated_fields = {'slug': ('name',)}

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('variant', 'quantity', 'price_at_purchase')

class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'created_at', 'status', 'total_cost')
    list_filter = ('status', 'created_at')
    inlines = [OrderItemInline]

admin.site.register(Category, CategoryAdmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(Attribute)
admin.site.register(ProductVariant, ProductVariantAdmin)
admin.site.register(Order, OrderAdmin)
