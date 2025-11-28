import React, { createContext, useContext, useEffect, useState } from 'react';
import { cartAPI } from '@/services/api';

interface CartItem {
  id: number;
  product: {
    id: number;
    name: string;
    price: string;
    discount_price?: string;
    images: Array<{
      id: number;
      image: string;
      is_primary: boolean;
    }>;
  };
  quantity: number;
  effective_price: string;
  total_price: string;
  savings: string;
}

interface Cart {
  id: number;
  items: CartItem[];
  total_items: number;
  total_price: string;
  tax_amount: string;
  total_with_tax: string;
  applied_coupons: Array<{
    id: number;
    coupon: {
      code: string;
      description: string;
    };
    discount_amount: string;
  }>;
}

interface CartContextType {
  cart: Cart | null;
  isLoading: boolean;
  itemCount: number;
  total: string;
  addToCart: (productId: number, quantity?: number) => Promise<void>;
  updateQuantity: (itemId: number, quantity: number) => Promise<void>;
  removeFromCart: (itemId: number) => Promise<void>;
  clearCart: () => Promise<void>;
  applyCoupon: (code: string) => Promise<void>;
  removeCoupon: () => Promise<void>;
  refreshCart: () => Promise<void>;
}

const CartContext = createContext<CartContextType | undefined>(undefined);

export const useCart = () => {
  const context = useContext(CartContext);
  if (context === undefined) {
    throw new Error('useCart must be used within a CartProvider');
  }
  return context;
};

export const CartProvider: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  const [cart, setCart] = useState<Cart | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const itemCount = cart?.total_items || 0;
  const total = cart?.total_with_tax || '0.00';

  const refreshCart = async () => {
    try {
      setIsLoading(true);
      const response = await cartAPI.getCart();
      setCart(response.data);
    } catch (error) {
      console.error('Failed to fetch cart:', error);
      // If cart doesn't exist or user is not authenticated, set to null
      setCart(null);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    refreshCart();
  }, []);

  const addToCart = async (productId: number, quantity: number = 1) => {
    try {
      await cartAPI.addToCart(productId, quantity);
      await refreshCart();
    } catch (error) {
      console.error('Failed to add to cart:', error);
      throw error;
    }
  };

  const updateQuantity = async (itemId: number, quantity: number) => {
    try {
      await cartAPI.updateCartItem(itemId, quantity);
      await refreshCart();
    } catch (error) {
      console.error('Failed to update cart quantity:', error);
      throw error;
    }
  };

  const removeFromCart = async (itemId: number) => {
    try {
      await cartAPI.removeFromCart(itemId);
      await refreshCart();
    } catch (error) {
      console.error('Failed to remove from cart:', error);
      throw error;
    }
  };

  const clearCart = async () => {
    try {
      await cartAPI.clearCart();
      await refreshCart();
    } catch (error) {
      console.error('Failed to clear cart:', error);
      throw error;
    }
  };

  const applyCoupon = async (code: string) => {
    try {
      await cartAPI.applyCoupon(code);
      await refreshCart();
    } catch (error) {
      console.error('Failed to apply coupon:', error);
      throw error;
    }
  };

  const removeCoupon = async () => {
    try {
      await cartAPI.removeCoupon();
      await refreshCart();
    } catch (error) {
      console.error('Failed to remove coupon:', error);
      throw error;
    }
  };

  const value: CartContextType = {
    cart,
    isLoading,
    itemCount,
    total,
    addToCart,
    updateQuantity,
    removeFromCart,
    clearCart,
    applyCoupon,
    removeCoupon,
    refreshCart,
  };

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
};