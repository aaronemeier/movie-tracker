'use client';

import {deleteCookie, getCookie, setCookie} from 'cookies-next';
import {useRouter} from '@/i18n/navigation';
import {useAuthDispatch} from '@/context/AuthContext';
import {User} from '@/models/User';
import {Credential} from '@/models/Credential';
import {apiClient} from '@/api/apiClient';

export const useAuth = () => {
  const router = useRouter();
  const auth = useAuthDispatch();

  const login = async (username: string, password: string) => {
    const response = await apiClient.post(`/auth/token/`, {username, password});

    const credential = Credential.fromDto(response.data);
    const user = credential.user;
    setCookie('token', credential.accessToken);
    setCookie('refreshToken', credential.refreshToken);
    setCookie('user', JSON.stringify(user));
    localStorage.setItem('locale', user.language);
    auth({
      type: 'SET_AUTH',
      payload: {
        user: user,
        isAuthenticated: true,
        isAdmin: user.isAdmin,
      },
    });
    router.push({pathname: '/discover'}, {locale: user.language});
  };

  const logout = async () => {
    const user = await getCookie('user');
    const language = User.fromDto(user).language || 'en';
    const refreshToken = getCookie('refreshToken');

    await apiClient.post(`/auth/token/logout/`, {token: refreshToken});

    deleteCookie('token');
    deleteCookie('refreshToken');
    deleteCookie('user');
    auth({type: 'CLEAR_AUTH'});
    router.push({pathname: '/login'}, {locale: language});
  };

  return {login, logout};
};
