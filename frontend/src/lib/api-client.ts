// API client wrapper with token inclusion
import { apiService } from '../services/api';

/**
 * API Client that wraps the ApiService to provide specific endpoints
 */
class ApiClient {
  // Protected endpoint example
  static async getProtectedData() {
    try {
      const response = await apiService.get<{ message: string; user_id: string; email: string }>('/api/protected/protected-data');
      return response;
    } catch (error) {
      console.error('Error fetching protected data:', error);
      throw error;
    }
  }

  static async getDashboardData() {
    try {
      const response = await apiService.get<any>('/api/protected/dashboard');
      return response;
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      throw error;
    }
  }

  // Chat endpoint
  static async sendChatMessage(
    userId: string,
    message: string,
    conversationId?: string | null
  ): Promise<{
    conversation_id: string;
    response: string;
    tool_calls?: Array<{
      id: string;
      type: string;
      function: {
        name: string;
        arguments: string;
      };
    }>;
  }> {
    try {
      const response = await apiService.post(`/api/${userId}/chat`, {
        message,
        conversation_id: conversationId,
      });
      return response;
    } catch (error) {
      console.error('Error sending chat message:', error);
      throw error;
    }
  }

  // Method to set token (called after login)
  static setToken(token: string | null) {
    apiService.setToken(token);
  }

  // Method to get current token
  static getToken(): string | null {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('auth-token');
    }
    return null;
  }

  // Generic methods for flexibility
  static async get<T>(endpoint: string): Promise<T> {
    return apiService.get<T>(endpoint);
  }

  static async post<T>(endpoint: string, body: any): Promise<T> {
    return apiService.post<T>(endpoint, body);
  }

  static async put<T>(endpoint: string, body: any): Promise<T> {
    return apiService.put<T>(endpoint, body);
  }

  static async patch<T>(endpoint: string, body: any): Promise<T> {
    return apiService.patch<T>(endpoint, body);
  }

  static async delete<T>(endpoint: string): Promise<T> {
    return apiService.delete<T>(endpoint);
  }
}

export default ApiClient;

// Export convenience function for chat
export const sendChatMessage = ApiClient.sendChatMessage.bind(ApiClient);