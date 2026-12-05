import { mediana } from "./estadistica.js";

const AVISO_SILENCIO = { tipo: "silencio", mensaje: "La fuente no envía datos hace más de 25 s" };

export const esGenerado = (evento) => evento.origen === "sintetica";

export const problemaDelRegistro = (evento) => evento.alertas.some((alerta) => alerta.tipo !== "deriva");

const PROPIAS = (evento) => [evento.provincia];

export const coincide = (evento, filtro, provinciasDe = PROPIAS) =>
  (!filtro.provincia || provinciasDe(evento).includes(filtro.provincia))
  && (!filtro.nivel || evento.nivel === filtro.nivel)
  && (!filtro.zona || evento.zona === filtro.zona);

export function contarNiveles(eventos) {
  const cuentas = { bajo: 0, medio: 0, alto: 0 };
  for (const evento of eventos) cuentas[evento.nivel] += 1;
  return cuentas;
}

export function provinciasPorRiesgo(eventos, limite, provinciasDe = PROPIAS) {
  const grupos = new Map();
  for (const evento of eventos) {
    for (const provincia of provinciasDe(evento)) {
      const grupo = grupos.get(provincia) ?? { provincia, zonas: 0, enRiesgo: 0, maxima: 0, nivel: "bajo" };
      grupo.zonas += 1;
      grupo.enRiesgo += evento.nivel === "bajo" ? 0 : 1;
      if (evento.probabilidad > grupo.maxima) Object.assign(grupo, { maxima: evento.probabilidad, nivel: evento.nivel });
      grupos.set(provincia, grupo);
    }
  }
  return [...grupos.values()].sort((a, b) => b.maxima - a.maxima).slice(0, limite);
}

export function alertasPorTipo(eventos, silencio, limite) {
  const porTipo = new Map(silencio ? [["silencio", AVISO_SILENCIO]] : []);
  for (const evento of eventos) {
    for (const alerta of evento.alertas) {
      if (!porTipo.has(alerta.tipo)) porTipo.set(alerta.tipo, { ...alerta, id: evento.id });
    }
  }
  return [...porTipo.values()].slice(0, limite);
}

export function intervaloMedio(eventos, muestra = 20) {
  const tiempos = eventos.slice(0, muestra).map((evento) => new Date(evento.recibido_en).getTime());
  return mediana(tiempos.slice(1).map((tiempo, i) => (tiempos[i] - tiempo) / 1000));
}

export const latenciaMediana = (eventos, muestra = 50) =>
  mediana(eventos.slice(0, muestra).map((evento) => evento.latencia_ms));

export function fechaVigente(eventos) {
  let ultima = null;
  for (const evento of eventos) if (!ultima || evento.fecha > ultima) ultima = evento.fecha;
  return ultima;
}

export function fusionar(eventos, otros, limite) {
  const porId = new Map([...eventos, ...otros].map((evento) => [evento.id, evento]));
  return [...porId.values()].sort((a, b) => b.id - a.id).slice(0, limite);
}

export const posteriores = (eventos, desde, limite) =>
  (desde === null ? eventos : eventos.filter((evento) => evento.id > desde)).slice(0, limite);
