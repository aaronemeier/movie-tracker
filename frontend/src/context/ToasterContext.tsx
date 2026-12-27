import {ActionDispatch, createContext, useContext, useReducer} from 'react';

export interface Toaster {
  title: string;
  message: string;
  type: 'success' | 'error';
  isShown: boolean;
}

export interface ToasterAction {
  type: 'SHOW' | 'HIDE';
  payload?: {
    title: string;
    message: string;
    type: 'success' | 'error';
  };
}

const initialValues: Toaster = {
  title: '',
  message: '',
  type: 'success',
  isShown: false,
};

const ToasterContext = createContext(initialValues);
const ToasterDispatchContext = createContext<ActionDispatch<[ToasterAction]> | null>(null);

export default function ToasterProvider({children}: {children: React.ReactNode}) {
  const [toast, dispatch] = useReducer<Toaster, [ToasterAction]>((state, action) => {
    switch (action.type) {
      case 'SHOW':
        return {
          ...state,
          title: action?.payload?.title ?? '',
          message: action?.payload?.message ?? '',
          type: action?.payload?.type ?? 'success',
          isShown: true,
        };
      case 'HIDE':
        return {
          ...state,
          isShown: false,
        };
      default:
        throw Error('Unknown action: ' + action.type);
    }
  }, initialValues);

  return (
    <ToasterContext.Provider value={toast}>
      <ToasterDispatchContext.Provider value={dispatch}>{children}</ToasterDispatchContext.Provider>
    </ToasterContext.Provider>
  );
}

export function useToaster() {
  return useContext(ToasterContext);
}

export function useToastDispatch(): ActionDispatch<[ToasterAction]> {
  return useContext(ToasterDispatchContext)!;
}
