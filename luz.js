// Luz do topo do portfólio, a mesma do hub: luz que se move devagar e acompanha o ponteiro (WebGL, sem biblioteca).
// Desenha em meia resolução e a 30 quadros por segundo; para com a aba escondida. Sem WebGL fica o
// fundo do style.css; com "reduzir movimento", um quadro parado.
const FRAGMENTO = `
precision highp float;
uniform vec2 tela, ponteiro;
uniform float t, claro;
uniform vec3 tom;
float acaso(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5); }
float ruido(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3. - 2. * f);
  return mix(mix(acaso(i), acaso(i + vec2(1, 0)), f.x), mix(acaso(i + vec2(0, 1)), acaso(i + 1.), f.x), f.y);
}
float nuvem(vec2 p) { return ruido(p) * .6 + ruido(p * 2.1 + 3.) * .28 + ruido(p * 4.3) * .12; }
void main() {
  vec2 u = gl_FragCoord.xy / tela;
  vec2 q = (gl_FragCoord.xy - .5 * tela) / tela.y + (ponteiro - .5) * .3;
  float a = nuvem(q * 1.6 + vec2(t * .10, -t * .06));
  float d = nuvem(q * 1.9 + a * 1.8 + vec2(-t * .07, t * .09));
  float faixa = smoothstep(1.05, .0, abs(q.y + .22 - (d - .5) * 1.1));
  float f1 = faixa * smoothstep(.30, .75, d);
  float f2 = faixa * smoothstep(.50, .86, a);
  float f3 = faixa * smoothstep(.62, .86, d * a * 1.9);
  vec3 escura = mix(vec3(.012, .02, .05), tom, f1);
  escura = mix(escura, vec3(.05, .62, .85), f2 * .7);
  escura = mix(escura, vec3(1., .42, .25), f3 * .75);
  // Teto de luz: o texto branco por cima nunca fica abaixo de 4,5:1.
  float l = dot(pow(escura, vec3(2.2)), vec3(.2126, .7152, .0722));
  if (l > .11) escura *= pow(.11 / l, 1. / 2.2);
  vec3 clara = mix(vec3(.955, .965, .985), mix(vec3(1.), tom, .34), f1);
  clara = mix(clara, vec3(.66, .92, .97), f2 * .7);
  clara = mix(clara, vec3(1., .80, .70), f3 * .9);
  vec3 cor = mix(escura, clara, claro) + (acaso(gl_FragCoord.xy + fract(t)) - .5) * .025;
  gl_FragColor = vec4(cor, 1.);
}`;

function acender(canvas, tom = [0.03, 0.2, 0.95]) {
  const gl = canvas.getContext("webgl", { antialias: false, powerPreference: "low-power" });
  if (!gl) return;
  const programa = gl.createProgram();
  for (const [tipo, fonte] of [
    [gl.VERTEX_SHADER, "attribute vec2 p; void main() { gl_Position = vec4(p, 0, 1); }"],
    [gl.FRAGMENT_SHADER, FRAGMENTO],
  ]) {
    const s = gl.createShader(tipo);
    gl.shaderSource(s, fonte);
    gl.compileShader(s);
    gl.attachShader(programa, s);
  }
  gl.linkProgram(programa);
  if (!gl.getProgramParameter(programa, gl.LINK_STATUS)) return;
  gl.useProgram(programa);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const p = gl.getAttribLocation(programa, "p");
  gl.enableVertexAttribArray(p);
  gl.vertexAttribPointer(p, 2, gl.FLOAT, false, 0, 0);
  const u = (nome) => gl.getUniformLocation(programa, nome);
  const [uTela, uPonteiro, uT, uClaro, uTom] = ["tela", "ponteiro", "t", "claro", "tom"].map(u);

  const parado = matchMedia("(prefers-reduced-motion: reduce)");
  const sistemaClaro = matchMedia("(prefers-color-scheme: light)");
  const temaClaro = () => (document.documentElement.dataset.theme || (sistemaClaro.matches ? "light" : "dark")) === "light";
  const alvo = [0.5, 0.5];
  const atual = [0.5, 0.5];
  let ultimo = -1000;
  let pedido = 0;

  function desenhar(ms) {
    const w = Math.max(1, Math.round(canvas.clientWidth / 2));
    const h = Math.max(1, Math.round(canvas.clientHeight / 2));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
      gl.viewport(0, 0, w, h);
    }
    for (const i of [0, 1]) atual[i] += (alvo[i] - atual[i]) * 0.06;
    gl.uniform2f(uTela, w, h);
    gl.uniform2f(uPonteiro, atual[0], atual[1]);
    gl.uniform1f(uT, ms / 1000 + 20);
    gl.uniform1f(uClaro, temaClaro() ? 1 : 0);
    gl.uniform3f(uTom, ...tom);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  function quadro(ms) {
    pedido = 0;
    if (ms - ultimo >= 32 && scrollY < canvas.clientHeight) {
      ultimo = ms;
      desenhar(ms);
    }
    seguir();
  }
  function seguir() {
    if (!pedido && !document.hidden && !parado.matches) pedido = requestAnimationFrame(quadro);
  }

  addEventListener("pointermove", (e) => {
    alvo[0] = e.clientX / innerWidth;
    alvo[1] = 1 - e.clientY / innerHeight;
  }, { passive: true });
  addEventListener("resize", () => desenhar(performance.now()));
  document.addEventListener("visibilitychange", seguir);
  parado.addEventListener("change", seguir);
  // A troca de tema precisa valer no mesmo instante, também com a luz parada.
  new MutationObserver(() => desenhar(performance.now())).observe(document.documentElement, { attributeFilter: ["data-theme"] });
  sistemaClaro.addEventListener("change", () => desenhar(performance.now()));
  desenhar(performance.now());
  seguir();
}

acender(document.getElementById("luz"));
