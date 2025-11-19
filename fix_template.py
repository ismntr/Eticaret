content = r"""{% extends 'base.html' %}

{% block content %}
<div class="row">
    <!-- Left Column: Images -->
    <div class="col-md-7 mb-4">
        <div class="card border-0">
            {% if product.image %}
            <img src="{{ product.image.url }}" id="main-image" class="img-fluid" alt="{{ product.name }}"
                style="width: 100%; max-height: 600px; object-fit: cover;">
            {% else %}
            <img src="https://placehold.co/600x600?text=No+Image" id="main-image" class="img-fluid"
                alt="{{ product.name }}">
            {% endif %}
        </div>
        <!-- Thumbnail Carousel could go here -->
    </div>

    <!-- Right Column: Product Info -->
    <div class="col-md-5">
        <h1 class="product-title">{{ product.name }}</h1>
        <div class="product-price" id="product-price">${{ product.base_price }}</div>

        <div class="product-description">
            <p>{{ product.description }}</p>
        </div>

        <form method="post" action="" id="add-to-cart-form">
            {% csrf_token %}
            <!-- Hidden input to store the selected variant ID -->
            <input type="hidden" name="variant_id" id="variant-id" value="">

            <!-- Dynamic Attribute Swatches -->
            <div id="attribute-container">
                {% for attribute_name, values in available_attributes.items %}
                <div class="swatch-container" data-attribute="{{ attribute_name }}">
                    <label class="swatch-label">{{ attribute_name }}: <span class="selected-value-label fw-normal text-muted"></span></label>
                    <div class="d-flex flex-wrap">
                        {% for value in values %}
                        <button type="button" 
                                class="swatch-btn {% if attribute_name == 'Color' %}color-swatch{% endif %}" 
                                data-value="{{ value }}"
                                {% if attribute_name == 'Color' %}style="background-color: {{ value|lower }};"{% endif %}>
                            {% if attribute_name != 'Color' %}{{ value }}{% endif %}
                        </button>
                        {% endfor %}
                    </div>
                </div>
                {% endfor %}
            </div>

            <div class="mt-4">
                <button type="submit" id="add-to-cart-btn" class="btn btn-primary btn-lg w-100" disabled>
                    Select Options
                </button>
                <p id="stock-status" class="text-muted mt-2 small text-center"></p>
            </div>
        </form>
    </div>
</div>
{% endblock %}

{% block extra_js %}
<script>
    // Parse the JSON data passed from the view
    const variantsData = JSON.parse('{{ variants_data|escapejs }}');
    const basePrice = parseFloat('{{ product.base_price }}');

    // State to track selected attributes
    let selectedAttributes = {};
    const attributeContainers = document.querySelectorAll('.swatch-container');
    const addToCartBtn = document.getElementById('add-to-cart-btn');
    const variantIdInput = document.getElementById('variant-id');
    const priceDisplay = document.getElementById('product-price');
    const stockStatus = document.getElementById('stock-status');

    // Initialize: Select first option for each attribute if possible, or just wait for user
    // Let's wait for user interaction to be safe, or auto-select first available.

    attributeContainers.forEach(container => {
        const attributeName = container.dataset.attribute;
        const buttons = container.querySelectorAll('.swatch-btn');
        const labelSpan = container.querySelector('.selected-value-label');

        buttons.forEach(btn => {
            btn.addEventListener('click', function () {
                // Remove active class from siblings
                buttons.forEach(b => b.classList.remove('active'));
                // Add active class to clicked
                this.classList.add('active');

                // Update state
                const value = this.dataset.value;
                selectedAttributes[attributeName] = value;

                // Update label
                labelSpan.textContent = value;

                // Check for matching variant
                checkVariant();
            });
        });
    });

    function checkVariant() {
        // Check if all attributes are selected
        const totalAttributes = attributeContainers.length;
        const selectedCount = Object.keys(selectedAttributes).length;

        if (selectedCount < totalAttributes) {
            addToCartBtn.disabled = true;
            addToCartBtn.textContent = "Select Options";
            return;
        }

        // Find matching variant
        const matchingVariant = variantsData.find(variant => {
            for (const [key, value] of Object.entries(selectedAttributes)) {
                if (variant.attributes[key] !== value) {
                    return false;
                }
            }
            return true;
        });

        if (matchingVariant) {
            // Update UI
            const finalPrice = basePrice + matchingVariant.price_adjustment;
            priceDisplay.textContent = '$' + finalPrice.toFixed(2);

            variantIdInput.value = matchingVariant.id;

            // Update Form Action URL dynamically
            const form = document.getElementById('add-to-cart-form');
            form.action = "/cart/add/" + matchingVariant.id + "/";

            if (matchingVariant.stock > 0) {
                addToCartBtn.disabled = false;
                addToCartBtn.textContent = "Add to Cart";
                stockStatus.textContent = `In Stock (${matchingVariant.stock} available)`;
                stockStatus.classList.remove('text-danger');
                stockStatus.classList.add('text-muted');
            } else {
                addToCartBtn.disabled = true;
                addToCartBtn.textContent = "Out of Stock";
                stockStatus.textContent = "Currently unavailable";
                stockStatus.classList.add('text-danger');
            }
        } else {
            // No matching variant found
            addToCartBtn.disabled = true;
            addToCartBtn.textContent = "Unavailable";
            stockStatus.textContent = "This combination is not available.";
        }
    }
</script>
{% endblock %}
"""
with open(r'd:\Projects\Extralar\Eticaret\templates\store\product_detail.html', 'w', encoding='utf-8') as f:
    f.write(content)
