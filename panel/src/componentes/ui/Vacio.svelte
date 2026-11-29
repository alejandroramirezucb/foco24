<script>
  let { children } = $props();
</script>

<p class="vacio">{@render children()}</p>

<style>
  .vacio { padding: 12px 0; max-width: 40ch; color: var(--tenue); }
</style>
