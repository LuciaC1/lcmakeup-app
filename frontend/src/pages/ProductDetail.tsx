import { useCallback, useEffect, useRef, useState, type ChangeEvent } from "react";
import { useNavigate, useParams } from "react-router";
import { ApiError, apiClient } from "../api/client";
import {
  CATEGORY_LABELS,
  ExpirationBadge,
  STATUS_LABELS,
  formatDateShort,
  getExpirationCountdownLabel,
  getExpirationState,
  getPlaceholderForCategory,
  validatePhotoFile,
} from "../components/ExpirationBadge";
import type { Product, ProductUpdate } from "../types/models";

function getTodayIsoLocal(): string {
  const now = new Date();
  const yyyy = now.getFullYear();
  const mm = String(now.getMonth() + 1).padStart(2, "0");
  const dd = String(now.getDate()).padStart(2, "0");
  return `${yyyy}-${mm}-${dd}`;
}

export function ProductDetailPage() {
  const { productId } = useParams<{ productId: string }>();
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const [product, setProduct] = useState<Product | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [notFound, setNotFound] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const [isUploadingPhoto, setIsUploadingPhoto] = useState(false);
  const [photoError, setPhotoError] = useState<string | null>(null);

  const [confirmDelete, setConfirmDelete] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  const [isUpdatingStatus, setIsUpdatingStatus] = useState(false);
  const [statusFeedback, setStatusFeedback] = useState<string | null>(null);
  const [statusError, setStatusError] = useState<string | null>(null);

  // Limpiar mensaje de confirmación de cambio de estado automáticamente
  useEffect(() => {
    if (!statusFeedback) {
      return;
    }
    const timer = window.setTimeout(() => {
      setStatusFeedback(null);
    }, 4500);
    return () => {
      window.clearTimeout(timer);
    };
  }, [statusFeedback]);

  const loadProduct = useCallback(async () => {
    if (!productId) {
      setNotFound(true);
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setNotFound(false);
    setErrorMessage(null);
    try {
      const data = await apiClient.getProduct(productId);
      setProduct(data);
    } catch (error) {
      if (error instanceof ApiError && error.status === 404) {
        setNotFound(true);
      } else if (error instanceof ApiError) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage("No pudimos cargar el producto.");
      }
    } finally {
      setIsLoading(false);
    }
  }, [productId]);

  useEffect(() => {
    void loadProduct();
  }, [loadProduct]);

  const handlePhotoChange = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    // Permitir volver a elegir el mismo archivo si el usuario reintenta
    event.target.value = "";
    if (!file || !product) {
      return;
    }

    setPhotoError(null);
    const validationError = validatePhotoFile(file);
    if (validationError) {
      setPhotoError(validationError);
      return;
    }

    setIsUploadingPhoto(true);
    try {
      const updated = await apiClient.uploadProductPhoto(product.id, file);
      setProduct(updated);
    } catch (error) {
      if (error instanceof ApiError) {
        if (error.status === 415) {
          setPhotoError("Formato no soportado. Elegí una imagen JPG, PNG o WEBP.");
        } else if (error.status === 413) {
          setPhotoError("La imagen supera el máximo permitido de 5 MB.");
        } else {
          setPhotoError(error.message);
        }
      } else {
        setPhotoError("No pudimos subir la foto. Intentá de nuevo.");
      }
    } finally {
      setIsUploadingPhoto(false);
    }
  };

  const handleQuickStatusAction = async (action: "open_today" | "finish" | "reopen") => {
    if (!product) {
      return;
    }

    setStatusError(null);
    setStatusFeedback(null);
    setIsUpdatingStatus(true);

    const payload: ProductUpdate =
      action === "open_today"
        ? { status: "en_uso", opened_at: getTodayIsoLocal() }
        : action === "finish"
          ? { status: "terminado" }
          : { status: "en_uso" };

    try {
      const updated = await apiClient.updateProduct(product.id, payload);
      setProduct(updated);

      if (action === "open_today") {
        setStatusFeedback(
          updated.expires_at
            ? `¡Listo! Marcado en uso desde hoy. Vence el ${formatDateShort(updated.expires_at)}.`
            : "¡Listo! Marcado en uso desde hoy.",
        );
      } else if (action === "finish") {
        setStatusFeedback("Producto marcado como terminado.");
      } else {
        setStatusFeedback("Producto vuelto a «En uso».");
      }
    } catch (error) {
      setStatusError(
        error instanceof ApiError
          ? error.message
          : "No pudimos actualizar el estado del producto.",
      );
    } finally {
      setIsUpdatingStatus(false);
    }
  };

  const handleDelete = async () => {
    if (!product) {
      return;
    }
    setIsDeleting(true);
    setErrorMessage(null);
    try {
      await apiClient.deleteProduct(product.id);
      navigate("/inventory", { replace: true });
    } catch (error) {
      if (error instanceof ApiError) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage("No pudimos eliminar el producto.");
      }
      setIsDeleting(false);
    }
  };

  const expState = getExpirationState(product?.expires_at ?? null);
  const expiryCountdown = getExpirationCountdownLabel(product?.expires_at ?? null, {
    showExtendedDays: true,
  });
  const expiryCellClass =
    expState === "expired"
      ? "lux-pao-cell lux-pao-cell--expired"
      : expState === "urgent"
        ? "lux-pao-cell lux-pao-cell--urgent"
        : expState === "soon"
          ? "lux-pao-cell lux-pao-cell--warn"
          : expState === "valid"
            ? "lux-pao-cell lux-pao-cell--valid"
            : "lux-pao-cell";

  return (
    <div className="lux-subpage-shell">
      <header className="lux-top-bar">
        <div className="lux-top-bar__left">
          <button
            type="button"
            className="lux-icon-circle"
            onClick={() => navigate("/inventory")}
            aria-label="Volver a Mi Neceser"
          >
            <img src="/icon-back.svg" alt="" width={18} height={18} aria-hidden="true" />
          </button>
        </div>

        <h1 className="lux-top-bar__title">Detalle</h1>

        <div className="lux-top-bar__right">
          {product && (
            <>
              <button
                type="button"
                className="lux-icon-circle"
                onClick={() => navigate(`/products/${product.id}/edit`)}
                aria-label="Editar producto"
              >
                <img src="/icon-edit.svg" alt="" width={18} height={18} aria-hidden="true" />
              </button>
              <button
                type="button"
                className="lux-icon-circle"
                onClick={() => setConfirmDelete((prev) => !prev)}
                aria-label="Eliminar producto"
                aria-expanded={confirmDelete}
              >
                <img src="/icon-trash.svg" alt="" width={18} height={18} aria-hidden="true" />
              </button>
            </>
          )}
        </div>
      </header>

      <main className="lux-detail-content">
        {isLoading ? (
          <div className="lux-detail-skeleton" role="status" aria-label="Cargando detalle">
            <div className="lux-skeleton lux-skeleton--hero-photo" aria-hidden="true" />
            <div className="lux-skeleton-lines" aria-hidden="true">
              <div className="lux-skeleton lux-skeleton--eyebrow" />
              <div className="lux-skeleton lux-skeleton--title" />
              <div className="lux-skeleton lux-skeleton--pill" />
            </div>
            <div className="lux-pao-card" aria-hidden="true">
              <div className="lux-skeleton lux-skeleton--eyebrow" />
              <div className="lux-pao-grid">
                <div className="lux-skeleton lux-skeleton--cell" />
                <div className="lux-skeleton lux-skeleton--cell" />
                <div className="lux-skeleton lux-skeleton--cell" />
                <div className="lux-skeleton lux-skeleton--cell" />
              </div>
            </div>
          </div>
        ) : notFound ? (
          <div className="lux-state-card">
            <p className="lux-feature-title">Producto no encontrado</p>
            <p className="lux-feature-desc">
              Es posible que este producto haya sido eliminado o no pertenezca a tu cuenta.
            </p>
            <button
              type="button"
              className="lux-btn-primary"
              onClick={() => navigate("/inventory", { replace: true })}
            >
              Volver a Mi Neceser
            </button>
          </div>
        ) : !product ? (
          <div className="lux-state-card" role="alert">
            <p className="lux-alert-error">{errorMessage ?? "Ocurrió un error."}</p>
            <button type="button" className="lux-btn-secondary" onClick={() => void loadProduct()}>
              Reintentar
            </button>
          </div>
        ) : (
          <>
            {confirmDelete && (
              <div className="lux-confirm-card" role="alertdialog" aria-label="Confirmar eliminación">
                <p className="lux-feature-title">¿Eliminar «{product.name}»?</p>
                <p className="lux-feature-desc">
                  Esta acción no se puede deshacer y también borra su foto guardada.
                </p>
                <div className="lux-confirm-actions">
                  <button
                    type="button"
                    className="lux-btn-secondary"
                    onClick={() => setConfirmDelete(false)}
                    disabled={isDeleting}
                  >
                    Cancelar
                  </button>
                  <button
                    type="button"
                    className="lux-btn-danger"
                    onClick={() => void handleDelete()}
                    disabled={isDeleting}
                  >
                    {isDeleting ? "Eliminando..." : "Sí, eliminar"}
                  </button>
                </div>
              </div>
            )}

            {errorMessage && (
              <p className="lux-alert-error" role="alert">
                {errorMessage}
              </p>
            )}

            <div className="lux-detail-photo-card">
              {product.photo_url ? (
                <img
                  key={product.photo_url}
                  src={product.photo_url}
                  alt={product.name}
                  className="lux-detail-photo__img"
                />
              ) : (
                <img
                  src={getPlaceholderForCategory(product.category)}
                  alt=""
                  width={140}
                  height={140}
                  aria-hidden="true"
                />
              )}

              <input
                ref={fileInputRef}
                type="file"
                accept="image/jpeg,image/png,image/webp"
                className="lux-sr-only"
                onChange={(event) => void handlePhotoChange(event)}
              />

              <button
                type="button"
                className="lux-change-photo-btn"
                onClick={() => fileInputRef.current?.click()}
                disabled={isUploadingPhoto}
              >
                <img src="/icon-camera-sm.svg" alt="" width={14} height={14} aria-hidden="true" />
                <span>
                  {isUploadingPhoto
                    ? "Subiendo..."
                    : product.photo_url
                      ? "Cambiar foto"
                      : "Subir foto"}
                </span>
              </button>
            </div>

            {photoError && (
              <p className="lux-alert-error" role="alert">
                {photoError}
              </p>
            )}

            <div className="lux-product-identity">
              <p className="lux-screen-eyebrow">
                {CATEGORY_LABELS[product.category]} · {product.brand}
              </p>
              <h2 className="lux-screen-title">{product.name}</h2>

              <div className="lux-meta-chips">
                <ExpirationBadge product={product} />
                {product.shade && <span className="lux-meta-pill">{product.shade}</span>}
                {product.finish && <span className="lux-meta-pill">{product.finish}</span>}
                <span className="lux-meta-pill">{STATUS_LABELS[product.status]}</span>
              </div>
            </div>

            <div className="lux-quick-action-bar" aria-label="Acción rápida de estado">
              {product.status === "sin_abrir" && (
                <button
                  type="button"
                  className="lux-btn-primary"
                  onClick={() => void handleQuickStatusAction("open_today")}
                  disabled={isUpdatingStatus}
                >
                  {isUpdatingStatus ? "Actualizando..." : "Lo abrí hoy"}
                </button>
              )}

              {product.status === "en_uso" && (
                <button
                  type="button"
                  className="lux-btn-secondary"
                  onClick={() => void handleQuickStatusAction("finish")}
                  disabled={isUpdatingStatus}
                >
                  {isUpdatingStatus ? "Actualizando..." : "Marcar como terminado"}
                </button>
              )}

              {product.status === "terminado" && (
                <button
                  type="button"
                  className="lux-btn-secondary"
                  onClick={() => void handleQuickStatusAction("reopen")}
                  disabled={isUpdatingStatus}
                >
                  {isUpdatingStatus ? "Actualizando..." : "Volver a en uso"}
                </button>
              )}

              {statusFeedback && (
                <p className="lux-status-feedback" role="status" aria-live="polite">
                  <img src="/icon-valid.svg" alt="" width={15} height={15} aria-hidden="true" />
                  <span>{statusFeedback}</span>
                </p>
              )}

              {statusError && (
                <p className="lux-alert-error" role="alert">
                  {statusError}
                </p>
              )}
            </div>

            <section className="lux-pao-card" aria-label="Ciclo de vida y PAO">
              <p className="lux-section-eyebrow">CICLO DE VIDA Y PAO</p>
              <div className="lux-pao-grid">
                <div className="lux-pao-cell">
                  <span className="lux-pao-cell__label">Comprado</span>
                  <span className="lux-pao-cell__value">
                    {formatDateShort(product.purchased_at)}
                  </span>
                </div>
                <div className="lux-pao-cell">
                  <span className="lux-pao-cell__label">Abierto</span>
                  <span className="lux-pao-cell__value">
                    {formatDateShort(product.opened_at)}
                  </span>
                </div>
                <div className="lux-pao-cell">
                  <span className="lux-pao-cell__label">PAO</span>
                  <span className="lux-pao-cell__value">
                    {product.pao_months !== null ? `${product.pao_months} meses` : "—"}
                  </span>
                </div>
                <div className={expiryCellClass}>
                  <span className="lux-pao-cell__label">Vencimiento</span>
                  <span className="lux-pao-cell__value">
                    {formatDateShort(product.expires_at)}
                  </span>
                  {expiryCountdown && (
                    <span className="lux-pao-cell__sub">{expiryCountdown}</span>
                  )}
                </div>
              </div>
            </section>

            <section className="lux-notes-card" aria-label="Notas personales">
              <p className="lux-section-eyebrow">NOTAS PERSONALES</p>
              <p className={product.notes ? "lux-notes-text" : "lux-notes-empty"}>
                {product.notes || "Sin notas cargadas."}
              </p>
            </section>
          </>
        )}
      </main>
    </div>
  );
}
