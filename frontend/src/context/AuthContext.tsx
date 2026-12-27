'use client';

import React, {ActionDispatch, createContext, useContext, useEffect, useReducer} from 'react';
import {User} from '@/models/User';
import {CookieValueTypes, getCookie} from 'cookies-next';

export interface Auth {
  user: User | null;
  isAuthenticated: boolean;
  isAdmin: boolean;
  isLoading: boolean;
}

export interface AuthAction {
  type: 'SET_AUTH' | 'CLEAR_AUTH';
  payload?: {
    user: User | null;
    isAuthenticated?: boolean;
    isAdmin?: boolean;
    isLoading?: boolean;
  };
}

const initialValues: Auth = {
  user: null,
  isAuthenticated: false,
  isAdmin: false,
  isLoading: true,
};

const AuthContext = createContext(initialValues);
const AuthDispatchContext = createContext<ActionDispatch<[AuthAction]> | null>(null);

export default function AuthProvider({children}: {children: React.ReactNode}) {
  const [user, dispatch] = useReducer<Auth, [AuthAction]>((state, action) => {
    switch (action.type) {
      case 'SET_AUTH':
        return {
          ...state,
          user: User.fromDto(action.payload?.user) ?? null,
          isAuthenticated: action.payload?.isAuthenticated ?? false,
          isAdmin: action.payload?.isAdmin ?? false,
          isLoading: false,
        };
      case 'CLEAR_AUTH':
        return {
          ...initialValues,
          isLoading: false,
        };
      default:
        throw new Error(`Unknown action type: ${action.type}`);
    }
  }, initialValues);

  useEffect(() => {
    // @ts-expect-error It's always a CookieValueTypes on the client
    const currentUser: CookieValueTypes = getCookie('user');
    if (currentUser) {
      const user: User = JSON.parse(currentUser);
      dispatch({
        type: 'SET_AUTH',
        payload: {
          user: user,
          isAuthenticated: true,
          isAdmin: user.isAdmin,
          isLoading: true,
        },
      });
    } else {
      dispatch({
        type: 'CLEAR_AUTH',
      });
    }
  }, []);

  return (
    <AuthContext.Provider value={user}>
      <AuthDispatchContext.Provider value={dispatch}>{children}</AuthDispatchContext.Provider>
    </AuthContext.Provider>
  );
}

export function useAuthProvider() {
  return useContext(AuthContext);
}

export function useAuthDispatch(): ActionDispatch<[AuthAction]> {
  return useContext(AuthDispatchContext)!;
}
