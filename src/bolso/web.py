"""Página web do ARA 950: uma mochila de bolso com bolsos e etiquetas.

Cada modelo que cabe entra num bolso costurado com etiqueta de peso
(GB de arquivo, GB de RAM, tok/s estimados); o que não cabe fica no
chão, fora da mochila. Sem CDN, sem fonte externa, sem rede além da
API local.
"""

PAGINA_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 950 — Modelos Pequenos · mochila de bolso</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; padding: 26px 16px 40px; color: #3b2d1e;
    font-family: Georgia, "Times New Roman", serif;
    background:
      repeating-linear-gradient(0deg, rgba(120,90,40,.05) 0 2px, transparent 2px 26px),
      repeating-linear-gradient(90deg, rgba(120,90,40,.05) 0 2px, transparent 2px 26px),
      #e9dfc9;
  }
  header { text-align: center; margin-bottom: 6px; }
  h1 { margin: 0; font-size: 30px; letter-spacing: .5px; }
  .slogan { font-style: italic; color: #6b5636; margin: 4px 0 0; }
  .aviso {
    max-width: 880px; margin: 14px auto; padding: 9px 14px; font-size: 13px;
    background: #fdf6df; border: 1.5px dashed #a5813f; border-radius: 4px;
    transform: rotate(-.4deg);
  }
  main {
    display: flex; gap: 26px; justify-content: center; align-items: flex-start;
    flex-wrap: wrap; max-width: 1080px; margin: 0 auto;
  }
  /* ---------- a mochila ---------- */
  .mochila-wrap { position: relative; padding: 34px 44px 0; }
  .alca {
    position: absolute; top: 2px; left: 50%; transform: translateX(-50%);
    width: 130px; height: 46px; border: 13px solid #5d4630; border-bottom: none;
    border-radius: 80px 80px 0 0;
  }
  .alca-ombro {
    position: absolute; top: 70px; width: 34px; height: 330px;
    border: 11px solid #6d5138; border-radius: 40px; z-index: 0;
  }
  .alca-ombro.esq { left: 2px; transform: rotate(4deg); }
  .alca-ombro.dir { right: 2px; transform: rotate(-4deg); }
  .mochila {
    position: relative; z-index: 1; width: 560px; max-width: 92vw;
    padding: 46px 30px 30px; border-radius: 120px 120px 34px 34px;
    border: 3px solid #43301c;
    background:
      repeating-linear-gradient(45deg, rgba(0,0,0,.06) 0 3px, transparent 3px 7px),
      repeating-linear-gradient(-45deg, rgba(255,255,255,.05) 0 3px, transparent 3px 7px),
      #7a5c33;
    box-shadow: 0 18px 34px rgba(59,45,30,.35), inset 0 -26px 40px rgba(0,0,0,.25);
  }
  .ziper-topo {
    position: absolute; top: 26px; left: 12%; right: 12%; height: 0;
    border-top: 5px dashed #2e2013;
  }
  .ziper-topo::after {
    content: ""; position: absolute; right: 6px; top: -4px; width: 14px; height: 24px;
    background: #c9a227; border: 2px solid #7c6114; border-radius: 4px 4px 8px 8px;
    transform: rotate(14deg);
  }
  .etiqueta-marca {
    position: absolute; top: 44px; left: 50%; transform: translateX(-50%) rotate(-1.5deg);
    background: #f6ecd2; border: 1.5px dashed #8a6a35; padding: 3px 14px;
    font-family: "Courier New", monospace; font-weight: bold; font-size: 14px;
    letter-spacing: 2px; white-space: nowrap;
  }
  .bolsos {
    margin-top: 34px; display: grid; grid-template-columns: 1fr 1fr; gap: 18px;
  }
  .bolso {
    position: relative; padding: 26px 14px 14px; border-radius: 12px 12px 20px 20px;
    background:
      repeating-linear-gradient(45deg, rgba(0,0,0,.07) 0 3px, transparent 3px 7px),
      #8a6a3c;
    border: 2.5px solid #43301c;
    box-shadow: inset 0 10px 16px rgba(0,0,0,.28);
  }
  .bolso::before { /* costura */
    content: ""; position: absolute; inset: 6px; border: 2px dashed #e8d9b0;
    border-radius: 9px 9px 16px 16px; pointer-events: none; opacity: .8;
  }
  .bolso .ziper {
    position: absolute; top: 10px; left: 14px; right: 14px;
    border-top: 4px dashed #2e2013;
  }
  .bolso .ziper::after {
    content: ""; position: absolute; right: 0; top: -3px; width: 10px; height: 17px;
    background: #c9a227; border: 2px solid #7c6114; border-radius: 3px 3px 6px 6px;
  }
  .bolso h3 { margin: 6px 0 2px; font-size: 17px; color: #fdf3d8; }
  .bolso .sub { font-size: 12.5px; color: #ecdcba; font-style: italic; }
  .bolso.recomendado { outline: 3px solid #c9a227; outline-offset: 3px; }
  .selo {
    position: absolute; top: -12px; left: -8px; transform: rotate(-8deg);
    background: #b04a32; color: #fff7e6; font-family: "Courier New", monospace;
    font-size: 11px; font-weight: bold; padding: 3px 9px; border-radius: 3px;
    border: 1.5px dashed #ffd9a8; z-index: 2;
  }
  .etiqueta-peso {
    display: inline-block; margin-top: 9px; padding: 6px 10px 6px 18px;
    background: #fdf6df; border: 1.5px solid #a5813f; border-radius: 3px 10px 10px 3px;
    font-family: "Courier New", monospace; font-size: 12px; line-height: 1.55;
    transform: rotate(-1.2deg); position: relative; color: #4a3a20;
  }
  .etiqueta-peso::before { /* furo da etiqueta */
    content: ""; position: absolute; left: 5px; top: 50%; transform: translateY(-50%);
    width: 7px; height: 7px; border-radius: 50%;
    background: #e9dfc9; border: 1.5px solid #a5813f;
  }
  .bolso-frontal {
    margin-top: 20px; padding: 16px 20px 14px; text-align: center;
    border-radius: 16px 16px 26px 26px; border: 2.5px solid #43301c;
    background:
      repeating-linear-gradient(-45deg, rgba(0,0,0,.07) 0 3px, transparent 3px 7px),
      #6d5138;
    color: #f6ecd2; font-size: 13.5px; position: relative;
  }
  .bolso-frontal::before {
    content: ""; position: absolute; inset: 6px; border: 2px dashed #e8d9b0;
    border-radius: 12px 12px 22px 22px; opacity: .7; pointer-events: none;
  }
  .chao { max-width: 640px; margin: 22px auto 0; text-align: center; }
  .chao h2 { font-size: 16px; margin: 0 0 10px; color: #6b5636; }
  .fora {
    display: inline-block; margin: 0 8px 12px; padding: 12px 16px 10px;
    background: #d8cdb2; border: 2px dashed #8a7a55; border-radius: 10px;
    color: #5d5138; transform: rotate(1.4deg); font-size: 13.5px;
  }
  .fora:nth-child(odd) { transform: rotate(-1.6deg); }
  .fora b { display: block; font-size: 15px; }
  /* ---------- lista de arrumação ---------- */
  .lista {
    width: 300px; max-width: 92vw; background: #fdf9ec; padding: 20px 22px 18px;
    border: 1.5px solid #c9b98a; border-radius: 3px; transform: rotate(.6deg);
    box-shadow: 0 10px 22px rgba(59,45,30,.22);
    background-image: repeating-linear-gradient(transparent 0 27px, rgba(140,110,60,.22) 27px 28px);
  }
  .lista h2 { margin: 0 0 4px; font-size: 19px; }
  .lista label { display: block; margin-top: 14px; font-size: 13px;
    font-family: "Courier New", monospace; letter-spacing: .5px; }
  .lista select, .lista input {
    width: 100%; margin-top: 4px; padding: 7px 8px; font-size: 15px;
    font-family: Georgia, serif; background: #fffdf4; color: #3b2d1e;
    border: 1.5px solid #a5813f; border-radius: 3px;
  }
  .lista button {
    width: 100%; margin-top: 20px; padding: 11px; font-size: 16px; cursor: pointer;
    font-family: Georgia, serif; font-weight: bold; color: #fdf3d8;
    background: #4c7a3f; border: 2.5px solid #2f4d26; border-radius: 8px;
    box-shadow: 0 4px 0 #2f4d26;
  }
  .lista button:active { transform: translateY(3px); box-shadow: 0 1px 0 #2f4d26; }
  .resumo { margin-top: 16px; font-size: 13.5px; line-height: 1.6; }
  .erro { color: #b04a32; font-weight: bold; }
  footer { text-align: center; margin-top: 30px; font-size: 12.5px; color: #6b5636; }
  @media (max-width: 640px) { .bolsos { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<header>
  <h1>🎒 ARA 950 — Modelos Pequenos</h1>
  <p class="slogan">IA capaz rodando no seu bolso, sem nuvem — arrume a mochila e veja o que cabe.</p>
</header>
<p class="aviso"><b>Estimativas grosseiras com modelos fictícios de brinquedo:</b>
nenhum modelo é baixado ou executado, e a qualidade/velocidade real varia muito.
Serve para ordens de grandeza: tamanho ≈ parâmetros × bits, RAM com cache KV,
velocidade limitada pela banda de memória.</p>

<main>
  <section>
    <div class="mochila-wrap">
      <div class="alca"></div>
      <div class="alca-ombro esq"></div>
      <div class="alca-ombro dir"></div>
      <div class="mochila">
        <div class="ziper-topo"></div>
        <div class="etiqueta-marca">ARA·950 · BOLSO</div>
        <div class="bolsos" id="bolsos"></div>
        <div class="bolso-frontal" id="frontal">abrindo os zíperes…</div>
      </div>
    </div>
    <div class="chao">
      <h2>— no chão, fora da mochila (não cabe nem no menor tamanho) —</h2>
      <div id="fora"></div>
    </div>
  </section>

  <aside class="lista">
    <h2>📋 Lista de arrumação</h2>
    <label>APARELHO
      <select id="aparelho">
        <option value="celular_entrada">Celular de entrada · 4 GB</option>
        <option value="celular_medio" selected>Celular médio · 8 GB</option>
        <option value="notebook_leve">Notebook leve · 16 GB</option>
        <option value="notebook_forte">Notebook forte · 32 GB</option>
        <option value="desktop">Desktop · 64 GB</option>
      </select>
    </label>
    <label>TAREFA
      <select id="tarefa">
        <option value="conversa" selected>Conversa do dia a dia</option>
        <option value="codigo">Ajuda com código</option>
        <option value="resumo">Resumir textos</option>
        <option value="traducao">Tradução</option>
        <option value="escrita">Escrita criativa</option>
        <option value="raciocinio">Raciocínio passo a passo</option>
      </select>
    </label>
    <label>CONTEXTO EM USO (tokens)
      <select id="contexto">
        <option value="2048">2.048 — conversa curta</option>
        <option value="4096" selected>4.096 — conversa normal</option>
        <option value="8192">8.192 — documento médio</option>
        <option value="16384">16.384 — documento longo</option>
        <option value="32768">32.768 — livro inteiro</option>
      </select>
    </label>
    <label>FOLGA MÍNIMA DE RAM (%)
      <input id="margem" type="number" min="0" max="90" step="5" value="10">
    </label>
    <button id="arrumar" type="button">Arrumar a mochila</button>
    <p class="resumo" id="resumo"></p>
  </aside>
</main>

<footer>ARA 950 · roda só nesta máquina (127.0.0.1) · sem nuvem, sem telemetria ·
modelos fictícios, estimativas rotuladas</footer>

<script>
const gb = v => v.toFixed(2).replace(".", ",") + " GB";
const esc = s => String(s).replace(/[&<>"']/g,
  c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

function desenhar(r) {
  const bolsos = document.getElementById("bolsos");
  bolsos.innerHTML = r.na_mochila.map(a => {
    const e = a.escolha;
    return `<article class="bolso${a.posicao === 1 ? " recomendado" : ""}">
      ${a.posicao === 1 ? '<span class="selo">★ RECOMENDADO</span>' : ""}
      <div class="ziper"></div>
      <h3>${esc(a.nome)} <span class="sub">Q${e.bits} · #${a.posicao}</span></h3>
      <div class="sub">aptidão estimada ${e.aptidao_estimada.toFixed(1).replace(".", ",")}/10
        · pontuação ${e.pontuacao.toFixed(2).replace(".", ",")}</div>
      <span class="etiqueta-peso">arquivo ${gb(e.tamanho_gb)}<br>
        RAM ${gb(e.ram_necessaria_gb)} · folga ${gb(e.folga_gb)}<br>
        ~${e.velocidade_tok_s.toFixed(1).replace(".", ",")} tok/s (estimativa)</span>
    </article>`;
  }).join("") || '<p style="color:#fdf3d8">Nada coube com essa folga — diminua a margem ou escolha um aparelho maior.</p>';

  document.getElementById("frontal").textContent =
    `${r.aparelho.nome}: RAM disponível estimada ${gb(r.aparelho.ram_disponivel_gb)} ` +
    `(de ${r.aparelho.ram_gb} GB, reserva do sistema ${gb(r.aparelho.reserva_sistema_gb)}) · ` +
    `banda estimada ${r.aparelho.banda_gb_s} GB/s · tarefa ${r.tarefa}`;

  document.getElementById("fora").innerHTML = r.fora_da_mochila.map(a =>
    `<span class="fora"><b>${esc(a.nome)}</b>precisaria de ≥ ${gb(a.menor_ram_possivel_gb)} de RAM</span>`
  ).join("") || "<span class='fora'><b>Tudo coube!</b>mochila folgada</span>";

  document.getElementById("resumo").innerHTML = r.recomendado
    ? `✓ Melhor escolha estimada: <b>${esc(r.recomendado.nome)} Q${r.recomendado.escolha.bits}</b> — ` +
      `cabe com ${gb(r.recomendado.escolha.folga_gb)} de folga a ~` +
      `${r.recomendado.escolha.velocidade_tok_s.toFixed(1).replace(".", ",")} tok/s. ` +
      `Lembre: é brinquedo rotulado, não promessa.`
    : "Nenhum modelo coube com essa folga.";
}

async function arrumar() {
  const pedido = {
    aparelho: document.getElementById("aparelho").value,
    tarefa: document.getElementById("tarefa").value,
    contexto_tokens: Number(document.getElementById("contexto").value),
    margem_folga_pct: Number(document.getElementById("margem").value),
  };
  try {
    const resp = await fetch("/api/recomendar", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify(pedido),
    });
    const dados = await resp.json();
    if (!resp.ok) throw new Error(dados.erro || resp.status);
    desenhar(dados);
  } catch (e) {
    document.getElementById("resumo").innerHTML =
      `<span class="erro">Não deu para arrumar: ${esc(e.message)}</span>`;
  }
}
document.getElementById("arrumar").addEventListener("click", arrumar);
fetch("/api/demo").then(r => r.json()).then(desenhar)
  .catch(() => { document.getElementById("frontal").textContent =
    "API local não respondeu — recarregue a página."; });
</script>
</body>
</html>
"""
