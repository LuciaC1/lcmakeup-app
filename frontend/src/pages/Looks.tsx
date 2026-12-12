import { useNavigate } from "react-router";

export function LooksPage() {
  const navigate = useNavigate();

  return (
    <section className="lux-inventory-page" aria-label="Looks guardados">
      <header className="lux-screen-header">
        <p className="lux-screen-eyebrow">PRÓXIMAMENTE</p>
        <h2 className="lux-screen-title">Looks</h2>
      </header>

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
              Tus looks guardados
              <br />
              llegan pronto
            </h3>
            <p className="lux-empty-copy">
              En la próxima etapa vas a poder guardar combos por ocasión con fotos y los productos
              de tu neceser que usaste en cada look.
            </p>
            <button
              type="button"
              className="lux-btn-primary"
              onClick={() => navigate("/inventory")}
            >
              Volver a Mi Neceser
            </button>
          </div>
        </div>
      </div>
    </section>
  );
}
