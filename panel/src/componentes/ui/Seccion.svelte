<script>
  let { titulo, area } = $props();
</script>

<h2 class="seccion" style:grid-area={area}>{titulo}</h2>

<style>
  .seccion {
    margin-top: 20px;
    padding-inline: 4px;
    font-size: 17px;
    font-weight: 750;
    letter-spacing: -0.01em;
    color: var(--tinta);
  }
</style>
