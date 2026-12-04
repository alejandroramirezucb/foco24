<script>
  let { variante = "secundario", href, ancho = false, children, ...resto } = $props();

  let clase = $derived(["boton", variante, { ancho }]);
</script>

{#if href}
  <a class={clase} {href} {...resto}>{@render children()}</a>
{:else}
  <button type="button" class={clase} {...resto}>{@render children()}</button>
{/if}

<style>
  .boton {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    min-height: 36px;
    padding: 0 14px;
    border: 1px solid var(--control-borde);
    border-radius: var(--radio-control);
    background: var(--control);
    font-size: 14px;
    font-weight: 600;
    color: var(--tinta);
    text-decoration: none;
    white-space: nowrap;
    cursor: pointer;
    transition: background-color 150ms ease, transform 140ms var(--salida), opacity 150ms ease;
  }
  .boton:active { transform: scale(0.97); }
  .boton:disabled { opacity: 0.4; cursor: default; transform: none; }
  .primario { border-color: transparent; background: var(--tinta); color: var(--sobre-tinta); }
  .ancho { width: 100%; }

  @media (pointer: coarse) { .boton { min-height: 44px; } }

  @media (hover: hover) and (pointer: fine) {
    .secundario:hover:not(:disabled) { background: var(--control-fuerte); }
    .primario:hover { opacity: 0.88; }
  }
</style>
