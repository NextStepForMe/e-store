from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Category, Product, ProductImage, Review, Wishlist


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'image', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class ProductImageSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'image_url', 'alt_text', 'is_primary', 'created_at']
        read_only_fields = ['created_at']

    def get_image_url(self, obj):
        if obj.image:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.image.url)
            return obj.image.url
        return None


class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'user', 'rating', 'title', 'comment', 'is_verified_purchase', 'created_at', 'updated_at']
        read_only_fields = ['user', 'is_verified_purchase', 'created_at', 'updated_at']

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value


class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    effective_price = serializers.ReadOnlyField()
    discount_percentage = serializers.ReadOnlyField()
    average_rating = serializers.ReadOnlyField()
    review_count = serializers.ReadOnlyField()
    primary_image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'description', 'price', 'discount_price', 'effective_price',
            'discount_percentage', 'category', 'category_name', 'brand', 'sku',
            'stock_quantity', 'is_active', 'is_featured', 'average_rating',
            'review_count', 'primary_image', 'created_at'
        ]
        read_only_fields = ['created_at']

    def get_primary_image(self, obj):
        primary_image = obj.images.filter(is_primary=True).first()
        if primary_image:
            serializer = ProductImageSerializer(primary_image, context=self.context)
            return serializer.data
        # Return first image if no primary image exists
        first_image = obj.images.first()
        if first_image:
            serializer = ProductImageSerializer(first_image, context=self.context)
            return serializer.data
        return None


class ProductDetailSerializer(ProductListSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)
    is_in_wishlist = serializers.SerializerMethodField()

    class Meta(ProductListSerializer.Meta):
        fields = ProductListSerializer.Meta.fields + [
            'weight', 'dimensions', 'color', 'material', 'images', 'reviews', 'is_in_wishlist'
        ]

    def get_is_in_wishlist(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Wishlist.objects.filter(user=request.user, product=obj).exists()
        return False


class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'description', 'price', 'discount_price', 'category',
            'brand', 'sku', 'stock_quantity', 'weight', 'dimensions',
            'color', 'material', 'is_active', 'is_featured', 'images'
        ]

    def validate_sku(self, value):
        # Check if SKU is unique (excluding current product for updates)
        user = self.context['request'].user
        queryset = Product.objects.filter(sku=value)
        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError("A product with this SKU already exists.")
        return value

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than 0.")
        return value

    def validate_discount_price(self, value):
        if value and value <= 0:
            raise serializers.ValidationError("Discount price must be greater than 0.")
        return value

    def validate(self, data):
        if data.get('discount_price') and data['discount_price'] >= data['price']:
            raise serializers.ValidationError("Discount price must be less than the regular price.")
        return data


class WishlistSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Wishlist
        fields = ['id', 'product', 'product_id', 'created_at']
        read_only_fields = ['created_at']

    def validate_product_id(self, value):
        try:
            product = Product.objects.get(id=value, is_active=True)
        except Product.DoesNotExist:
            raise serializers.ValidationError("Product not found or not active.")
        return value

    def create(self, validated_data):
        user = self.context['request'].user
        product_id = validated_data.pop('product_id')
        product = Product.objects.get(id=product_id)

        wishlist, created = Wishlist.objects.get_or_create(
            user=user, product=product
        )
        if not created:
            raise serializers.ValidationError("Product already in wishlist.")

        return wishlist