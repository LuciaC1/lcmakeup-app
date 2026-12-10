import type {
  HealthResponse,
  Product,
  ProductCreate,
  ProductFilters,
  ProductUpdate,
  TokenResponse,
  User,
  UserCreate,
  UserLogin,
} from "../types/models";

const API_BASE_URL = import.meta.env.VITE_API_URL ?? "";
const AUTH_TOKEN_KEY = "lux_access_token";

let unauthorizedHandler: (() => void) | null = null;

interface FastApiValidationErrorItem {
  msg?: string;
  loc?: Array<string | number>;
}

interface ApiErrorBody {
  detail?: string | FastApiValidationErrorItem[];
  code?: string;
}

export class ApiError extends Error {
  status: number;
  code?: string;

  constructor(status: number, message: string, code?: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

// Helpers de persistencia del token JWT en almacenamiento local
export function getAuthToken(): string | null {
  try {
    return window.localStorage.getItem(AUTH_TOKEN_KEY);
  } catch {
    return null;
  }
}

export function setAuthToken(token: string): void {
  try {
    window.localStorage.setItem(AUTH_TOKEN_KEY, token);
  } catch {
    // Ignorar si localStorage no está disponible
  }
}

export function clearAuthToken(): void {
  try {
    window.localStorage.removeItem(AUTH_TOKEN_KEY);
  } catch {
    // Ignorar si localStorage no está disponible
  }
}

// Permite que la capa de autenticación reaccione globalmente ante un 401 por token expirado/inválido
export function setUnauthorizedHandler(handler: (() => void) | null): void {
  unauthorizedHandler = handler;
}

function buildQueryString(params: Record<string, string | number | undefined>): string {
  const searchParams = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined) {
      searchParams.set(key, String(value));
    }
  }
  const query = searchParams.toString();
  return query ? `?${query}` : "";
}

function extractErrorMessage(
  errorBody: ApiErrorBody,
  fallbackMessage: string,
): { message: string; code?: string } {
  if (typeof errorBody.detail === "string" && errorBody.detail.trim()) {
    return { message: errorBody.detail, code: errorBody.code };
  }

  if (Array.isArray(errorBody.detail) && errorBody.detail.length > 0) {
    const messages = errorBody.detail
      .map((item) => item.msg)
      .filter((msg): msg is string => typeof msg === "string" && msg.trim().length > 0);
    if (messages.length > 0) {
      return {
        message: messages.join(". "),
        code: errorBody.code ?? "validation_error",
      };
    }
  }

  return { message: fallbackMessage, code: errorBody.code };
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  const isFormData = options.body instanceof FormData;

  if (!isFormData && !headers.has("Content-Type") && options.body !== undefined) {
    headers.set("Content-Type", "application/json");
  }

  // Adjuntar token JWT guardado si la request no define Authorization manualmente
  let sentAuthHeader = headers.has("Authorization");
  if (!sentAuthHeader) {
    const token = getAuthToken();
    if (token) {
      headers.set("Authorization", `Bearer ${token}`);
      sentAuthHeader = true;
    }
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let message = response.statusText || "Error en la solicitud";
    let code: string | undefined;

    try {
      const errorBody = (await response.json()) as ApiErrorBody;
      const parsed = extractErrorMessage(errorBody, message);
      message = parsed.message;
      code = parsed.code;
    } catch {
      // Mantener mensaje por defecto si el cuerpo no es JSON válido
    }

    if (response.status === 401 && sentAuthHeader && unauthorizedHandler) {
      unauthorizedHandler();
    }

    throw new ApiError(response.status, message, code);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export const apiClient = {
  // Salud
  getHealth: () => request<HealthResponse>("/health"),

  // Autenticación
  register: (payload: UserCreate) =>
    request<User>("/api/v1/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  login: (payload: UserLogin) =>
    request<TokenResponse>("/api/v1/auth/login", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getMe: () => request<User>("/api/v1/auth/me"),

  // Productos
  listProducts: (filters?: ProductFilters) => {
    const query = filters
      ? buildQueryString({
          category: filters.category,
          status: filters.status,
          limit: filters.limit,
          offset: filters.offset,
        })
      : "";
    return request<Product[]>(`/api/v1/products${query}`);
  },

  listExpiringProducts: (days?: number) => {
    const query = buildQueryString({ days });
    return request<Product[]>(`/api/v1/products/expiring${query}`);
  },

  getProduct: (productId: string) =>
    request<Product>(`/api/v1/products/${encodeURIComponent(productId)}`),

  createProduct: (payload: ProductCreate) =>
    request<Product>("/api/v1/products", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  updateProduct: (productId: string, payload: ProductUpdate) =>
    request<Product>(`/api/v1/products/${encodeURIComponent(productId)}`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  deleteProduct: (productId: string) =>
    request<void>(`/api/v1/products/${encodeURIComponent(productId)}`, {
      method: "DELETE",
    }),

  uploadProductPhoto: (productId: string, file: File) => {
    const formData = new FormData();
    formData.append("file", file);
    return request<Product>(`/api/v1/products/${encodeURIComponent(productId)}/photo`, {
      method: "POST",
      body: formData,
    });
  },
};
