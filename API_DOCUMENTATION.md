# E-Store API Documentation

Complete API testing guide with curl/Postman examples for all endpoints.

## Base URL
```
http://localhost:8000/api
```

## Authentication Endpoints

### 1. User Registration
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "SecurePass123!",
    "password_confirm": "SecurePass123!"
  }'
```

**Expected Response (201 Created):**
```json
{
    "message": "User registered successfully",
    "user": {
        "id": 1,
        "username": "testuser",
        "email": "test@example.com",
        "first_name": "",
        "last_name": ""
    },
    "tokens": {
        "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiIsInR5cCI6...",
        "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiIsInR5cCI6..."
    }
}
```

### 2. Get JWT Token
```bash
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "SecurePass123!"
  }'
```

**Expected Response (200 OK):**
```json
{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiIsInR5cCI6...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiIsInR5cCI6..."
}
```

### 3. Refresh JWT Token
```bash
curl -X POST http://localhost:8000/api/auth/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiIsInR5cCI6..."
  }'
```

## Product Management Endpoints

### 1. Create Category
```bash
curl -X POST http://localhost:8000/api/products/categories/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "Electronics",
    "description": "Electronic devices and gadgets"
  }'
```

### 2. List Categories
```bash
curl -X GET http://localhost:8000/api/products/categories/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 3. Get Category Details
```bash
curl -X GET http://localhost:8000/api/products/categories/1/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 4. Create Product
```bash
# First create a category (if not exists)
CATEGORY_RESPONSE=$(curl -s -X POST http://localhost:8000/api/products/categories/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{"name": "Books", "description": "Various books"}')

CATEGORY_ID=$(echo $CATEGORY_RESPONSE | jq -r '.id')

# Then create product
curl -X POST http://localhost:8000/api/products/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "Programming Book",
    "description": "Learn programming with this comprehensive guide",
    "price": "29.99",
    "category": '$CATEGORY_ID',
    "brand": "TechBooks",
    "sku": "PROG001",
    "stock_quantity": 100,
    "weight": "2.5",
    "dimensions": "9x6 inch",
    "color": "Blue",
    "material": "Paperback",
    "is_active": true,
    "is_featured": false
  }'
```

### 5. List Products
```bash
curl -X GET "http://localhost:8000/api/products/?page=1&page_size=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 6. Search Products
```bash
curl -X GET "http://localhost:8000/api/products/?search=programming&category=1" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 7. Get Product Details
```bash
curl -X GET http://localhost:8000/api/products/1/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 8. Update Product
```bash
curl -X PUT http://localhost:8000/api/products/1/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "Updated Programming Book",
    "description": "Updated description",
    "price": "34.99",
    "stock_quantity": 85
  }'
```

### 9. Delete Product
```bash
curl -X DELETE http://localhost:8000/api/products/1/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 10. Get Featured Products
```bash
curl -X GET http://localhost:8000/api/products/featured/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 11. Get Deals (Discounted Products)
```bash
curl -X GET http://localhost:8000/api/products/deals/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 12. Add Product Review
```bash
curl -X POST http://localhost:8000/api/products/1/reviews/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "rating": 5,
    "title": "Excellent book!",
    "comment": "This book really helped me learn programming. Highly recommended!"
  }'
```

### 13. Get Product Reviews
```bash
curl -X GET http://localhost:8000/api/products/1/reviews/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 14. Add to Wishlist
```bash
curl -X POST http://localhost:8000/api/products/1/wishlist/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 15. Get Wishlist
```bash
curl -X GET http://localhost:8000/api/products/wishlist/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 16. Remove from Wishlist
```bash
curl -X DELETE http://localhost:8000/api/products/1/wishlist/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Shopping Cart Endpoints

### 1. Get User Cart
```bash
curl -X GET http://localhost:8000/api/cart/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 2. Add Item to Cart
```bash
# First create a product (use Create Product endpoint to get product_id)
PRODUCT_ID=1 # Replace with actual product ID

curl -X POST http://localhost:8000/api/cart/add-item/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "product_id": '$PRODUCT_ID',
    "quantity": 2
  }'
```

### 3. Update Cart Item Quantity
```bash
curl -X PUT http://localhost:8000/api/cart/update-item/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "product_id": '$PRODUCT_ID',
    "quantity": 5
  }'
```

### 4. Remove Item from Cart
```bash
curl -X DELETE http://localhost:8000/api/cart/remove-item/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "product_id": '$PRODUCT_ID'
  }'
```

### 5. Clear Cart
```bash
curl -X DELETE http://localhost:8000/api/cart/clear/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 6. Get Cart Summary (with totals and tax)
```bash
curl -X GET http://localhost:8000/api/cart/summary/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Expected Response:**
```json
{
    "id": 1,
    "items": [...],
    "total_items": 5,
    "subtotal": "299.95",
    "tax_amount": "29.99",
    "total_with_tax": "329.94",
    "created_at": "2023-...",
    "updated_at": "2023-..."
}
```

## Coupon Management Endpoints

### 1. List Available Coupons
```bash
curl -X GET http://localhost:8000/api/cart/coupons/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 2. Apply Coupon to Cart
```bash
curl -X POST http://localhost:8000/api/cart/coupons/apply/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "coupon_code": "SAVE10"
  }'
```

### 3. Remove Applied Coupon
```bash
curl -X DELETE http://localhost:8000/api/cart/coupons/remove/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "coupon_code": "SAVE10"
  }'
```

## Order Management Endpoints

### 1. Create Shipping Address
```bash
curl -X POST http://localhost:8000/api/orders/shipping-addresses/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "address_type": "home",
    "address": "123 Main Street",
    "city": "New York",
    "state": "NY",
    "postal_code": "10001",
    "country": "United States",
    "phone": "+1-555-123-4567",
    "is_default": true
  }'
```

### 2. List Shipping Addresses
```bash
curl -X GET http://localhost:8000/api/orders/shipping-addresses/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 3. Get Default Shipping Address
```bash
curl -X GET http://localhost:8000/api/orders/shipping-addresses/default/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 4. Create Order
```bash
# First create a shipping address and get its ID
ADDRESS_ID=1 # Replace with actual address ID

# Add products to cart first, then create order
curl -X POST http://localhost:8000/api/orders/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "shipping_address_id": '$ADDRESS_ID',
    "payment_method": "cod",
    "subtotal": "299.95",
    "tax_amount": "29.99",
    "shipping_cost": "10.00",
    "discount_amount": "0.00",
    "total_amount": "339.94"
  }'
```

**Expected Response (201 Created):**
```json
{
    "id": 1,
    "order_number": "ORD-abc123def456",
    "status": "pending",
    "payment_method": "cod",
    "shipping_address": "123 Main Street...",
    "total_amount": "339.94",
    "items": [...],
    "created_at": "2023-..."
}
```

### 5. List User Orders
```bash
curl -X GET "http://localhost:8000/api/orders/?status=pending&page=1" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 6. Get Order Details
```bash
curl -X GET http://localhost:8000/api/orders/1/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 7. Update Order Status
```bash
curl -X PUT http://localhost:8000/api/orders/1/update_status/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "status": "confirmed"
  }'
```

### 8. Cancel Order
```bash
curl -X POST http://localhost:8000/api/orders/1/cancel/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 9. Get Order Summary/Statistics
```bash
curl -X GET http://localhost:8000/api/orders/summary/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Expected Response:**
```json
{
    "total_orders": 15,
    "pending_orders": 2,
    "delivered_orders": 10,
    "cancelled_orders": 3,
    "total_spent": "2599.75"
}
```

## User Management Endpoints

### 1. Get User Profile
```bash
curl -X GET http://localhost:8000/api/users/profile/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 2. Update User Profile
```bash
curl -X PUT http://localhost:8000/api/users/update_profile/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "phone": "+1-555-123-4567",
    "date_of_birth": "1990-01-01",
    "gender": "male",
    "bio": "Software developer passionate about e-commerce"
  }'
```

### 3. Change Password
```bash
curl -X POST http://localhost:8000/api/users/change_password/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "current_password": "OldPassword123!",
    "new_password": "NewPassword456!",
    "new_password_confirm": "NewPassword456!"
  }'
```

### 4. Get User Addresses
```bash
curl -X GET http://localhost:8000/api/users/addresses/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 5. Create User Address
```bash
curl -X POST http://localhost:8000/api/users/addresses/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "address_type": "shipping",
    "address_line_1": "456 Oak Avenue",
    "address_line_2": "Apt 7B",
    "city": "San Francisco",
    "state": "CA",
    "postal_code": "94102",
    "country": "United States",
    "phone": "+1-415-555-0123",
    "is_default": false
  }'
```

### 6. Get Payment Methods
```bash
curl -X GET http://localhost:8000/api/users/payment-methods/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 7. Add Payment Method
```bash
curl -X POST http://localhost:8000/api/users/payment-methods/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "payment_type": "credit_card",
    "card_number": "4111111111111111",
    "expiry_date": "12/25",
    "cvv": "123"
  }'
```

### 8. Get User Activity
```bash
curl -X GET "http://localhost:8000/api/users/activities/?limit=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 9. Get User Dashboard
```bash
curl -X GET http://localhost:8000/api/dashboard/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Expected Response:**
```json
{
    "user": {...},
    "order_summary": {...},
    "cart_items_count": 3,
    "wishlist_count": 5,
    "recent_orders": [...]
}
```

## Advanced Filtering Examples

### Filter Products by Multiple Parameters
```bash
curl -X GET "http://localhost:8000/api/products/?category=1&min_price=10&max_price=100&is_active=true&featured=true&page=1&page_size=20" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Search and Sort
```bash
curl -X GET "http://localhost:8000/api/products/?search=laptop&ordering=price,-created_at&brand=Lenovo" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Filter Orders by Status
```bash
curl -X GET "http://localhost:8000/api/orders/?status=pending&status=confirmed&page=1" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Pagination Examples

### Basic Pagination
```bash
curl -X GET "http://localhost:8000/api/products/?page=2&page_size=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response with Pagination Info:**
```json
{
    "count": 150,
    "next": "http://localhost:8000/api/products/?page=3&page_size=10",
    "previous": "http://localhost:8000/api/products/?page=1&page_size=10",
    "results": [...]
}
```

## Error Response Examples

### Authentication Errors (401)
```json
{
    "detail": "Authentication credentials were not provided."
}
```

```json
{
    "detail": "Given token not valid for any token type",
    "code": "token_not_valid",
    "messages": [
        "Token is invalid or expired"
    ]
}
```

### Validation Errors (400)
```json
{
    "email": ["This field is required."],
    "password": ["Ensure this field has at least 8 characters."],
    "non_field_errors": ["Passwords don't match."]
}
```

### Permission Errors (403)
```json
{
    "detail": "You do not have permission to perform this action."
}
```

### Not Found Errors (404)
```json
{
    "detail": "Not found."
}
```

### Server Errors (500)
```json
{
    "error": "Internal server error occurred.",
    "details": "..."
}
```

## Common Headers

### Authentication Required
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

### Content Type
```
Content-Type: application/json; charset=utf-8
```

## Testing Workflow Script

### Complete User Journey Test
```bash
#!/bin/bash

# 1. Register user
echo "Registering user..."
REGISTER_RESPONSE=$(curl -s -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "TestPass123!",
    "password_confirm": "TestPass123!"
  }')

ACCESS_TOKEN=$(echo $REGISTER_RESPONSE | jq -r '.tokens.access')
echo "Access Token: $ACCESS_TOKEN"

# 2. Create category and product
echo "Creating category..."
CATEGORY_RESPONSE=$(curl -s -X POST http://localhost:8000/api/products/categories/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d '{"name": "Electronics", "description": "Electronic devices"}')

CATEGORY_ID=$(echo $CATEGORY_RESPONSE | jq -r '.id')
echo "Category ID: $CATEGORY_ID"

# 3. Create product
echo "Creating product..."
PRODUCT_RESPONSE=$(curl -s -X POST http://localhost:8000/api/products/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d "{
    \"name\": \"Smartphone\",
    \"description\": \"Latest smartphone\",
    \"price\": \"699.99\",
    \"category\": $CATEGORY_ID,
    \"sku\": \"PHONE001\",
    \"stock_quantity\": 50
  }")

PRODUCT_ID=$(echo $PRODUCT_RESPONSE | jq -r '.id')
echo "Product ID: $PRODUCT_ID"

# 4. Add to cart
echo "Adding to cart..."
CART_RESPONSE=$(curl -s -X POST http://localhost:8000/api/cart/add-item/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d "{\"product_id\": $PRODUCT_ID, \"quantity\": 2}")

echo "Cart Response: $CART_RESPONSE"

# 5. Get cart summary
echo "Getting cart summary..."
CART_SUMMARY=$(curl -s -X GET http://localhost:8000/api/cart/summary/ \
  -H "Authorization: Bearer $ACCESS_TOKEN")

echo "Cart Summary: $CART_SUMMARY"

# 6. Create order
echo "Creating order..."
ORDER_RESPONSE=$(curl -s -X POST http://localhost:8000/api/orders/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -d "{
    \"shipping_address_id\": 1,
    \"payment_method\": \"cod\",
    \"subtotal\": \"1399.98\",
    \"tax_amount\": \"139.99\",
    \"shipping_cost\": \"15.00\",
    \"total_amount\": \"1554.97\"
  }")

echo "Order Response: $ORDER_RESPONSE"

echo "✅ Test workflow completed!"
```

## Rate Limiting

The API implements rate limiting. Default limits:
- **Anonymous users**: 100 requests per hour
- **Authenticated users**: 1000 requests per hour

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 950
X-RateLimit-Reset: 1630000000 (Unix timestamp)
```

## Environment Setup

### Required Tools
- `curl` (or Postman/Insomnia)
- `jq` (for JSON processing)
- Access to the running server at `http://localhost:8000`

### Quick Setup Script
```bash
# Set base URL
export API_BASE="http://localhost:8000/api"

# Store your token
export TOKEN="YOUR_ACCESS_TOKEN"

# Common headers
export HEADERS="-H \"Content-Type: application/json\" -H \"Authorization: Bearer $TOKEN\""

# Example usage:
curl -X GET $API_BASE/products/categories/ $HEADERS
```

## Production Considerations

- Use HTTPS in production
- Implement proper rate limiting
- Add request/response logging
- Monitor API performance
- Set up API monitoring
- Use environment variables for sensitive data
- Implement proper error logging
- Add API versioning (/api/v1/)