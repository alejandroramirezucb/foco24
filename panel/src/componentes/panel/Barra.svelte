<script>
  import Estado from "./Estado.svelte";
  import Datos from "./Datos.svelte";
  import Tema from "./Tema.svelte";
</script>

<header class="barra">
  <h1 class="marca">Foco24</h1>
  <div class="acciones">
    <Datos />
    <Estado />
    <Tema />
  </div>
</header>

<style>
  .barra {
    position: sticky;
    top: 0;
    z-index: 30;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    min-height: 56px;
    padding: 0 max(24px, (100% - 1680px) / 2 + 24px);
    border-bottom: 1px solid var(--contorno);
    background: var(--vidrio);
    -webkit-backdrop-filter: var(--desenfoque);
    backdrop-filter: var(--desenfoque);
  }
  .acciones { display: flex; gap: 8px; }
  .marca { font-size: 20px; font-weight: 800; letter-spacing: -0.02em; }

  @media (max-width: 900px) {
    .barra { position: static; padding: 0 16px; }
  }

  @media (max-width: 420px) {
    .acciones, .acciones :global(.datos) { gap: 6px; }
    .marca { font-size: 18px; }
  }
</style>
