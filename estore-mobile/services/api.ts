import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('accessToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refreshToken');
        if (refreshToken) {
          const response = await axios.post(`${API_BASE_URL}/auth/token/refresh/`, {
            refresh: refreshToken,
          });

          const { access } = response.data;
          localStorage.setItem('accessToken', access);

          // Retry the original request
          originalRequest.headers.Authorization = `Bearer ${access}`;
          return api(originalRequest);
        }
      } catch (refreshError) {
        // Refresh failed, redirect to login
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (userData: {
    username: string;
    email: string;
    password: string;
    password_confirm: string;
  }) => api.post('/auth/register/', userData),

  login: (credentials: {
    username: string;
    password: string;
  }) => api.post('/auth/login/', credentials),

  refreshToken: (refresh: string) =>
    api.post('/auth/token/refresh/', { refresh }),

  logout: () => api.post('/auth/logout/'),

  getUser: () => api.get('/auth/user/'),

  updateUser: (userData: any) => api.put('/auth/user/', userData),
};

// Products API
export const productsAPI = {
  getProducts: (params?: {
    page?: number;
    category?: string;
    search?: string;
    ordering?: string;
  }) => api.get('/products/', { params }),

  getProduct: (id: number) => api.get(`/products/${id}/`),

  getCategories: () => api.get('/products/categories/'),

  createProduct: (productData: any) => api.post('/products/', productData),

  updateProduct: (id: number, productData: any) =>
    api.put(`/products/${id}/`, productData),

  deleteProduct: (id: number) => api.delete(`/products/${id}/`),

  getProductReviews: (id: number) => api.get(`/products/${id}/reviews/`),

  createReview: (productId: number, reviewData: any) =>
    api.post(`/products/${productId}/reviews/`, reviewData),
};

// Cart API
export const cartAPI = {
  getCart: () => api.get('/cart/'),

  addToCart: (productId: number, quantity: number = 1) =>
    api.post('/cart/add/', { product_id: productId, quantity }),

  updateCartItem: (itemId: number, quantity: number) =>
    api.put(`/cart/items/${itemId}/`, { quantity }),

  removeFromCart: (itemId: number) =>
    api.delete(`/cart/items/${itemId}/`),

  clearCart: () => api.delete('/cart/'),

  applyCoupon: (code: string) =>
    api.post('/cart/apply-coupon/', { code }),

  removeCoupon: () => api.delete('/cart/coupon/'),
};

// Orders API
export const ordersAPI = {
  getOrders: (params?: { page?: number; status?: string }) =>
    api.get('/orders/', { params }),

  getOrder: (id: number) => api.get(`/orders/${id}/`),

  createOrder: (orderData: any) => api.post('/orders/', orderData),

  updateOrderStatus: (id: number, status: string) =>
    api.patch(`/orders/${id}/`, { status }),

  cancelOrder: (id: number) => api.post(`/orders/${id}/cancel/`),
};

// User Profile API
export const userAPI = {
  getProfile: () => api.get('/users/profile/'),

  updateProfile: (profileData: any) => api.put('/users/profile/', profileData),

  getAddresses: () => api.get('/users/addresses/'),

  createAddress: (addressData: any) =>
    api.post('/users/addresses/', addressData),

  updateAddress: (id: number, addressData: any) =>
    api.put(`/users/addresses/${id}/`, addressData),

  deleteAddress: (id: number) => api.delete(`/users/addresses/${id}/`),

  getPaymentMethods: () => api.get('/users/payment-methods/'),

  createPaymentMethod: (paymentData: any) =>
    api.post('/users/payment-methods/', paymentData),

  updatePaymentMethod: (id: number, paymentData: any) =>
    api.put(`/users/payment-methods/${id}/`, paymentData),

  deletePaymentMethod: (id: number) =>
    api.delete(`/users/payment-methods/${id}/`),
};

// Wishlist API
export const wishlistAPI = {
  getWishlist: () => api.get('/products/wishlist/'),

  addToWishlist: (productId: number) =>
    api.post('/products/wishlist/', { product_id: productId }),

  removeFromWishlist: (productId: number) =>
    api.delete(`/products/wishlist/${productId}/`),
};

export default api;