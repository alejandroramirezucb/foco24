<script>
  let { children } = $props();
</script>

<code>{@render children()}</code>

<style>
  code { font-family: var(--cifras); color: var(--tinta); }
</style>
