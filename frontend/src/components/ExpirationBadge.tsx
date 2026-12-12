import type { Product, ProductCategory, ProductStatus } from "../types/models";

export const CATEGORY_LABELS: Record<ProductCategory, string> = {
  base: "Base",
  corrector: "Corrector",
  rubor: "Rubor",
  bronceador: "Bronceador",
  iluminador: "Iluminador",
  sombra: "Sombra",
  delineador: "Delineador",
  mascara: "Máscara",
  cejas: "Cejas",
  labial: "Labial",
  skincare: "Skincare",
  brochas: "Brochas",
  otro: "Otro",
};

export const STATUS_LABELS: Record<ProductStatus, string> = {
  sin_abrir: "Sin abrir",
  en_uso: "En uso",
  terminado: "Terminado",
};

// Orden de chips en Mi Neceser (destacando primero las categorías del diseño)
export const CATEGORY_FILTER_ORDER: ProductCategory[] = [
  "base",
  "rubor",
  "sombra",
  "labial",
  "corrector",
  "bronceador",
  "iluminador",
  "delineador",
  "mascara",
  "cejas",
  "skincare",
  "brochas",
  "otro",
];

export const ALLOWED_PHOTO_TYPES = new Set(["image/jpeg", "image/png", "image/webp"]);
export const MAX_PHOTO_SIZE_BYTES = 5 * 1024 * 1024;

// Diferencia vencido (<0d), urgente (0..15d), próximo (16..30d) y vigente (>30d)
export type ExpirationState = "expired" | "urgent" | "soon" | "valid" | "none";

export function validatePhotoFile(file: File): string | null {
  if (!ALLOWED_PHOTO_TYPES.has(file.type)) {
    return "Formato no soportado. Usá JPG, PNG o WEBP.";
  }
  if (file.size > MAX_PHOTO_SIZE_BYTES) {
    return "La foto supera el límite máximo de 5 MB.";
  }
  return null;
}

export function getPlaceholderForCategory(category: ProductCategory): string {
  switch (category) {
    case "sombra":
    case "bronceador":
    case "iluminador":
      return "/placeholder-palette.svg";
    case "rubor":
    case "corrector":
      return "/placeholder-blush.svg";
    case "base":
    case "skincare":
      return "/placeholder-foundation.svg";
    default:
      return "/placeholder-lipstick.svg";
  }
}

function parseIsoDateLocal(isoDate: string): Date | null {
  const parts = isoDate.split("-").map(Number);
  if (parts.length !== 3 || parts.some((n) => Number.isNaN(n))) {
    return null;
  }
  const [year, month, day] = parts;
  return new Date(year, month - 1, day);
}

export function formatDateShort(isoDate: string | null): string {
  if (!isoDate) {
    return "—";
  }
  const date = parseIsoDateLocal(isoDate);
  if (!date) {
    return isoDate;
  }
  const rawMonth = new Intl.DateTimeFormat("es-AR", { month: "short" })
    .format(date)
    .replace(/\.$/, "");
  const month = rawMonth.charAt(0).toUpperCase() + rawMonth.slice(1);
  return `${date.getDate()} ${month} ${date.getFullYear()}`;
}

// Replica dateutil.relativedelta(months=n) para previsualización exacta del PAO
export function addMonthsToIsoDate(isoDate: string, months: number): string | null {
  const date = parseIsoDateLocal(isoDate);
  if (!date || months < 0) {
    return null;
  }
  const totalMonths = date.getFullYear() * 12 + date.getMonth() + months;
  const targetYear = Math.floor(totalMonths / 12);
  const targetMonth = totalMonths % 12;
  const maxDayInMonth = new Date(targetYear, targetMonth + 1, 0).getDate();
  const targetDay = Math.min(date.getDate(), maxDayInMonth);

  const mm = String(targetMonth + 1).padStart(2, "0");
  const dd = String(targetDay).padStart(2, "0");
  return `${targetYear}-${mm}-${dd}`;
}

// Calcula diferencia exacta en días calendario locales sin desfasajes por UTC ni horario de verano
export function getDaysUntilExpiration(expiresAt: string | null): number | null {
  if (!expiresAt) {
    return null;
  }
  const expDate = parseIsoDateLocal(expiresAt);
  if (!expDate) {
    return null;
  }
  const now = new Date();
  const todayUtc = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
  const expUtc = Date.UTC(expDate.getFullYear(), expDate.getMonth(), expDate.getDate());
  return Math.round((expUtc - todayUtc) / 86_400_000);
}

export function getExpirationState(expiresAt: string | null): ExpirationState {
  const days = getDaysUntilExpiration(expiresAt);
  if (days === null) {
    return "none";
  }
  if (days < 0) {
    return "expired";
  }
  if (days <= 15) {
    return "urgent";
  }
  if (days <= 30) {
    return "soon";
  }
  return "valid";
}

export function getExpirationCountdownLabel(
  expiresAt: string | null,
  options?: { showExtendedDays?: boolean },
): string {
  const days = getDaysUntilExpiration(expiresAt);
  if (days === null) {
    return "";
  }
  if (days < 0) {
    const absDays = Math.abs(days);
    return absDays === 1 ? "Venció ayer" : `Venció hace ${absDays} días`;
  }
  if (days === 0) {
    return "Vence hoy";
  }
  if (days === 1) {
    return "Vence mañana";
  }
  if (days <= 30 || (options?.showExtendedDays && days <= 60)) {
    return `Vence en ${days} días`;
  }
  return "Vigente";
}

export function getExpirationLabel(state: ExpirationState): string {
  switch (state) {
    case "expired":
      return "Vencido";
    case "urgent":
      return "Urgente";
    case "soon":
      return "Vence pronto";
    case "valid":
      return "Vigente";
    default:
      return "";
  }
}

interface ExpirationBadgeProps {
  product: Pick<Product, "expires_at" | "status" | "pao_months">;
  showExtendedDays?: boolean;
}

export function ExpirationBadge({ product, showExtendedDays = false }: ExpirationBadgeProps) {
  const state = getExpirationState(product.expires_at);
  const countdown = getExpirationCountdownLabel(product.expires_at, { showExtendedDays });

  if (state === "expired") {
    return (
      <span className="lux-badge lux-badge--expired">
        <img src="/icon-expired.svg" alt="" width={13} height={13} aria-hidden="true" />
        <span>{countdown || "Vencido"}</span>
      </span>
    );
  }

  if (state === "urgent") {
    return (
      <span className="lux-badge lux-badge--urgent">
        <img src="/icon-warn.svg" alt="" width={13} height={13} aria-hidden="true" />
        <span>{countdown || "Vence pronto"}</span>
      </span>
    );
  }

  if (state === "soon") {
    return (
      <span className="lux-badge lux-badge--warn">
        <img src="/icon-warn.svg" alt="" width={13} height={13} aria-hidden="true" />
        <span>{countdown || "Vence pronto"}</span>
      </span>
    );
  }

  if (state === "valid") {
    return (
      <span className="lux-badge lux-badge--valid">
        <img src="/icon-valid.svg" alt="" width={13} height={13} aria-hidden="true" />
        <span>{countdown || "Vigente"}</span>
      </span>
    );
  }

  if (product.status === "sin_abrir") {
    return (
      <span className="lux-badge lux-badge--neutral">
        <span>
          {product.pao_months !== null ? `Sin abrir · PAO ${product.pao_months}M` : "Sin abrir"}
        </span>
      </span>
    );
  }

  if (product.status === "terminado") {
    return (
      <span className="lux-badge lux-badge--neutral">
        <span>Terminado</span>
      </span>
    );
  }

  return (
    <span className="lux-badge lux-badge--neutral">
      <span>{product.pao_months !== null ? `PAO ${product.pao_months}M` : "En uso"}</span>
    </span>
  );
}
