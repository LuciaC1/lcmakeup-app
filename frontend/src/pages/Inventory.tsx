import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate, useSearchParams } from "react-router";
import { ApiError, apiClient } from "../api/client";
import {
  CATEGORY_FILTER_ORDER,
  CATEGORY_LABELS,
  ExpirationBadge,
  STATUS_LABELS,
  getExpirationState,
  getPlaceholderForCategory,
} from "../components/ExpirationBadge";
import type { Product, ProductCategory, ProductStatus } from "../types/models";

type StatusFilter = "all" | ProductStatus;
type CategoryFilter = "all" | ProductCategory;

const STATUS_FILTERS: Array<{ value: StatusFilter; label: string }> = [
  { value: "all", label: "Todos" },
  { value: "en_uso", label: "En uso" },
  { value: "sin_abrir", label: "Sin abrir" },
  { value: "terminado", label: "Terminado" },
];

export function InventoryPage() {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();

  const [products, setProducts] = useState<Product[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const [statusFilter, setStatusFilter] = useState<StatusFilter>("all");
  const [categoryFilter, setCategoryFilter] = useState<CategoryFilter>("all");
  const [searchQuery, setSearchQuery] = useState("");
  const [onlyAttention, setOnlyAttention] = useState<boolean>(
    () => searchParams.get("expiring") === "true",
  );

  // Sincronizar modo "requieren atención" si cambia el parámetro URL (ej. desde Perfil)
  useEffect(() => {
    setOnlyAttention(searchParams.get("expiring") === "true");
  }, [searchParams]);

  const loadProducts = useCallback(async () => {
    setIsLoading(true);
    setErrorMessage(null);
    try {
      const items = await apiClient.listProducts({ limit: 100 });
      setProducts(items);
    } catch (error) {
      if (error instanceof ApiError) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage("No pudimos cargar tu neceser. Intentá nuevamente.");
      }
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadProducts();
  }, [loadProducts]);

  const { expiredCount, soonCount, attentionCount } = useMemo(() => {
    let expired = 0;
    let soon = 0;
    for (const product of products) {
      const state = getExpirationState(product.expires_at);
      if (state === "expired") {
        expired += 1;
      } else if (state === "soon") {
        soon += 1;
      }
    }
    return {
      expiredCount: expired,
      soonCount: soon,
      attentionCount: expired + soon,
    };
  }, [products]);

  const attentionSubtitle = useMemo(() => {
    const parts: string[] = [];
    if (expiredCount > 0) {
      parts.push(expiredCount === 1 ? "1 vencido" : `${expiredCount} vencidos`);
    }
    if (soonCount > 0) {
      parts.push(
        soonCount === 1
          ? "1 vence en los próximos 30 días"
          : `${soonCount} vencen en los próximos 30 días`,
      );
    }
    return parts.join(" · ");
  }, [expiredCount, soonCount]);

  const filteredProducts = useMemo(() => {
    const normalizedQuery = searchQuery.trim().toLowerCase();

    const matches = products.filter((product) => {
      if (onlyAttention) {
        const state = getExpirationState(product.expires_at);
        if (state !== "expired" && state !== "soon") {
          return false;
        }
      }
      if (statusFilter !== "all" && product.status !== statusFilter) {
        return false;
      }
      if (categoryFilter !== "all" && product.category !== categoryFilter) {
        return false;
      }
      if (normalizedQuery) {
        const haystack = [product.name, product.brand, product.shade ?? "", product.finish ?? ""]
          .join(" ")
          .toLowerCase();
        if (!haystack.includes(normalizedQuery)) {
          return false;
        }
      }
      return true;
    });

    if (onlyAttention) {
      return [...matches].sort((a, b) => (a.expires_at ?? "").localeCompare(b.expires_at ?? ""));
    }
    return matches;
  }, [products, onlyAttention, statusFilter, categoryFilter, searchQuery]);

  const hasActiveFilters =
    onlyAttention ||
    statusFilter !== "all" ||
    categoryFilter !== "all" ||
    searchQuery.trim().length > 0;

  const toggleAttentionMode = () => {
    const next = !onlyAttention;
    setOnlyAttention(next);
    if (next) {
      setSearchParams({ expiring: "true" }, { replace: true });
    } else {
      setSearchParams({}, { replace: true });
    }
  };

  const clearAllFilters = () => {
    setStatusFilter("all");
    setCategoryFilter("all");
    setSearchQuery("");
    setOnlyAttention(false);
    setSearchParams({}, { replace: true });
  };

  const totalLabel =
    products.length === 1 ? "1 producto" : `${products.length} productos`;

  return (
    <section className="lux-inventory-page" aria-label="Mi Neceser">
      <header className="lux-inventory-header">
        <div className="lux-screen-header">
          <p className="lux-screen-eyebrow">MI NECESER</p>
          <h2 className="lux-screen-title">Tu colección</h2>
        </div>
        <span className="lux-count-pill">{isLoading ? "..." : totalLabel}</span>
      </header>

      {isLoading ? (
        <div className="lux-state-card" role="status" aria-live="polite">
          <p className="lux-feature-desc">Cargando tu neceser...</p>
        </div>
      ) : errorMessage ? (
        <div className="lux-state-card" role="alert">
          <p className="lux-alert-error">{errorMessage}</p>
          <button type="button" className="lux-btn-secondary" onClick={() => void loadProducts()}>
            Reintentar
          </button>
        </div>
      ) : products.length === 0 ? (
        /* Frame 03 · Mi Neceser (Estado vacío) */
        <div className="lux-empty-wrapper">
          <div className="lux-prism-edge">
            <div className="lux-empty-card">
              <img
                src="/lux-mark.svg"
                alt="Isotipo de Lux"
                width={210}
                height={61}
                className="lux-brand-mark"
              />
              <h3 className="lux-empty-title">
                Tu neceser está listo
                <br />
                para brillar
              </h3>
              <p className="lux-empty-copy">
                Agregá tus primeros productos de maquillaje para llevar el control de tus tonos,
                fechas PAO y vencimientos.
              </p>
              <button
                type="button"
                className="lux-btn-primary"
                onClick={() => navigate("/products/new")}
              >
                Agregar primer producto
              </button>
            </div>
          </div>
        </div>
      ) : (
        /* Frame 02 · Mi Neceser (Listado) */
        <>
          {attentionCount > 0 && (
            <div className="lux-alert-edge">
              <button
                type="button"
                className={`lux-alert-banner${onlyAttention ? " lux-alert-banner--active" : ""}`}
                onClick={toggleAttentionMode}
                aria-pressed={onlyAttention}
              >
                <span className="lux-alert-icon" aria-hidden="true">
                  <img src="/icon-clock-alert.svg" alt="" width={18} height={18} />
                </span>
                <span className="lux-alert-copy">
                  <span className="lux-feature-title">
                    {attentionCount === 1
                      ? "1 producto requiere atención"
                      : `${attentionCount} productos requieren atención`}
                  </span>
                  <span className="lux-feature-desc">
                    {onlyAttention
                      ? "Mostrando solo estos · Tocá para ver todo"
                      : attentionSubtitle}
                  </span>
                </span>
                <img
                  src="/icon-chevron-right.svg"
                  alt=""
                  width={16}
                  height={16}
                  aria-hidden="true"
                />
              </button>
            </div>
          )}

          <div className="lux-search-wrap">
            <input
              type="search"
              className="lux-input"
              placeholder="Buscar por nombre, marca o tono..."
              aria-label="Buscar productos"
              value={searchQuery}
              onChange={(event) => setSearchQuery(event.target.value)}
            />
            {searchQuery && (
              <button
                type="button"
                className="lux-search-clear"
                onClick={() => setSearchQuery("")}
                aria-label="Limpiar búsqueda"
              >
                ×
              </button>
            )}
          </div>

          <div className="lux-filters-group">
            <div className="lux-chip-row" role="group" aria-label="Filtrar por estado">
              {STATUS_FILTERS.map((option) => (
                <button
                  key={option.value}
                  type="button"
                  className={`lux-chip${statusFilter === option.value ? " lux-chip--active" : ""}`}
                  onClick={() => setStatusFilter(option.value)}
                  aria-pressed={statusFilter === option.value}
                >
                  {option.label}
                </button>
              ))}
            </div>

            <div className="lux-chip-row" role="group" aria-label="Filtrar por categoría">
              <button
                type="button"
                className={`lux-chip${categoryFilter === "all" ? " lux-chip--active" : ""}`}
                onClick={() => setCategoryFilter("all")}
                aria-pressed={categoryFilter === "all"}
              >
                Todas
              </button>
              {CATEGORY_FILTER_ORDER.map((category) => (
                <button
                  key={category}
                  type="button"
                  className={`lux-chip${categoryFilter === category ? " lux-chip--active" : ""}`}
                  onClick={() => setCategoryFilter(category)}
                  aria-pressed={categoryFilter === category}
                >
                  {CATEGORY_LABELS[category]}
                </button>
              ))}
            </div>
          </div>

          {filteredProducts.length === 0 ? (
            <div className="lux-state-card">
              <p className="lux-feature-title">Sin coincidencias</p>
              <p className="lux-feature-desc">
                No encontramos productos con los filtros aplicados.
              </p>
              {hasActiveFilters && (
                <button type="button" className="lux-btn-secondary" onClick={clearAllFilters}>
                  Limpiar filtros
                </button>
              )}
            </div>
          ) : (
            <div className="lux-product-list">
              {filteredProducts.map((product) => {
                const expState = getExpirationState(product.expires_at);
                const subtitleParts = [product.brand, product.shade ?? product.finish].filter(
                  Boolean,
                );
                return (
                  <button
                    key={product.id}
                    type="button"
                    className={`lux-product-card${expState === "expired" ? " lux-product-card--urgent" : ""}`}
                    onClick={() => navigate(`/products/${product.id}`)}
                  >
                    <span className="lux-product-thumb">
                      {product.photo_url ? (
                        <img
                          src={product.photo_url}
                          alt={product.name}
                          className="lux-product-thumb__photo"
                          loading="lazy"
                        />
                      ) : (
                        <img
                          src={getPlaceholderForCategory(product.category)}
                          alt=""
                          width={78}
                          height={78}
                          aria-hidden="true"
                        />
                      )}
                    </span>

                    <span className="lux-product-info">
                      <span className="lux-product-eyebrow">
                        {CATEGORY_LABELS[product.category]} · {STATUS_LABELS[product.status]}
                      </span>
                      <span className="lux-product-name">{product.name}</span>
                      <span className="lux-product-meta">{subtitleParts.join(" · ")}</span>
                      <span className="lux-product-badge-row">
                        <ExpirationBadge product={product} />
                      </span>
                    </span>
                  </button>
                );
              })}
            </div>
          )}

          <button
            type="button"
            className="lux-fab"
            onClick={() => navigate("/products/new")}
            aria-label="Agregar producto"
          >
            <img src="/icon-plus.svg" alt="" width={24} height={24} aria-hidden="true" />
          </button>
        </>
      )}
    </section>
  );
}
