import {
  createContext,
  createElement,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import {
  apiClient,
  clearAuthToken,
  getAuthToken,
  setAuthToken,
  setUnauthorizedHandler,
} from "../api/client";
import type { User, UserCreate, UserLogin } from "../types/models";

export interface UseAuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (payload: UserLogin) => Promise<void>;
  register: (payload: UserCreate) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<UseAuthState | null>(null);

interface AuthProviderProps {
  children: ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(() => getAuthToken() !== null);

  const logout = useCallback(() => {
    clearAuthToken();
    setUser(null);
  }, []);

  // Reaccionar ante respuestas 401 por token vencido o inválido
  useEffect(() => {
    setUnauthorizedHandler(logout);
    return () => {
      setUnauthorizedHandler(null);
    };
  }, [logout]);

  // Validar sesión existente al montar la aplicación si hay token guardado
  useEffect(() => {
    const token = getAuthToken();
    if (!token) {
      return;
    }

    let isMounted = true;
    apiClient
      .getMe()
      .then((currentUser) => {
        if (isMounted) {
          setUser(currentUser);
        }
      })
      .catch(() => {
        clearAuthToken();
        if (isMounted) {
          setUser(null);
        }
      })
      .finally(() => {
        if (isMounted) {
          setIsLoading(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, []);

  const login = useCallback(async (payload: UserLogin) => {
    const tokenResponse = await apiClient.login(payload);
    setAuthToken(tokenResponse.access_token);
    try {
      const currentUser = await apiClient.getMe();
      setUser(currentUser);
    } catch (error) {
      clearAuthToken();
      setUser(null);
      throw error;
    }
  }, []);

  const register = useCallback(
    async (payload: UserCreate) => {
      await apiClient.register(payload);
      await login({ email: payload.email, password: payload.password });
    },
    [login],
  );

  const value = useMemo<UseAuthState>(
    () => ({
      user,
      isAuthenticated: user !== null,
      isLoading,
      login,
      register,
      logout,
    }),
    [user, isLoading, login, register, logout],
  );

  return createElement(AuthContext.Provider, { value }, children);
}

export function useAuth(): UseAuthState {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth debe utilizarse dentro de AuthProvider");
  }
  return context;
}
