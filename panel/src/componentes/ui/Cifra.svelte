<script>
  let { tenue = false, fuerte = false, children } = $props();
</script>

<span class={["cifra", { tenue, fuerte }]}>{@render children()}</span>

<style>
  .cifra { font-family: var(--cifras); font-variant-numeric: tabular-nums; }
  .tenue { color: var(--tenue); }
  .fuerte { font-weight: 600; }
</style>
