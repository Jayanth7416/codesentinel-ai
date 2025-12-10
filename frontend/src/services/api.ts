import axios from 'axios';
import type {
  ReviewDetail,
  ReviewListResponse,
  ReviewStats,
  HealthResponse,
  ReviewCreateRequest,
} from '../types';

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Health check
export const checkHealth = async (): Promise<HealthResponse> => {
  const response = await api.get<HealthResponse>('/health');
  return response.data;
};

// Reviews
export const createReview = async (
  data: ReviewCreateRequest
): Promise<ReviewDetail> => {
  const response = await api.post<ReviewDetail>('/reviews', data);
  return response.data;
};

export const getReviews = async (
  page = 1,
  pageSize = 10,
  status?: string
): Promise<ReviewListResponse> => {
  const params = new URLSearchParams({
    page: String(page),
    page_size: String(pageSize),
  });
  if (status) {
    params.append('status', status);
  }
  const response = await api.get<ReviewListResponse>(`/reviews?${params}`);
  return response.data;
};

export const getReview = async (id: number): Promise<ReviewDetail> => {
  const response = await api.get<ReviewDetail>(`/reviews/${id}`);
  return response.data;
};

export const getStats = async (): Promise<ReviewStats> => {
  const response = await api.get<ReviewStats>('/reviews/stats');
  return response.data;
};

export default api;
