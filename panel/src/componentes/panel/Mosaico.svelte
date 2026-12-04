<script>
  let { children } = $props();
</script>

<main class="mosaico">{@render children()}</main>

<style>
  .mosaico {
    display: grid;
    grid-template-columns: repeat(12, minmax(0, 1fr));
    grid-template-areas:
      "filt filt filt filt filt filt filt filt filt filt filt filt"
      "mapa mapa mapa mapa mapa mapa prov prov prov prov prov prov"
      "mapa mapa mapa mapa mapa mapa pred pred pred pred pred pred"
      "sreg sreg sreg sreg sreg sreg sreg sreg sreg sreg sreg sreg"
      "graf graf graf graf hist hist hist hist hist hist hist hist"
      "ssis ssis ssis ssis ssis ssis ssis ssis ssis ssis ssis ssis"
      "sist sist sist sist sist sist fuen fuen fuen fuen fuen fuen"
      "dato dato dato dato dato dato dato dato dato dato dato dato";
    grid-template-rows: auto min-content 1fr;
    align-items: start;
    gap: 12px;
    max-width: 1680px;
    margin: 0 auto;
    padding: 16px 24px 40px;
  }

  @media (max-width: 1180px) {
    .mosaico {
      grid-template-columns: repeat(2, minmax(0, 1fr));
      grid-template-areas:
        "filt filt" "mapa prov" "mapa pred" "sreg sreg" "graf graf" "hist hist"
        "ssis ssis" "sist fuen" "dato dato";
    }
  }

  @media (max-width: 900px) {
    .mosaico {
      grid-template-areas:
        "filt filt" "mapa mapa" "prov pred" "sreg sreg" "graf graf" "hist hist"
        "ssis ssis" "sist fuen" "dato dato";
      padding: 12px 16px 32px;
    }
  }

  @media (max-width: 600px) {
    .mosaico {
      grid-template-columns: minmax(0, 1fr);
      grid-template-areas: "filt" "mapa" "prov" "pred" "sreg" "graf" "hist" "ssis" "sist" "fuen" "dato";
    }
  }
</style>
