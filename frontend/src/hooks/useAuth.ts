import type { User } from "../types/models";

export interface UseAuthState {
  user: User | null;
  isAuthenticated: boolean;
}

export function useAuth(): UseAuthState {
  // TODO: Conectar con el estado real de autenticación JWT y apiClient.
  return {
    user: null,
    isAuthenticated: false,
  };
}
