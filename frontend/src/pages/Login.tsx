import { useEffect, useState, type FormEvent } from "react";
import { useLocation, useNavigate } from "react-router";
import { ApiError } from "../api/client";
import { useAuth } from "../hooks/useAuth";

type AuthMode = "login" | "register";
type AuthStep = "welcome" | "auth";

const WELCOME_DISMISSED_KEY = "lux_welcome_dismissed";
const BCRYPT_MAX_BYTES = 72;
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

interface BeforeInstallPromptEvent extends Event {
  prompt: () => Promise<void>;
  userChoice: Promise<{ outcome: "accepted" | "dismissed"; platform: string }>;
}

interface LocationState {
  from?: string;
}

function getUtf8ByteLength(value: string): number {
  return new TextEncoder().encode(value).length;
}

function isRunningStandalone(): boolean {
  if (typeof window === "undefined") {
    return false;
  }
  const nav = window.navigator as Navigator & { standalone?: boolean };
  return (
    window.matchMedia("(display-mode: standalone)").matches || Boolean(nav.standalone)
  );
}

function shouldShowWelcomeInitially(): boolean {
  if (isRunningStandalone()) {
    return false;
  }
  try {
    return window.localStorage.getItem(WELCOME_DISMISSED_KEY) !== "true";
  } catch {
    return true;
  }
}

function mapAuthError(error: unknown, mode: AuthMode): string {
  if (error instanceof ApiError) {
    if (error.status === 401) {
      return "Email o contraseña incorrectos.";
    }
    if (error.status === 409) {
      return "Ya existe una cuenta registrada con ese email.";
    }
    if (error.status === 422) {
      return error.message || "Revisá los datos ingresados.";
    }
    return error.message || "Ocurrió un error al procesar la solicitud.";
  }

  return mode === "login"
    ? "No pudimos conectarnos con el servidor. Intentá nuevamente."
    : "No pudimos crear tu cuenta en este momento. Intentá nuevamente.";
}

export function LoginPage() {
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const [step, setStep] = useState<AuthStep>(() =>
    shouldShowWelcomeInitially() ? "welcome" : "auth",
  );
  const [deferredPrompt, setDeferredPrompt] = useState<BeforeInstallPromptEvent | null>(null);
  const [installFeedback, setInstallFeedback] = useState<string | null>(null);

  const [mode, setMode] = useState<AuthMode>("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    const handleBeforeInstallPrompt = (event: Event) => {
      event.preventDefault();
      setDeferredPrompt(event as BeforeInstallPromptEvent);
    };

    window.addEventListener("beforeinstallprompt", handleBeforeInstallPrompt);
    return () => {
      window.removeEventListener("beforeinstallprompt", handleBeforeInstallPrompt);
    };
  }, []);

  const handleContinueInBrowser = () => {
    try {
      window.localStorage.setItem(WELCOME_DISMISSED_KEY, "true");
    } catch {
      // Ignorar si localStorage no está disponible
    }
    setStep("auth");
  };

  const handleInstallApp = async () => {
    setInstallFeedback(null);
    if (deferredPrompt) {
      await deferredPrompt.prompt();
      const choice = await deferredPrompt.userChoice;
      setDeferredPrompt(null);
      if (choice.outcome === "accepted") {
        handleContinueInBrowser();
      }
      return;
    }

    setInstallFeedback(
      "Usá el menú de tu navegador («Agregar a inicio» o «Instalar app») o continuá en el navegador.",
    );
  };

  const handleModeChange = (nextMode: AuthMode) => {
    setMode(nextMode);
    setErrorMessage(null);
    setConfirmPassword("");
  };

  const validateForm = (): string | null => {
    const normalizedEmail = email.trim();
    if (!normalizedEmail) {
      return "Ingresá tu email.";
    }
    if (!EMAIL_PATTERN.test(normalizedEmail)) {
      return "Ingresá un email válido.";
    }
    if (!password) {
      return "Ingresá tu contraseña.";
    }
    if (mode === "register" && password.length < 8) {
      return "La contraseña debe tener al menos 8 caracteres.";
    }
    if (getUtf8ByteLength(password) > BCRYPT_MAX_BYTES) {
      return "La contraseña no puede superar los 72 bytes.";
    }
    if (mode === "register" && password !== confirmPassword) {
      return "Las contraseñas no coinciden.";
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

    const payload = {
      email: email.trim().toLowerCase(),
      password,
    };

    setIsSubmitting(true);
    try {
      if (mode === "login") {
        await login(payload);
      } else {
        await register(payload);
      }

      const state = location.state as LocationState | null;
      const target = state?.from && state.from !== "/login" ? state.from : "/inventory";
      navigate(target, { replace: true });
    } catch (error) {
      setErrorMessage(mapAuthError(error, mode));
    } finally {
      setIsSubmitting(false);
    }
  };

  if (step === "welcome") {
    return (
      <main className="lux-auth-shell">
        <div className="lux-prism-edge">
          <section className="lux-hero-card lux-hero-card--welcome" aria-label="Bienvenida a Lux">
            <div className="lux-hero-top">
              <span className="lux-pill-tag">BIENVENIDA</span>
              <span className="lux-prism-badge" aria-hidden="true">
                <img src="/icon-prism-flare.svg" alt="" width={14} height={14} />
              </span>
            </div>

            <div className="lux-brand-block">
              <img
                src="/lux-mark.svg"
                alt="Isotipo de Lux"
                width={230}
                height={67}
                className="lux-brand-mark"
              />
              <h1 className="lux-display-title">Lux</h1>
              <p className="lux-editorial-subtitle">Tu neceser, bajo su mejor luz</p>
            </div>

            <div className="lux-divider" aria-hidden="true" />

            <ul className="lux-feature-list">
              <li className="lux-feature-item">
                <span className="lux-feature-icon" aria-hidden="true">
                  <img src="/icon-bag.svg" alt="" width={16} height={16} />
                </span>
                <div className="lux-feature-copy">
                  <p className="lux-feature-title">Tu inventario en orden</p>
                  <p className="lux-feature-desc">
                    Organizá categorías, tonos, acabados y fotos.
                  </p>
                </div>
              </li>
              <li className="lux-feature-item">
                <span className="lux-feature-icon" aria-hidden="true">
                  <img src="/icon-clock.svg" alt="" width={16} height={16} />
                </span>
                <div className="lux-feature-copy">
                  <p className="lux-feature-title">Vencimientos PAO automáticos</p>
                  <p className="lux-feature-desc">Enterate qué productos están por vencer.</p>
                </div>
              </li>
              <li className="lux-feature-item">
                <span className="lux-feature-icon" aria-hidden="true">
                  <img src="/icon-phone.svg" alt="" width={16} height={16} />
                </span>
                <div className="lux-feature-copy">
                  <p className="lux-feature-title">Siempre a mano en tu celular</p>
                  <p className="lux-feature-desc">Abrí Lux directo desde tu pantalla de inicio.</p>
                </div>
              </li>
            </ul>
          </section>
        </div>

        <section className="lux-welcome-actions" aria-label="Instalar aplicación">
          <div className="lux-install-card">
            <div className="lux-install-header">
              <span className="lux-install-icon" aria-hidden="true">
                <img src="/icon-download.svg" alt="" width={20} height={20} />
              </span>
              <div className="lux-install-copy">
                <p className="lux-install-eyebrow">INSTALÁ LUX EN TU CELULAR</p>
                <p className="lux-feature-title">Usala como app desde tu inicio</p>
                <p className="lux-feature-desc">Liviana, rápida y sin tiendas de apps.</p>
              </div>
            </div>

            <button type="button" className="lux-btn-primary" onClick={handleInstallApp}>
              Instalar aplicación
            </button>

            {installFeedback && (
              <p className="lux-install-feedback" role="status">
                {installFeedback}
              </p>
            )}

            <p className="lux-install-hint">
              En iPhone: tocá Compartir y «Agregar a inicio»
            </p>
          </div>

          <button
            type="button"
            className="lux-btn-secondary"
            onClick={handleContinueInBrowser}
          >
            Continuar en el navegador
          </button>
        </section>
      </main>
    );
  }

  return (
    <main className="lux-auth-shell lux-auth-shell--centered">
      <div className="lux-prism-edge">
        <section className="lux-hero-card" aria-label="Lux">
          <span
            className="lux-prism-badge lux-prism-badge--floating"
            aria-hidden="true"
          >
            <img src="/icon-prism-flare.svg" alt="" width={14} height={14} />
          </span>

          <div className="lux-eyebrow-row">
            <img src="/icon-sparkle.svg" alt="" width={13} height={13} aria-hidden="true" />
            <span>TU ESPACIO DE MAQUILLAJE</span>
          </div>

          <img
            src="/lux-mark.svg"
            alt="Isotipo de Lux"
            width={220}
            height={64}
            className="lux-brand-mark"
          />

          <h1 className="lux-display-title">Lux</h1>
          <p className="lux-editorial-subtitle">Tu neceser, bajo su mejor luz</p>
        </section>
      </div>

      <form className="lux-form-card" onSubmit={handleSubmit} noValidate>
        <div className="lux-segmented" role="tablist" aria-label="Modo de acceso">
          <button
            type="button"
            role="tab"
            aria-selected={mode === "login"}
            className={`lux-segmented__btn${mode === "login" ? " lux-segmented__btn--active" : ""}`}
            onClick={() => handleModeChange("login")}
          >
            Iniciar sesión
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={mode === "register"}
            className={`lux-segmented__btn${mode === "register" ? " lux-segmented__btn--active" : ""}`}
            onClick={() => handleModeChange("register")}
          >
            Crear cuenta
          </button>
        </div>

        <div className="lux-field">
          <label htmlFor="auth-email" className="lux-field__label">
            Email
          </label>
          <div className="lux-input-wrap">
            <input
              id="auth-email"
              type="email"
              inputMode="email"
              autoComplete="email"
              placeholder="lucia@ejemplo.com"
              className="lux-input"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              disabled={isSubmitting}
              required
            />
          </div>
        </div>

        <div className="lux-field">
          <label htmlFor="auth-password" className="lux-field__label">
            Contraseña
          </label>
          <div className="lux-input-wrap">
            <input
              id="auth-password"
              type={showPassword ? "text" : "password"}
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              placeholder="••••••••••••"
              className="lux-input"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              disabled={isSubmitting}
              required
            />
            <button
              type="button"
              className={`lux-eye-btn${showPassword ? " lux-eye-btn--active" : ""}`}
              onClick={() => setShowPassword((prev) => !prev)}
              aria-label={showPassword ? "Ocultar contraseña" : "Mostrar contraseña"}
              aria-pressed={showPassword}
            >
              <img src="/icon-eye.svg" alt="" width={18} height={18} />
            </button>
          </div>
          <p className="lux-field__hint">Mínimo 8 caracteres para crear cuenta</p>
        </div>

        {mode === "register" && (
          <div className="lux-field">
            <label htmlFor="auth-confirm-password" className="lux-field__label">
              Confirmar contraseña
            </label>
            <div className="lux-input-wrap">
              <input
                id="auth-confirm-password"
                type={showPassword ? "text" : "password"}
                autoComplete="new-password"
                placeholder="••••••••••••"
                className="lux-input"
                value={confirmPassword}
                onChange={(event) => setConfirmPassword(event.target.value)}
                disabled={isSubmitting}
                required
              />
            </div>
          </div>
        )}

        {errorMessage && (
          <p className="lux-alert-error" role="alert">
            {errorMessage}
          </p>
        )}

        <button type="submit" className="lux-btn-primary" disabled={isSubmitting}>
          {isSubmitting
            ? mode === "login"
              ? "Ingresando..."
              : "Creando cuenta..."
            : mode === "login"
              ? "Ingresá a Lux"
              : "Crear cuenta"}
        </button>
      </form>

      <footer className="lux-auth-footer">
        <p className="lux-auth-privacy">Tu neceser es privado y solo tuyo.</p>
        {!isRunningStandalone() && (
          <button
            type="button"
            className="lux-link-subtle"
            onClick={() => setStep("welcome")}
          >
            Instalar aplicación en tu celular
          </button>
        )}
      </footer>
    </main>
  );
}
