import { useEffect, useMemo, useRef, useState, type ChangeEvent, type FormEvent } from "react";
import { useNavigate, useParams } from "react-router";
import { ApiError, apiClient } from "../api/client";
import {
  CATEGORY_LABELS,
  STATUS_LABELS,
  addMonthsToIsoDate,
  formatDateShort,
  getExpirationLabel,
  getExpirationState,
  validatePhotoFile,
} from "../components/ExpirationBadge";
import {
  PRODUCT_CATEGORIES,
  PRODUCT_STATUSES,
  type ProductCategory,
  type ProductCreate,
  type ProductStatus,
  type ProductUpdate,
} from "../types/models";

const PAO_PRESETS = [6, 12, 18, 24] as const;

export function ProductFormPage() {
  const { productId } = useParams<{ productId?: string }>();
  const isEditing = Boolean(productId);
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const [isLoadingInitial, setIsLoadingInitial] = useState(isEditing);
  const [name, setName] = useState("");
  const [brand, setBrand] = useState("");
  const [category, setCategory] = useState<ProductCategory>("base");
  const [shade, setShade] = useState("");
  const [finish, setFinish] = useState("");
  const [status, setStatus] = useState<ProductStatus>("en_uso");
  const [purchasedAt, setPurchasedAt] = useState("");
  const [openedAt, setOpenedAt] = useState("");
  const [paoMonths, setPaoMonths] = useState<string>("");
  const [notes, setNotes] = useState("");

  const [existingPhotoUrl, setExistingPhotoUrl] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);

  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Cargar datos del producto al editar
  useEffect(() => {
    if (!productId) {
      return;
    }

    let isMounted = true;
    setIsLoadingInitial(true);
    setErrorMessage(null);

    apiClient
      .getProduct(productId)
      .then((product) => {
        if (!isMounted) {
          return;
        }
        setName(product.name);
        setBrand(product.brand);
        setCategory(product.category);
        setShade(product.shade ?? "");
        setFinish(product.finish ?? "");
        setStatus(product.status);
        setPurchasedAt(product.purchased_at ?? "");
        setOpenedAt(product.opened_at ?? "");
        setPaoMonths(product.pao_months !== null ? String(product.pao_months) : "");
        setNotes(product.notes ?? "");
        setExistingPhotoUrl(product.photo_url);
      })
      .catch((error) => {
        if (!isMounted) {
          return;
        }
        setErrorMessage(
          error instanceof ApiError ? error.message : "No pudimos cargar el producto para editar.",
        );
      })
      .finally(() => {
        if (isMounted) {
          setIsLoadingInitial(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, [productId]);

  // Limpiar Object URL de preview local al cambiar archivo o desmontar
  useEffect(() => {
    if (!selectedFile) {
      setPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(selectedFile);
    setPreviewUrl(url);
    return () => {
      URL.revokeObjectURL(url);
    };
  }, [selectedFile]);

  const parsedPao = useMemo<number | null>(() => {
    const trimmed = paoMonths.trim();
    if (!trimmed) {
      return null;
    }
    const numeric = Number(trimmed);
    if (!Number.isInteger(numeric) || numeric < 0) {
      return null;
    }
    return numeric;
  }, [paoMonths]);

  const calculatedExpiry = useMemo(() => {
    if (!openedAt || parsedPao === null) {
      return null;
    }
    const iso = addMonthsToIsoDate(openedAt, parsedPao);
    if (!iso) {
      return null;
    }
    const state = getExpirationState(iso);
    return {
      iso,
      state,
      formatted: formatDateShort(iso),
      label: getExpirationLabel(state),
    };
  }, [openedAt, parsedPao]);

  const handleStatusChange = (nextStatus: ProductStatus) => {
    setStatus(nextStatus);
    // Un producto sin abrir no puede tener fecha de apertura
    if (nextStatus === "sin_abrir") {
      setOpenedAt("");
    }
  };

  const handleOpenedAtChange = (value: string) => {
    setOpenedAt(value);
    if (value && status === "sin_abrir") {
      setStatus("en_uso");
    }
  };

  const handlePaoChipClick = (months: number) => {
    if (parsedPao === months) {
      setPaoMonths("");
    } else {
      setPaoMonths(String(months));
    }
  };

  const handleFileChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) {
      return;
    }
    const validationError = validatePhotoFile(file);
    if (validationError) {
      setErrorMessage(validationError);
      return;
    }
    setErrorMessage(null);
    setSelectedFile(file);
  };

  const validateForm = (): string | null => {
    if (!name.trim()) {
      return "Ingresá el nombre del producto.";
    }
    if (!brand.trim()) {
      return "Ingresá la marca del producto.";
    }
    if (paoMonths.trim() && parsedPao === null) {
      return "El PAO debe ser un número entero de meses mayor o igual a 0.";
    }
    if (openedAt && status === "sin_abrir") {
      return "Un producto con fecha de apertura no puede tener estado «Sin abrir».";
    }
    return null;
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setErrorMessage(null);

    const validationError = validateForm();
    if (validationError) {
      setErrorMessage(validationError);
      return;
    }

    setIsSubmitting(true);
    try {
      let savedProductId: string;

      if (isEditing && productId) {
        const updatePayload: ProductUpdate = {
          name: name.trim(),
          brand: brand.trim(),
          category,
          shade: shade.trim() || null,
          finish: finish.trim() || null,
          purchased_at: purchasedAt || null,
          opened_at: status === "sin_abrir" ? null : openedAt || null,
          pao_months: parsedPao,
          status,
          notes: notes.trim() || null,
        };
        const updated = await apiClient.updateProduct(productId, updatePayload);
        savedProductId = updated.id;
      } else {
        const createPayload: ProductCreate = {
          name: name.trim(),
          brand: brand.trim(),
          category,
          shade: shade.trim() || null,
          finish: finish.trim() || null,
          purchased_at: purchasedAt || null,
          opened_at: status === "sin_abrir" ? null : openedAt || null,
          pao_months: parsedPao,
          status,
          notes: notes.trim() || null,
        };
        const created = await apiClient.createProduct(createPayload);
        savedProductId = created.id;
      }

      if (selectedFile) {
        try {
          await apiClient.uploadProductPhoto(savedProductId, selectedFile);
        } catch (photoError) {
          // El producto ya quedó guardado; navegar al detalle donde se puede reintentar la foto
          const msg =
            photoError instanceof ApiError
              ? photoError.message
              : "El producto se guardó, pero falló la subida de la foto.";
          setErrorMessage(msg);
          navigate(`/products/${savedProductId}`, { replace: true });
          return;
        }
      }

      navigate(`/products/${savedProductId}`, { replace: true });
    } catch (error) {
      if (error instanceof ApiError) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage("No pudimos guardar el producto. Intentá nuevamente.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleCancel = () => {
    if (isEditing && productId) {
      navigate(`/products/${productId}`);
    } else {
      navigate("/inventory");
    }
  };

  const shownPhotoUrl = previewUrl ?? existingPhotoUrl;

  return (
    <div className="lux-subpage-shell">
      <form
        id="lux-product-form"
        className="lux-form-page"
        onSubmit={(event) => void handleSubmit(event)}
        noValidate
      >
        <header className="lux-modal-header">
          <button
            type="button"
            className="lux-header-action lux-header-action--muted"
            onClick={handleCancel}
            disabled={isSubmitting}
          >
            Cancelar
          </button>
          <h1 className="lux-top-bar__title">
            {isEditing ? "Editar producto" : "Nuevo producto"}
          </h1>
          <button
            type="submit"
            className="lux-header-action lux-header-action--primary"
            disabled={isSubmitting || isLoadingInitial}
          >
            {isSubmitting ? "..." : "Guardar"}
          </button>
        </header>

        <main className="lux-form-body">
          {isLoadingInitial ? (
            <div className="lux-state-card" role="status">
              <p className="lux-feature-desc">Cargando datos del producto...</p>
            </div>
          ) : (
            <>
              <input
                ref={fileInputRef}
                type="file"
                accept="image/jpeg,image/png,image/webp"
                className="lux-sr-only"
                onChange={handleFileChange}
              />

              <div className="lux-dropzone-row">
                <button
                  type="button"
                  className="lux-photo-dropzone"
                  onClick={() => fileInputRef.current?.click()}
                  disabled={isSubmitting}
                >
                  <span className="lux-dropzone-icon" aria-hidden="true">
                    {shownPhotoUrl ? (
                      <img
                        src={shownPhotoUrl}
                        alt=""
                        className="lux-dropzone-preview"
                      />
                    ) : (
                      <img src="/icon-camera-md.svg" alt="" width={20} height={20} />
                    )}
                  </span>
                  <span className="lux-dropzone-copy">
                    <span className="lux-feature-title">
                      {selectedFile
                        ? selectedFile.name
                        : existingPhotoUrl
                          ? "Cambiar foto del producto"
                          : "Subir foto del producto"}
                    </span>
                    <span className="lux-feature-desc">JPG, PNG o WEBP · Máx. 5 MB</span>
                  </span>
                </button>
                {selectedFile && (
                  <button
                    type="button"
                    className="lux-link-subtle"
                    onClick={() => setSelectedFile(null)}
                  >
                    Quitar foto seleccionada
                  </button>
                )}
              </div>

              {errorMessage && (
                <p className="lux-alert-error" role="alert">
                  {errorMessage}
                </p>
              )}

              <section className="lux-form-section">
                <p className="lux-screen-eyebrow">DATOS PRINCIPALES</p>

                <div className="lux-field">
                  <label htmlFor="prod-name" className="lux-field__label">
                    Nombre *
                  </label>
                  <div className="lux-field-box">
                    <input
                      id="prod-name"
                      type="text"
                      className="lux-input"
                      placeholder="Ej. Soft Pinch Liquid Blush"
                      maxLength={200}
                      value={name}
                      onChange={(event) => setName(event.target.value)}
                      disabled={isSubmitting}
                      required
                    />
                  </div>
                </div>

                <div className="lux-field-row-2">
                  <div className="lux-field">
                    <label htmlFor="prod-brand" className="lux-field__label">
                      Marca *
                    </label>
                    <div className="lux-field-box">
                      <input
                        id="prod-brand"
                        type="text"
                        className="lux-input"
                        placeholder="Ej. Rare Beauty"
                        maxLength={150}
                        value={brand}
                        onChange={(event) => setBrand(event.target.value)}
                        disabled={isSubmitting}
                        required
                      />
                    </div>
                  </div>

                  <div className="lux-field">
                    <label htmlFor="prod-category" className="lux-field__label">
                      Categoría *
                    </label>
                    <div className="lux-field-box lux-select-box">
                      <select
                        id="prod-category"
                        className="lux-select"
                        value={category}
                        onChange={(event) => setCategory(event.target.value as ProductCategory)}
                        disabled={isSubmitting}
                      >
                        {PRODUCT_CATEGORIES.map((cat) => (
                          <option key={cat} value={cat}>
                            {CATEGORY_LABELS[cat]}
                          </option>
                        ))}
                      </select>
                      <img
                        src="/icon-chevron-down.svg"
                        alt=""
                        width={16}
                        height={16}
                        className="lux-select-chevron"
                        aria-hidden="true"
                      />
                    </div>
                  </div>
                </div>

                <div className="lux-field-row-2">
                  <div className="lux-field">
                    <label htmlFor="prod-shade" className="lux-field__label">
                      Tono
                    </label>
                    <div className="lux-field-box">
                      <input
                        id="prod-shade"
                        type="text"
                        className="lux-input"
                        placeholder="Ej. Joy"
                        maxLength={120}
                        value={shade}
                        onChange={(event) => setShade(event.target.value)}
                        disabled={isSubmitting}
                      />
                    </div>
                  </div>

                  <div className="lux-field">
                    <label htmlFor="prod-finish" className="lux-field__label">
                      Acabado
                    </label>
                    <div className="lux-field-box">
                      <input
                        id="prod-finish"
                        type="text"
                        className="lux-input"
                        placeholder="Ej. Luminoso"
                        maxLength={80}
                        value={finish}
                        onChange={(event) => setFinish(event.target.value)}
                        disabled={isSubmitting}
                      />
                    </div>
                  </div>
                </div>
              </section>

              <section className="lux-form-section">
                <p className="lux-screen-eyebrow">USO Y VENCIMIENTO (PAO)</p>

                <div
                  className="lux-segmented lux-segmented--3"
                  role="radiogroup"
                  aria-label="Estado del producto"
                >
                  {PRODUCT_STATUSES.map((opt) => (
                    <button
                      key={opt}
                      type="button"
                      role="radio"
                      aria-checked={status === opt}
                      className={`lux-segmented__btn lux-segmented__btn--sm${
                        status === opt ? " lux-segmented__btn--active" : ""
                      }`}
                      onClick={() => handleStatusChange(opt)}
                      disabled={isSubmitting}
                    >
                      {STATUS_LABELS[opt]}
                    </button>
                  ))}
                </div>

                <div className="lux-field-row-2">
                  <div className="lux-field">
                    <label htmlFor="prod-purchased" className="lux-field__label">
                      Compra
                    </label>
                    <div className="lux-field-box">
                      <input
                        id="prod-purchased"
                        type="date"
                        className="lux-input"
                        value={purchasedAt}
                        onChange={(event) => setPurchasedAt(event.target.value)}
                        disabled={isSubmitting}
                      />
                    </div>
                  </div>

                  <div className="lux-field">
                    <label htmlFor="prod-opened" className="lux-field__label">
                      Apertura
                    </label>
                    <div
                      className={`lux-field-box${status === "sin_abrir" ? " lux-field-box--disabled" : ""}`}
                    >
                      <input
                        id="prod-opened"
                        type="date"
                        className="lux-input"
                        value={openedAt}
                        onChange={(event) => handleOpenedAtChange(event.target.value)}
                        disabled={isSubmitting || status === "sin_abrir"}
                      />
                    </div>
                  </div>
                </div>

                <div className="lux-pao-row">
                  <span className="lux-field__label">PAO:</span>
                  {PAO_PRESETS.map((months) => (
                    <button
                      key={months}
                      type="button"
                      className={`lux-chip${parsedPao === months ? " lux-chip--active" : ""}`}
                      onClick={() => handlePaoChipClick(months)}
                      aria-pressed={parsedPao === months}
                      disabled={isSubmitting}
                    >
                      {months}M
                    </button>
                  ))}
                  <input
                    type="number"
                    min={0}
                    max={120}
                    inputMode="numeric"
                    aria-label="Meses PAO personalizado"
                    placeholder="Meses"
                    className="lux-pao-custom-input"
                    value={paoMonths}
                    onChange={(event) => setPaoMonths(event.target.value)}
                    disabled={isSubmitting}
                  />
                </div>

                {calculatedExpiry && (
                  <div
                    className={`lux-expiry-preview lux-expiry-preview--${calculatedExpiry.state}`}
                    role="status"
                  >
                    <img
                      src={
                        calculatedExpiry.state === "expired"
                          ? "/icon-expired.svg"
                          : calculatedExpiry.state === "urgent" ||
                              calculatedExpiry.state === "soon"
                            ? "/icon-warn.svg"
                            : "/icon-valid.svg"
                      }
                      alt=""
                      width={16}
                      height={16}
                      aria-hidden="true"
                    />
                    <span>
                      Vence el {calculatedExpiry.formatted} · {calculatedExpiry.label}
                    </span>
                  </div>
                )}
              </section>

              <div className="lux-field">
                <label htmlFor="prod-notes" className="lux-field__label">
                  Notas
                </label>
                <div className="lux-field-box lux-textarea-box">
                  <textarea
                    id="prod-notes"
                    rows={2}
                    className="lux-textarea"
                    placeholder="Aplicar 1 gota y difuminar con brocha..."
                    value={notes}
                    onChange={(event) => setNotes(event.target.value)}
                    disabled={isSubmitting}
                  />
                </div>
              </div>
            </>
          )}
        </main>

        <footer className="lux-bottom-cta-bar">
          <button
            type="submit"
            className="lux-btn-primary"
            disabled={isSubmitting || isLoadingInitial}
          >
            {isSubmitting
              ? "Guardando..."
              : isEditing
                ? "Guardar cambios"
                : "Guardar producto"}
          </button>
        </footer>
      </form>
    </div>
  );
}
