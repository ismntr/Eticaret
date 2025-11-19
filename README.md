# Ceramico - Luxury Ceramic E-Commerce Platform 🏺

[![Django](https://img.shields.io/badge/Django-5.0.6-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
[![Open in GitHub Codespaces](https://img.shields.io/badge/Open%20in-Codespaces-blue?style=for-the-badge&logo=github)](https://github.com/codespaces)

A sophisticated Django-based e-commerce platform built specifically for luxury ceramic products (faucets, sinks, and sanitary ware) featuring an advanced **Entity-Attribute-Value (EAV)** architecture for managing complex product variants.

---

## 🎯 Project Overview

**Ceramico** demonstrates a production-ready approach to handling products with numerous customizable attributes. Unlike traditional e-commerce systems, the EAV pattern allows infinite flexibility in managing product characteristics without database migrations.

### Why EAV Architecture?

Ceramic products often come with multiple variations:
- **Finishes**: Chrome, Matte Black, Brushed Gold, Oil-Rubbed Bronze
- **Materials**: Brass, Stainless Steel, Ceramic, Composite
- **Sizes**: Standard, Compact, Large
- **Installation Types**: Wall-mounted, Deck-mounted, Freestanding

The EAV model enables:
✅ Dynamic attribute assignment per product  
✅ Variant-specific pricing (e.g., Gold finish +$150)  
✅ Independent stock management per variant  
✅ Real-time price updates based on user selections  

---

## ✨ Feature Showcase

### 🎨 Dynamic Variant Selection
![Variant Selection Demo](docs/screenshots/variant-selection.gif)

*Watch how selecting a "Brushed Gold" finish dynamically updates the price from $299.99 to $449.99 while checking stock availability in real-time.*

---

### 🛠️ Advanced Admin Interface
![Admin Panel EAV Management](docs/screenshots/admin-panel.png)

*Custom Django admin interface with tabular inlines for managing product variants, attributes, and inventory. Add new finish options without touching the database schema.*

---

### 🛍️ Elegant Product Catalog
![Product Catalog](docs/screenshots/product-catalog.png)

*Responsive luxury design with Bootstrap 5, showcasing ceramic products with rich imagery and hierarchical category navigation.*

---

### 💳 Streamlined Checkout
![Checkout Flow](docs/screenshots/checkout-flow.png)

*Clean checkout process storing variant-specific selections (SKU, price at purchase) in OrderItems for accurate record-keeping.*

---

## 🚀 Tech Stack

| Technology | Purpose |
|------------|---------|
| **Django 5.0.6** | Backend framework with ORM, authentication, admin |
| **Python 3.11+** | Core programming language |
| **Bootstrap 5** | Responsive UI framework with luxury aesthetics |
| **Vanilla JavaScript** | Dynamic price updates, no heavy frontend framework |
| **SQLite** | Lightweight database (pre-populated for demo) |
| **Pillow** | Image processing for product photos |

---

## 📦 Quick Start

### Option 1: GitHub Codespaces (Fastest!)

1. Click the **"Code"** button on GitHub → **"Open with Codespaces"**
2. Wait for the environment to build (~2 minutes)
3. Once ready, the dev server starts automatically on port 8000
4. Click the popup to **"Open in Browser"** or use the **Ports** tab

**That's it!** ✨ No local setup required.

---

### Option 2: Local Installation

#### Prerequisites
- Python 3.11 or higher
- Git

#### Installation Steps

**1. Clone the Repository**
```bash
git clone https://github.com/YOUR_USERNAME/ceramico.git
cd ceramico
```

**2. Create Virtual Environment**

**On Windows:**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Install Dependencies**
```bash
pip install -r requirements.txt
```

**4. Run Migrations** *(optional - database is pre-populated)*
```bash
python manage.py migrate
```

**5. Start Development Server**
```bash
python manage.py runserver
```

**6. Access the Application**
- **Homepage**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/
  - Username: `admin`
  - Password: `admin123` *(check db.sqlite3 or create superuser)*

---

## 📂 Project Structure

```
Ceramico/
├── ceramico_project/      # Django project settings
│   ├── settings.py        # Configuration
│   ├── urls.py            # Root URL routing
│   └── wsgi.py            # WSGI entry point
├── store/                 # Main e-commerce app
│   ├── models.py          # EAV models (Product, Variant, Attribute)
│   ├── views.py           # Product catalog, cart, checkout logic
│   ├── admin.py           # Custom admin with TabularInline
│   └── urls.py            # Store URL patterns
├── templates/             # Django templates
│   ├── base.html          # Base layout with Bootstrap 5
│   ├── product_list.html  # Category browsing
│   ├── product_detail.html # Variant selection UI
│   └── checkout.html      # Order form
├── static/                # CSS, JS, images
├── media/                 # User-uploaded product images
├── .devcontainer/         # GitHub Codespaces config
├── docs/screenshots/      # README assets
├── db.sqlite3             # Pre-populated demo database ⚠️
├── requirements.txt       # Python dependencies
└── manage.py              # Django CLI
```

---

## 🧠 EAV Architecture Deep Dive

### Core Models

```python
# Product: Base entity
Product
├── name: "Luxury Chrome Faucet"
├── base_price: $299.99
├── category: Faucets > Bathroom
└── variants: [...]

# ProductVariant: Specific configuration
ProductVariant
├── sku: "LCF-CHROME-STD"
├── price_adjustment: +$0.00
├── stock_quantity: 15
└── attribute_values: [...]

# VariantAttributeValue: Attribute assignments
VariantAttributeValue
├── attribute: "Finish"
├── value: "Chrome"
└── variant: LCF-CHROME-STD
```

**Flow Example:**
1. User selects "Brushed Gold" finish → JavaScript fetches variant with `Finish=Gold`
2. Backend returns `price_adjustment: +$150` and `stock_quantity: 3`
3. Frontend updates displayed price: `$299.99 + $150 = $449.99`
4. Add to cart stores `ProductVariant` ID, not just `Product` ID

---

## 🎓 Learning Highlights

This project demonstrates:
- ✅ **EAV Pattern**: Flexible schema for variant-heavy products
- ✅ **Django Admin Customization**: TabularInline for nested editing
- ✅ **Session-Based Cart**: Storing variant IDs with quantities
- ✅ **Dynamic Frontend**: Vanilla JS for price updates without React/Vue
- ✅ **Clean Architecture**: Separation of concerns (models, views, templates)

---

## 📸 Screenshots & Demos

> [!NOTE]
> **For Contributors**: Screenshots are stored in `docs/screenshots/`. To update:
> 1. Capture GIF/PNG using tools like [ScreenToGif](https://www.screentogif.com/)
> 2. Save as `variant-selection.gif`, `admin-panel.png`, etc.
> 3. Commit to `docs/screenshots/` directory

---

## 🛡️ Database Note

> [!IMPORTANT]
> **This repository includes `db.sqlite3` with pre-populated sample data.**  
> This is intentional for portfolio/demo purposes. In production, never commit databases to version control.

To reset the database:
```bash
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
python create_demo_products.py  # If available
```

---

## 🤝 Contributing

While this is primarily a portfolio project, suggestions are welcome!

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 💼 About the Developer

Built as a demonstration of advanced Django patterns for e-commerce applications. This project showcases:
- Complex database modeling (EAV)
- Custom Django admin interfaces
- Modern frontend integration
- Production-ready code structure

**Connect with me:**  
🔗 [LinkedIn](#) | 🐦 [Twitter](#) | 🌐 [Portfolio](#)

---

## 🙏 Acknowledgments

- **Django Documentation**: For comprehensive guides on admin customization
- **Bootstrap Team**: For the excellent CSS framework
- **Ceramic Product Imagery**: [Unsplash](https://unsplash.com/) contributors

---

<div align="center">
  <strong>⭐ If you found this project helpful, consider giving it a star!</strong>
</div>
