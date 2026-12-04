<script>
  import { cubicOut } from "svelte/easing";
  import { Tween, prefersReducedMotion } from "svelte/motion";
  import Ficha from "./Ficha.svelte";
  import Leyenda from "./Leyenda.svelte";
  import Territorio from "./Territorio.svelte";
  import Boton from "../ui/Boton.svelte";
  import Modulo from "../ui/Modulo.svelte";
  import { usarPanel } from "../../estado/contexto.js";
  import { fechaCorta } from "../../lib/formato.js";
  import { CAJA, encuadre, focosPorZona } from "../../lib/mapa.js";
  import { fechaVigente } from "../../lib/registros.js";

  const panel = usarPanel();

  let senalada = $state(null);

  let zonas = $derived(panel.config.zonas);
  let focos = $derived(panel.proveedor.focos);
  let conFocos = $derived(Boolean(focos.actualizado_en));
  let conteos = $derived(focosPorZona(focos.puntos, zonas));
  let vigente = $derived(fechaVigente(panel.ultimos.values()));
  let anteriores = $derived([...panel.ultimos.values()].filter((evento) => evento.fecha !== vigente).length);
  let lugar = $derived(panel.filtro.provincia ? ` en ${panel.filtro.provincia}` : "");
  let titulo = $derived(vigente ? `Riesgo de fuego${lugar} para el ${fechaCorta(vigente)}` : `Riesgo de fuego${lugar}`);
  let nota = $derived([
    `${panel.ultimos.size - anteriores} de ${zonas.length} zonas calculadas`,
    ...(conFocos ? [`${focos.puntos.length} focos en 24 h`] : []),
  ].join(" · "));
  let caja = $derived(encuadre(zonas.filter((zona) => zona.provincias.includes(panel.filtro.provincia))));
  const vista = new Tween(CAJA, { easing: cubicOut });

  $effect(() => {
    vista.set(caja, { duration: prefersReducedMotion.current ? 0 : 450 });
  });

  let eventoSenalado = $derived(senalada && panel.ultimos.get(senalada.id));
</script>

<Modulo {titulo} {nota} area="mapa">
  <div class={["lamina", { acercada: panel.filtro.provincia }]} style:--proporcion={CAJA.ancho / CAJA.alto}>
    <Territorio caja={vista.current} {vigente} {conteos} puntos={focos.puntos} {conFocos} {senalada} alSenalar={(zona) => (senalada = zona)} />
    {#if senalada}
      <Ficha zona={senalada} {caja} evento={eventoSenalado} focos={conFocos ? (conteos.get(senalada.id) ?? 0) : null}
             anterior={Boolean(eventoSenalado && eventoSenalado.fecha !== vigente)} />
    {/if}
    {#if panel.filtro.provincia}
      <span class="volver"><Boton onclick={() => panel.filtrar({ provincia: "" })}>Ver todo Santa Cruz</Boton></span>
    {/if}
  </div>
  <Leyenda umbrales={panel.config.umbrales} anteriores={anteriores > 0} focos={conFocos} />
</Modulo>

<style>
  .volver { position: absolute; top: 0; right: 0; }
  .acercada { overflow: hidden; border-radius: var(--radio-control); }
  .lamina { position: relative; width: min(100%, max(380px, (100dvh - 390px) * var(--proporcion))); margin-inline: auto; }
</style>
