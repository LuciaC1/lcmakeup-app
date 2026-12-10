// Tipos y constantes que reflejan los esquemas Pydantic y enums del backend

export const PRODUCT_CATEGORIES = [
  "base",
  "corrector",
  "rubor",
  "bronceador",
  "iluminador",
  "sombra",
  "delineador",
  "mascara",
  "cejas",
  "labial",
  "skincare",
  "brochas",
  "otro",
] as const;

export type ProductCategory = (typeof PRODUCT_CATEGORIES)[number];

export const PRODUCT_STATUSES = ["sin_abrir", "en_uso", "terminado"] as const;

export type ProductStatus = (typeof PRODUCT_STATUSES)[number];

export interface HealthResponse {
  status: string;
  service: string;
}

export interface User {
  id: string;
  email: string;
  created_at: string;
}

export interface UserCreate {
  email: string;
  password: string;
}

export interface UserLogin {
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface Product {
  id: string;
  user_id: string;
  name: string;
  brand: string;
  category: ProductCategory;
  shade: string | null;
  finish: string | null;
  purchased_at: string | null;
  opened_at: string | null;
  pao_months: number | null;
  expires_at: string | null;
  status: ProductStatus;
  photo_url: string | null;
  notes: string | null;
  created_at: string;
}

export interface ProductCreate {
  name: string;
  brand: string;
  category: ProductCategory;
  shade?: string | null;
  finish?: string | null;
  purchased_at?: string | null;
  opened_at?: string | null;
  pao_months?: number | null;
  status?: ProductStatus;
  notes?: string | null;
}

export interface ProductUpdate {
  name?: string;
  brand?: string;
  category?: ProductCategory;
  shade?: string | null;
  finish?: string | null;
  purchased_at?: string | null;
  opened_at?: string | null;
  pao_months?: number | null;
  status?: ProductStatus;
  notes?: string | null;
}

export interface ProductFilters {
  category?: ProductCategory;
  status?: ProductStatus;
  limit?: number;
  offset?: number;
}

export interface Look {
  id: string;
  user_id: string;
  name: string;
  occasion: string | null;
  photo_url: string | null;
  notes: string | null;
  is_favorite: boolean;
  created_at: string;
}

export interface LookCreate {
  name: string;
  occasion?: string | null;
  photo_url?: string | null;
  notes?: string | null;
  is_favorite?: boolean;
}

export interface LookProduct {
  look_id: string;
  product_id: string;
  area: string | null;
  step_order: number | null;
  notes: string | null;
}
