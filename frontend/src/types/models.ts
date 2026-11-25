// Tipos que reflejan los esquemas Pydantic del backend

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
  category: string;
  shade: string | null;
  finish: string | null;
  purchased_at: string | null;
  opened_at: string | null;
  pao_months: number | null;
  expires_at: string | null;
  status: string;
  photo_url: string | null;
  notes: string | null;
  created_at: string;
}

export interface ProductCreate {
  name: string;
  brand: string;
  category: string;
  shade?: string | null;
  finish?: string | null;
  purchased_at?: string | null;
  opened_at?: string | null;
  pao_months?: number | null;
  expires_at?: string | null;
  status?: string;
  photo_url?: string | null;
  notes?: string | null;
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
