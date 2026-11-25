import type { HealthResponse } from "../types/models";

const API_BASE_URL = import.meta.env.VITE_API_URL ?? "";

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

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  if (!headers.has("Content-Type") && options.body) {
    headers.set("Content-Type", "application/json");
  }

  // TODO: Adjuntar token JWT guardado en almacenamiento seguro cuando se implemente auth.

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let message = response.statusText;
    let code: string | undefined;

    try {
      const errorBody = (await response.json()) as { detail?: string; code?: string };
      if (errorBody.detail) {
        message = errorBody.detail;
      }
      code = errorBody.code;
    } catch {
      // Mantener mensaje por defecto si el cuerpo no es JSON válido
    }

    throw new ApiError(response.status, message, code);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export const apiClient = {
  getHealth: () => request<HealthResponse>("/health"),
  // TODO: Agregar métodos para auth, products y looks cuando se implemente la lógica.
};
