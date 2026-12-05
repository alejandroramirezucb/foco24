<script>
  let { titulo, nota = "", alerta = false, area, llenar = false, children } = $props();

  const id = $props.id();
</script>

<section class={["modulo", { alerta, llenar }]} style:grid-area={area} aria-labelledby={id}>
  <header class="cabeza">
    <h3 {id}>
      {#if alerta}<span class="punto" aria-hidden="true"></span>{/if}
      {titulo}{#if alerta}<span class="solo-lector">, con alertas</span>{/if}
    </h3>
    {#if nota}<p class="nota">{nota}</p>{/if}
  </header>
  {@render children()}
</section>

<style>
  .modulo {
    min-width: 0;
    padding: 14px 18px 18px;
    border: 1px solid var(--contorno);
    border-radius: var(--radio);
    background: var(--material);
    -webkit-backdrop-filter: var(--desenfoque);
    backdrop-filter: var(--desenfoque);
    box-shadow: var(--relieve);
  }
  .llenar { display: flex; flex-direction: column; contain: size; contain-intrinsic-height: 240px; }
  .cabeza {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 4px 12px;
    margin-bottom: 14px;
  }
  h3 {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.01em;
    color: var(--tenue);
    transition: color 200ms ease;
  }
  .alerta h3 { color: var(--alerta); }
  .punto {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--alerta);
    box-shadow: 0 0 0 3px var(--alerta-suave);
  }
  .nota { font-size: 12px; color: var(--tenue); }
  @media (max-width: 900px) {
    .llenar { contain: none; }
  }
  .solo-lector { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
</style>
