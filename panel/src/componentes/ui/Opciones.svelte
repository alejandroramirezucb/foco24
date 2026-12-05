<script>
  let { leyenda, opciones, valor, alElegir } = $props();

  const id = $props.id();
</script>

<fieldset class="opciones">
  <legend>{leyenda}</legend>
  {#each opciones as opcion (opcion.valor)}
    <label class="opcion">
      <input type="radio" name="{id}-opcion" value={opcion.valor} checked={valor === opcion.valor}
             aria-labelledby="{id}-{opcion.valor}" aria-describedby="{id}-{opcion.valor}-detalle"
             onchange={() => alElegir(opcion.valor)} />
      <span class="nombre" id="{id}-{opcion.valor}">{opcion.texto}</span>
      <span class="detalle" id="{id}-{opcion.valor}-detalle">{opcion.detalle}</span>
    </label>
  {/each}
</fieldset>

<style>
  .opciones { display: grid; gap: 8px; margin: 0; padding: 0; border: 0; }
  legend { margin-bottom: 8px; font-size: 13px; font-weight: 600; color: var(--tenue); }
  .opcion {
    display: grid;
    grid-template-columns: auto 1fr;
    gap: 2px 10px;
    padding: 10px 12px;
    border: 1px solid var(--contorno);
    border-radius: var(--radio-control);
    background: var(--material);
    cursor: pointer;
    transition: border-color 150ms ease, background-color 150ms ease;
  }
  .opcion:has(input:checked) { border-color: var(--foco); background: var(--relleno); }
  .opcion:has(input:focus-visible) { outline: 2px solid var(--foco); outline-offset: 2px; }
  input { grid-row: span 2; align-self: start; margin: 4px 0 0; accent-color: var(--foco); }
  .nombre { font-weight: 650; }
  .detalle { font-size: 13px; line-height: 1.45; color: var(--tenue); }
  @media (hover: hover) and (pointer: fine) {
    .opcion:not(:has(input:checked)):hover { border-color: var(--control-borde); }
  }
</style>
