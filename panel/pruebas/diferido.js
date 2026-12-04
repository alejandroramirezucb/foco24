export function diferido() {
  let resolver, rechazar;
  const promesa = new Promise((resolve, reject) => ([resolver, rechazar] = [resolve, reject]));
  return { promesa, resolver, rechazar };
}

export const esperar = () => new Promise((resolve) => setTimeout(resolve, 0));
