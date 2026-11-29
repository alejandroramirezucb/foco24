<script>
  let { etiqueta, id, children } = $props();
</script>

<div class="campo">
  <span class="etiqueta" {id}>{etiqueta}</span>
  {@render children()}
</div>

<style>
  .campo { position: relative; display: grid; gap: 6px; min-width: 0; }
  .etiqueta { font-size: 12px; font-weight: 600; color: var(--tenue); }
</style>
