import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  ScrollView,
  Image,
  TouchableOpacity,
  StyleSheet,
  Alert,
  ActivityIndicator,
} from 'react-native';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { useCart } from '@/contexts/CartContext';
import { productsAPI } from '@/services/api';

interface Product {
  id: number;
  name: string;
  description: string;
  price: string;
  discount_price?: string;
  category: {
    id: number;
    name: string;
  };
  brand: string;
  sku: string;
  stock_quantity: number;
  weight?: string;
  dimensions?: string;
  color?: string;
  material?: string;
  is_active: boolean;
  is_featured: boolean;
  images: Array<{
    id: number;
    image: string;
    is_primary: boolean;
    alt_text?: string;
  }>;
  average_rating: number;
  review_count: number;
}

interface Review {
  id: number;
  user: {
    username: string;
  };
  rating: number;
  title?: string;
  comment: string;
  is_verified_purchase: boolean;
  created_at: string;
}

export default function ProductDetailScreen() {
  const [product, setProduct] = useState<Product | null>(null);
  const [reviews, setReviews] = useState<Review[]>([]);
  const [selectedImageIndex, setSelectedImageIndex] = useState(0);
  const [quantity, setQuantity] = useState(1);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();
  const { id } = useLocalSearchParams();
  const { addToCart } = useCart();

  useEffect(() => {
    loadProduct();
    loadReviews();
  }, [id]);

  const loadProduct = async () => {
    try {
      const response = await productsAPI.getProduct(Number(id));
      setProduct(response.data);
    } catch (error) {
      console.error('Failed to load product:', error);
      Alert.alert('Error', 'Failed to load product');
      router.back();
    } finally {
      setIsLoading(false);
    }
  };

  const loadReviews = async () => {
    try {
      const response = await productsAPI.getProductReviews(Number(id));
      setReviews(response.data.results || response.data);
    } catch (error) {
      console.error('Failed to load reviews:', error);
    }
  };

  const handleAddToCart = async () => {
    if (!product) return;

    try {
      await addToCart(product.id, quantity);
      Alert.alert('Success', `${product.name} added to cart`);
    } catch (error) {
      Alert.alert('Error', 'Failed to add to cart');
    }
  };

  const renderStars = (rating: number) => {
    return '⭐'.repeat(Math.floor(rating)) + (rating % 1 >= 0.5 ? '⭐' : '');
  };

  if (isLoading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#4CAF50" />
      </View>
    );
  }

  if (!product) {
    return (
      <View style={styles.errorContainer}>
        <Text style={styles.errorText}>Product not found</Text>
      </View>
    );
  }

  const currentImage = product.images[selectedImageIndex];
  const imageUrl = currentImage ? `http://localhost:8000${currentImage.image}` : null;
  const effectivePrice = product.discount_price || product.price;
  const hasDiscount = product.discount_price && product.discount_price !== product.price;

  return (
    <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
      {imageUrl && (
        <View style={styles.imageContainer}>
          <Image source={{ uri: imageUrl }} style={styles.mainImage} />
          {product.images.length > 1 && (
            <ScrollView
              horizontal
              showsHorizontalScrollIndicator={false}
              style={styles.imageThumbnails}
              contentContainerStyle={styles.thumbnailsContent}
            >
              {product.images.map((image, index) => (
                <TouchableOpacity
                  key={image.id}
                  onPress={() => setSelectedImageIndex(index)}
                >
                  <Image
                    source={{ uri: `http://localhost:8000${image.image}` }}
                    style={[
                      styles.thumbnail,
                      selectedImageIndex === index && styles.thumbnailSelected,
                    ]}
                  />
                </TouchableOpacity>
              ))}
            </ScrollView>
          )}
        </View>
      )}

      <View style={styles.content}>
        <Text style={styles.productName}>{product.name}</Text>
        <Text style={styles.productBrand}>{product.brand}</Text>

        <View style={styles.priceContainer}>
          {hasDiscount && (
            <Text style={styles.originalPrice}>${product.price}</Text>
          )}
          <Text style={styles.currentPrice}>${effectivePrice}</Text>
          {hasDiscount && (
            <Text style={styles.discountBadge}>
              Save {Math.round((parseFloat(product.price) - parseFloat(effectivePrice)) / parseFloat(product.price) * 100)}%
            </Text>
          )}
        </View>

        <View style={styles.ratingContainer}>
          <Text style={styles.rating}>
            {renderStars(product.average_rating)} {product.average_rating.toFixed(1)} ({product.review_count} reviews)
          </Text>
        </View>

        <View style={styles.stockContainer}>
          <Text style={[
            styles.stockText,
            product.stock_quantity > 0 ? styles.inStock : styles.outOfStock,
          ]}>
            {product.stock_quantity > 0 ? `In Stock (${product.stock_quantity} available)` : 'Out of Stock'}
          </Text>
        </View>

        <View style={styles.quantityContainer}>
          <Text style={styles.quantityLabel}>Quantity:</Text>
          <View style={styles.quantityControls}>
            <TouchableOpacity
              style={styles.quantityButton}
              onPress={() => setQuantity(Math.max(1, quantity - 1))}
            >
              <Text style={styles.quantityButtonText}>-</Text>
            </TouchableOpacity>
            <Text style={styles.quantityValue}>{quantity}</Text>
            <TouchableOpacity
              style={styles.quantityButton}
              onPress={() => setQuantity(Math.min(product.stock_quantity, quantity + 1))}
            >
              <Text style={styles.quantityButtonText}>+</Text>
            </TouchableOpacity>
          </View>
        </View>

        <TouchableOpacity
          style={[
            styles.addToCartButton,
            product.stock_quantity === 0 && styles.disabledButton,
          ]}
          onPress={handleAddToCart}
          disabled={product.stock_quantity === 0}
        >
          <Text style={styles.addToCartText}>
            {product.stock_quantity === 0 ? 'Out of Stock' : 'Add to Cart'}
          </Text>
        </TouchableOpacity>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Description</Text>
          <Text style={styles.description}>{product.description}</Text>
        </View>

        {(product.weight || product.dimensions || product.color || product.material) && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Product Details</Text>
            {product.weight && (
              <Text style={styles.detail}>Weight: {product.weight}</Text>
            )}
            {product.dimensions && (
              <Text style={styles.detail}>Dimensions: {product.dimensions}</Text>
            )}
            {product.color && (
              <Text style={styles.detail}>Color: {product.color}</Text>
            )}
            {product.material && (
              <Text style={styles.detail}>Material: {product.material}</Text>
            )}
          </View>
        )}

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Reviews ({reviews.length})</Text>
          {reviews.length === 0 ? (
            <Text style={styles.noReviews}>No reviews yet</Text>
          ) : (
            reviews.map((review) => (
              <View key={review.id} style={styles.reviewCard}>
                <View style={styles.reviewHeader}>
                  <Text style={styles.reviewUser}>{review.user.username}</Text>
                  <Text style={styles.reviewRating}>
                    {renderStars(review.rating)}
                  </Text>
                </View>
                {review.title && (
                  <Text style={styles.reviewTitle}>{review.title}</Text>
                )}
                <Text style={styles.reviewComment}>{review.comment}</Text>
                {review.is_verified_purchase && (
                  <Text style={styles.verifiedBadge}>✓ Verified Purchase</Text>
                )}
              </View>
            ))
          )}
        </View>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  errorContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  errorText: {
    fontSize: 18,
    color: '#666',
  },
  imageContainer: {
    position: 'relative',
  },
  mainImage: {
    width: '100%',
    height: 300,
    backgroundColor: '#f0f0f0',
  },
  imageThumbnails: {
    position: 'absolute',
    bottom: 10,
    left: 0,
    right: 0,
  },
  thumbnailsContent: {
    paddingHorizontal: 20,
    gap: 10,
  },
  thumbnail: {
    width: 60,
    height: 60,
    borderRadius: 8,
    borderWidth: 2,
    borderColor: 'transparent',
  },
  thumbnailSelected: {
    borderColor: '#4CAF50',
  },
  content: {
    padding: 20,
  },
  productName: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 4,
    color: '#333',
  },
  productBrand: {
    fontSize: 16,
    color: '#666',
    marginBottom: 16,
  },
  priceContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
  },
  originalPrice: {
    fontSize: 16,
    color: '#999',
    textDecorationLine: 'line-through',
    marginRight: 8,
  },
  currentPrice: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#4CAF50',
  },
  discountBadge: {
    backgroundColor: '#4CAF50',
    color: '#fff',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
    fontSize: 12,
    marginLeft: 8,
  },
  ratingContainer: {
    marginBottom: 16,
  },
  rating: {
    fontSize: 16,
    color: '#666',
  },
  stockContainer: {
    marginBottom: 20,
  },
  stockText: {
    fontSize: 14,
    fontWeight: '500',
  },
  inStock: {
    color: '#4CAF50',
  },
  outOfStock: {
    color: '#f44336',
  },
  quantityContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 20,
  },
  quantityLabel: {
    fontSize: 16,
    fontWeight: '500',
    color: '#333',
  },
  quantityControls: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 16,
  },
  quantityButton: {
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: '#f0f0f0',
    justifyContent: 'center',
    alignItems: 'center',
  },
  quantityButtonText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
  },
  quantityValue: {
    fontSize: 16,
    fontWeight: '500',
    minWidth: 20,
    textAlign: 'center',
  },
  addToCartButton: {
    backgroundColor: '#4CAF50',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginBottom: 24,
  },
  disabledButton: {
    backgroundColor: '#ccc',
  },
  addToCartText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  section: {
    marginBottom: 24,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    marginBottom: 12,
    color: '#333',
  },
  description: {
    fontSize: 16,
    lineHeight: 24,
    color: '#666',
  },
  detail: {
    fontSize: 16,
    color: '#666',
    marginBottom: 4,
  },
  noReviews: {
    fontSize: 16,
    color: '#666',
    fontStyle: 'italic',
  },
  reviewCard: {
    backgroundColor: '#f9f9f9',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
  },
  reviewHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  reviewUser: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
  },
  reviewRating: {
    fontSize: 14,
    color: '#666',
  },
  reviewTitle: {
    fontSize: 16,
    fontWeight: '500',
    color: '#333',
    marginBottom: 4,
  },
  reviewComment: {
    fontSize: 14,
    color: '#666',
    lineHeight: 20,
  },
  verifiedBadge: {
    fontSize: 12,
    color: '#4CAF50',
    fontWeight: '500',
    marginTop: 8,
  },
});