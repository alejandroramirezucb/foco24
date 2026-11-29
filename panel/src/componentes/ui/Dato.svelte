<script>
  let { etiqueta, disposicion = "apilado", separado = false, children } = $props();
</script>

<div class={["dato", disposicion, { separado }]}>
  <dt>{etiqueta}</dt>
  <dd>{@render children()}</dd>
</div>

<style>
  .dato { min-width: 0; }
  .apilado { display: flex; flex-direction: column; }
  .apilado dt { font-size: 11px; color: var(--tenue); }
  .apilado dd { font-size: 14px; font-weight: 600; }
  .en-linea { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; font-size: 14px; }
  .en-linea dt { color: var(--tenue); }
  .en-linea dd { font-weight: 600; text-align: right; }
  dd { margin: 0; overflow-wrap: anywhere; }
  .separado { padding-left: 14px; border-left: 1px solid var(--separador); }

  @media (max-width: 900px) {
    .separado { padding-left: 0; border-left: 0; }
  }
</style>
