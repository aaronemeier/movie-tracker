'use client';

import axios, {AxiosError, InternalAxiosRequestConfig} from 'axios';
import {settings} from '@/config';
import {deleteCookie, getCookie, setCookie} from 'cookies-next';

export const apiClient = axios.create({
  baseURL: settings.BACKEND_URL,
  timeout: 5000,
  headers: {
    'Content-Type': 'application/json',
  },
});

const authenticationInterceptor = (config: InternalAxiosRequestConfig) => {
  const token = getCookie('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
};

const languageInterceptor = (config: InternalAxiosRequestConfig) => {
  const locale = getLocale();
  config.headers['Accept-Language'] = `${locale.toLowerCase()};q=1.0, *q=0.5`;
  return config;
};

const errorHandler = (error: AxiosError) => {
  if (error.response?.status === 401) {
    return refreshToken(error);
  }
  if (error.status === 0 || error.message === 'Network Error') {
    redirect('/maintenance');
  }

  if (error.status === 404) {
    redirect('/not-found');
  }

  return Promise.reject(error);
};

interface RefreshTokenResponse {
  access: string;
}

type InternalAxiosRequestConfigWithRetryFlag = InternalAxiosRequestConfig & {_retry: boolean};

const refreshToken = async (error: AxiosError) => {
  const originalRequest = {...error.config, _retry: false} as InternalAxiosRequestConfigWithRetryFlag;
  const url = error?.response?.request?.responseURL || '';
  if (!url.includes('/auth/token') && !originalRequest?._retry) {
    originalRequest._retry = true;
    try {
      const refreshToken = getCookie('refreshToken');
      if (!refreshToken) {
        return Promise.reject(error);
      }
      const response = await apiClient.post('/auth/token/refresh/', {refresh: refreshToken});
      const refreshTokenResponse = response.data as RefreshTokenResponse;
      const token = refreshTokenResponse.access;
      setCookie('token', token);
      return apiClient(originalRequest);
    } catch (refreshError) {
      deleteCookie('token');
      deleteCookie('user');
      redirect('/login');
      return Promise.reject(refreshError);
    }
  }
  return Promise.reject(error);
};

apiClient.interceptors.request.use(authenticationInterceptor);
apiClient.interceptors.request.use(languageInterceptor);
apiClient.interceptors.response.use(undefined, errorHandler);

const redirect = (url: string) => {
  const locale = getLocale();
  if (!url.startsWith(`/${locale}`)) {
    url = `/${locale}/${url}`;
  }
  if (typeof window !== 'undefined') {
    window.location.href = url;
  }
};

const getLocale = () => {
  return localStorage.getItem('locale') || 'en';
};
