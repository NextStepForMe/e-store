# E-Store - Amazon-like E-commerce Platform

A comprehensive e-commerce platform built with Django REST Framework that provides Amazon-like functionality including product management, shopping cart, order processing, user authentication, and more.

## Features

### 🛍 Product Management
- **Categories**: Hierarchical product categorization
- **Products**: Full product catalog with search, filtering, and sorting
- **Product Images**: Multiple images per product with primary image support
- **Reviews & Ratings**: User reviews with verified purchase badges
- **Wishlist**: Save products for later purchase
- **Featured Products**: Highlight special products
- **Deals & Discounts**: Support for promotional pricing

### 🛒 Shopping Cart
- **Cart Management**: Add, update, remove items
- **Cart Summary**: Real-time price calculation with tax
- **Coupon System**: Apply and validate discount codes
- **Persistent Cart**: Cart saved per user

### 📦 Order Management
- **Order Processing**: Complete order lifecycle from pending to delivered
- **Order Tracking**: Status updates and history
- **Shipping Addresses**: Multiple saved addresses per user
- **Payment Methods**: Support for multiple payment options
- **Order Cancellation**: Cancel orders with stock restoration

### 👤 User Management
- **Authentication**: JWT-based secure authentication
- **User Profiles**: Extended profile information
- **Address Book**: Save multiple shipping/billing addresses
- **Order History**: Complete purchase history
- **User Dashboard**: Personalized dashboard with statistics

## API Endpoints

### Authentication
```
POST /api/auth/register/          # User registration
POST /api/auth/token/            # Get JWT token
POST /api/auth/token/refresh/     # Refresh JWT token
```

### Products
```
GET    /api/products/categories/     # List categories
GET    /api/products/categories/{id}/ # Category details
GET    /api/products/              # List products (with filters)
GET    /api/products/{id}/         # Product details
POST   /api/products/              # Create product (auth required)
PUT    /api/products/{id}/         # Update product (auth required)
DELETE /api/products/{id}/         # Delete product (auth required)
GET    /api/products/featured/     # Featured products
GET    /api/products/deals/        # Discounted products
POST   /api/products/{id}/add-review/    # Add review (auth required)
GET    /api/products/{id}/reviews/          # Get product reviews
POST   /api/products/{id}/add-to-wishlist/  # Add to wishlist
DELETE /api/products/{id}/remove-from-wishlist/ # Remove from wishlist
```

### Cart
```
GET    /api/cart/                  # Get user's cart
POST   /api/cart/add-item/          # Add item to cart
PUT    /api/cart/update-item/        # Update cart item
DELETE /api/cart/remove-item/        # Remove item from cart
DELETE /api/cart/clear/              # Clear entire cart
GET    /api/cart/summary/            # Cart summary with totals
```

### Coupons
```
GET    /api/cart/coupons/           # List available coupons
POST   /api/cart/coupons/apply/     # Apply coupon to cart
DELETE /api/cart/coupons/remove/    # Remove coupon from cart
```

### Orders
```
GET    /api/orders/                # List user's orders
POST   /api/orders/                # Create new order
GET    /api/orders/{id}/           # Order details
PUT    /api/orders/{id}/update-status/ # Update order status
POST   /api/orders/{id}/cancel/     # Cancel order
GET    /api/orders/summary/         # Order statistics
```

### User Management
```
GET    /api/users/profile/          # Get user profile
PUT    /api/users/update-profile/    # Update profile
POST   /api/users/change-password/  # Change password
GET    /api/users/addresses/         # List saved addresses
POST   /api/users/addresses/         # Add new address
GET    /api/users/payment-methods/   # List payment methods
POST   /api/users/payment-methods/   # Add payment method
GET    /api/users/activities/        # User activity log
GET    /api/dashboard/              # User dashboard
```

## Technology Stack

- **Backend**: Django 5.2.8 with Django REST Framework
- **Database**: SQLite (development), PostgreSQL ready for production
- **Authentication**: JWT (JSON Web Tokens)
- **API Documentation**: DRF browsable API
- **Testing**: Django Test Framework with comprehensive test coverage
- **File Upload**: Django ImageField for product/user images
- **Filtering**: django-filter for advanced filtering
- **CORS**: django-cors-headers for frontend integration

## Getting Started

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd e-store
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables** (optional)
```bash
export SECRET_KEY='your-secret-key'
export DEBUG=True
```

5. **Run migrations**
```bash
python manage.py makemigrations
python manage.py migrate
```

6. **Create superuser** (optional)
```bash
python manage.py createsuperuser
```

7. **Start development server**
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/`

## Testing

### Run All Tests
```bash
python manage.py test
```

### Run Specific App Tests
```bash
python manage.py test products
python manage.py test cart
python manage.py test orders
python manage.py test users
```

### Test Coverage
```bash
pip install coverage
coverage run --source='.' manage.py test
coverage report
```

## API Usage Examples

### Authentication
```bash
# Register user
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "securepass123",
    "password_confirm": "securepass123"
  }'

# Get token
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "securepass123"
  }'
```

### Products
```bash
# List products
curl -X GET http://localhost:8000/api/products/ \
  -H "Authorization: Bearer YOUR_TOKEN"

# Create product
curl -X POST http://localhost:8000/api/products/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Product",
    "description": "Product description",
    "price": "99.99",
    "category": 1,
    "sku": "PROD001",
    "stock_quantity": 100
  }'
```

### Cart Operations
```bash
# Add to cart
curl -X POST http://localhost:8000/api/cart/add-item/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "quantity": 2
  }'

# Get cart summary
curl -X GET http://localhost:8000/api/cart/summary/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Project Structure

```
e-store/
├── estore/                 # Django project settings
├── products/               # Product management app
│   ├── models.py          # Product, Category, Review models
│   ├── serializers.py     # API serializers
│   ├── views.py          # API viewsets
│   └── tests.py          # Test cases
├── cart/                  # Shopping cart app
│   ├── models.py          # Cart, CartItem, Coupon models
│   ├── serializers.py     # Cart serializers
│   ├── views.py          # Cart API views
│   └── tests.py          # Cart tests
├── orders/                # Order management app
│   ├── models.py          # Order, OrderItem models
│   ├── serializers.py     # Order serializers
│   ├── views.py          # Order API views
│   └── tests.py          # Order tests
├── users/                 # User management app
│   ├── models.py          # User profile models
│   ├── serializers.py     # User serializers
│   ├── views.py          # User API views
│   └── tests.py          # User tests
├── manage.py              # Django management script
└── README.md             # This file
```

## Configuration

### Environment Variables
- `SECRET_KEY`: Django secret key
- `DEBUG`: Enable/disable debug mode
- `DATABASE_URL`: Database connection string
- `ALLOWED_HOSTS`: Allowed hosts for deployment

### Database Settings
- Development: SQLite (included)
- Production: PostgreSQL recommended
- MySQL support available

## Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Validation**: Django's built-in password validators
- **CORS Configuration**: Configurable CORS settings
- **Permissions**: Role-based access control
- **Input Validation**: Comprehensive data validation
- **SQL Injection Protection**: Django ORM protection

## Performance Considerations

- **Database Indexing**: Optimized queries with proper indexes
- **Pagination**: List endpoints support pagination
- **Select Related**: Efficient database queries
- **Caching Ready**: Redis/memcached integration ready
- **Image Optimization**: Automatic image compression

## Deployment

### Production Setup
1. Set `DEBUG=False` in settings
2. Configure production database
3. Set `ALLOWED_HOSTS`
4. Configure static files serving
5. Set up reverse proxy (nginx)
6. Configure SSL certificates

### Docker Support
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions, issues, or contributions:
- Create an issue on GitHub
- Check the documentation
- Review existing test cases

---

**E-Store** provides a solid foundation for building production-ready e-commerce platforms with Django REST Framework.