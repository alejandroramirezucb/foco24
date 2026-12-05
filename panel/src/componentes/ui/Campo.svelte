<script>
  let { etiqueta, id, enLinea = false, children } = $props();
</script>

<div class={["campo", { "en-linea": enLinea }]}>
  <span class="etiqueta" {id}>{etiqueta}</span>
  {@render children()}
</div>

<style>
  .campo { position: relative; display: grid; gap: 6px; min-width: 0; }
  .etiqueta { font-size: 12px; font-weight: 600; color: var(--tenue); }
  .en-linea { grid-auto-flow: column; align-items: center; gap: 8px; }
  .en-linea .etiqueta { font-size: 13px; }
  @media (max-width: 600px) {
    .en-linea .etiqueta { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
  }
</style>
