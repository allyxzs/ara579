"""Página da sala de imprensa do ARA 579 (HTML/CSS/JS embutidos, sem CDN)."""

PAGINA = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 579 · Relações Públicas — sala de imprensa</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: Georgia, "Times New Roman", serif;
         background:#0e1a2e; color:#f6f1e5; }
  /* parede de fundo da coletiva: logotipos repetidos */
  .parede { padding:26px 20px 0; text-align:center;
    background:
      repeating-linear-gradient(0deg, transparent 0 46px, rgba(246,241,229,.05) 46px 47px),
      #14243e;
    border-bottom:6px solid #8a6d2f; }
  .parede .fileira { color:rgba(246,241,229,.28); letter-spacing:4px;
    font-size:13px; text-transform:uppercase; white-space:nowrap;
    overflow:hidden; line-height:2.1; }
  .parede h1 { margin:8px 0 2px; font-size:34px; letter-spacing:1px; }
  .parede h1 .num { color:#c9a227; }
  .parede p { margin:0 0 18px; color:#d8cfae; font-style:italic; }
  main { max-width:1120px; margin:0 auto; padding:0 18px 40px; }
  /* mesa da coletiva com microfones */
  .mesa { margin-top:-2px; background:#3b2a18; border:3px solid #241809;
    border-top:none; border-radius:0 0 10px 10px; padding:14px 18px 18px;
    display:flex; justify-content:space-around; align-items:flex-end;
    flex-wrap:wrap; gap:10px; box-shadow:0 10px 24px rgba(0,0,0,.45); }
  .mic { text-align:center; width:118px; cursor:pointer; background:none;
    border:none; color:#f6f1e5; font-family:inherit; }
  .mic .haste { width:5px; height:52px; background:#222; margin:0 auto;
    transform:rotate(-9deg); transform-origin:bottom; }
  .mic .capsula { width:30px; height:38px; margin:0 auto; background:#1b1b1b;
    border-radius:15px 15px 8px 8px; border:2px solid #555;
    background-image:repeating-linear-gradient(0deg,#333 0 3px,#111 3px 6px); }
  .mic .cubo { width:52px; margin:-4px auto 0; padding:5px 2px;
    font-size:11px; font-weight:bold; letter-spacing:.5px; color:#fff;
    border:2px solid rgba(0,0,0,.4); border-radius:4px; }
  .mic .rotulo { display:block; margin-top:6px; font-size:12px; color:#e8dfc4; }
  .mic .valor { display:block; font-size:21px; font-weight:bold; color:#fff; }
  .mic[aria-pressed="true"] .cubo { outline:3px solid #c9a227; }
  .mic:focus-visible { outline:3px solid #c9a227; outline-offset:3px; }
  .grade { display:grid; grid-template-columns:1.5fr 1fr; gap:20px;
    margin-top:24px; }
  @media (max-width:820px){ .grade{grid-template-columns:1fr;} }
  h2 { font-size:19px; letter-spacing:2px; text-transform:uppercase;
    color:#c9a227; border-bottom:1px solid #44597c; padding-bottom:6px; }
  /* releases: folhas de papel sobre a mesa lateral */
  .release { background:#f6f1e5; color:#22202a; border-radius:2px;
    padding:14px 18px 12px; margin:0 0 14px; position:relative;
    box-shadow:3px 4px 0 rgba(0,0,0,.35); }
  .release:nth-child(odd){ transform:rotate(-.5deg); }
  .release:nth-child(even){ transform:rotate(.4deg); }
  .release .cab { font-size:11px; letter-spacing:3px; color:#8a6d2f;
    text-transform:uppercase; border-bottom:2px solid #22202a;
    padding-bottom:5px; display:flex; justify-content:space-between; }
  .release h3 { margin:9px 0 4px; font-size:18px; }
  .release p { margin:2px 0; font-size:14px; color:#45424e; }
  .carimbo { position:absolute; right:14px; bottom:10px; transform:rotate(-8deg);
    border:3px double currentColor; border-radius:4px; padding:2px 9px;
    font-weight:bold; letter-spacing:2px; font-size:13px; text-transform:uppercase; }
  .st-rascunho{color:#6b6b6b}.st-revisao{color:#9a6a00}.st-aprovado{color:#2e7d5b}
  .st-enviado{color:#1f4e8c}.st-publicado{color:#5b2e7d}
  /* crachás de imprensa pendurados */
  .crachas { display:flex; flex-wrap:wrap; gap:14px; }
  .cracha { width:150px; background:#fdfaf2; color:#22202a; border-radius:8px;
    padding:22px 10px 10px; text-align:center; position:relative;
    box-shadow:2px 3px 0 rgba(0,0,0,.35); }
  .cracha::before { content:""; position:absolute; top:-14px; left:50%;
    width:44px; height:26px; margin-left:-22px; border:4px solid #b23a2e;
    border-bottom:none; border-radius:22px 22px 0 0; }
  .cracha .foto { width:52px; height:52px; margin:0 auto 6px; border-radius:50%;
    background:#14243e; color:#c9a227; font-size:22px; font-weight:bold;
    display:flex; align-items:center; justify-content:center; }
  .cracha b { font-size:13px; display:block; }
  .cracha span { font-size:12px; color:#5a5766; display:block; }
  .cracha .press { margin-top:7px; background:#b23a2e; color:#fff;
    letter-spacing:3px; font-size:11px; padding:3px 0; font-weight:bold; }
  /* quadro de crise: prancheta */
  .prancheta { background:#efe6cf; color:#2a2415; border:8px solid #6d4c22;
    border-radius:8px; padding:16px 18px; }
  .prancheta h2 { color:#6d4c22; border-color:#b8a678; margin-top:0; }
  .prancheta label { display:flex; gap:9px; align-items:flex-start;
    padding:7px 0; border-bottom:1px dashed #b8a678; font-size:15px;
    cursor:pointer; }
  .prancheta input { width:19px; height:19px; margin-top:1px; accent-color:#2e7d5b; }
  .prancheta .critico { color:#b23a2e; font-weight:bold; font-size:12px;
    letter-spacing:1px; }
  .prancheta .meta { font-size:12px; color:#6b5f3d; }
  .termometro { height:16px; background:#d9cda6; border:1px solid #8a6d2f;
    border-radius:8px; overflow:hidden; margin:12px 0 6px; }
  .termometro div { height:100%; background:#2e7d5b; transition:width .3s; }
  .leitura { font-style:italic; font-size:14px; }
  .mencoes { font-size:15px; line-height:1.65; }
  .mencoes .pos{color:#7fc7a5}.mencoes .neu{color:#e3c766}.mencoes .neg{color:#e58a7d}
  footer { text-align:center; color:#93a4c2; font-size:13px; padding:0 18px 30px; }
  .aviso { background:#5c1f18; border:1px solid #b23a2e; border-radius:6px;
    padding:10px 14px; margin-top:18px; font-size:14px; }
</style>
</head>
<body>
<header class="parede">
  <div class="fileira" aria-hidden="true">ARA 579 · imprensa · ARA 579 · imprensa · ARA 579 · imprensa · ARA 579 · imprensa</div>
  <h1><span class="num">ARA 579</span> Relações Públicas</h1>
  <p>sala de imprensa local — releases, reputação e gestão de crise, sem sair da sua máquina</p>
</header>
<main>
  <section class="mesa" id="mesa" aria-label="Microfones da coletiva: indicadores e filtro de releases"></section>
  <div id="conteudo"><p style="text-align:center;padding:30px">Abrindo a sala de imprensa…</p></div>
</main>
<footer>Dados fictícios de demonstração · servidor só em 127.0.0.1:5790 · nenhum veículo é consultado e nenhum e-mail é enviado</footer>
<script>
const CORES = ["#b23a2e","#1f4e8c","#2e7d5b","#8a6d2f","#5b2e7d","#37474f"];
let DADOS = null, filtro = "todos";

const esc = s => String(s).replace(/[&<>"']/g, c =>
  ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

function mesa(painel) {
  const r = painel.releases, m = painel.mencoes;
  const mics = [
    ["todos", "TODOS", "releases", r.total],
    ["aprovado", "PRONTOS", "p/ envio", r.por_status.aprovado],
    ["revisao", "REVISÃO", "em revisão", r.por_status.revisao],
    ["publicado", "NO AR", "publicados", r.por_status.publicado],
    ["reputacao", "ÍNDICE", "reputação", m.indice_reputacao ?? "—"],
    ["crise", "CRISE", "checklist %", painel.crise.percentual_feito],
  ];
  document.getElementById("mesa").innerHTML = mics.map(([id, cubo, rot, val], i) =>
    `<button class="mic" data-filtro="${id}" aria-pressed="${filtro===id}"
       title="Filtrar releases: ${esc(rot)}">
       <span class="capsula"></span><span class="haste"></span>
       <span class="cubo" style="background:${CORES[i]}">${cubo}</span>
       <span class="valor">${esc(val)}</span>
       <span class="rotulo">${esc(rot)}</span></button>`).join("");
  document.querySelectorAll(".mic").forEach(b => b.onclick = () => {
    const f = b.dataset.filtro;
    if (["todos","aprovado","revisao","publicado"].includes(f)) {
      filtro = f; desenhar();
      document.getElementById("releases").scrollIntoView({behavior:"smooth"});
    } else {
      document.getElementById(f === "crise" ? "quadro-crise" : "quadro-mencoes")
        .scrollIntoView({behavior:"smooth"});
    }
  });
}

function desenhar() {
  const p = DADOS.painel;
  mesa(p);
  const releases = DADOS.releases.filter(r => filtro === "todos" || r.status === filtro);
  const folhas = releases.length ? releases.map(r => `
    <article class="release">
      <div class="cab"><span>Release · ${esc(r.editoria)}</span><span>alvo ${esc(r.data_alvo)}</span></div>
      <h3>${esc(r.titulo)}</h3>
      <p>Porta-voz: ${esc(r.porta_voz)}</p>
      <span class="carimbo st-${esc(r.status)}">${esc(r.status)}</span>
    </article>`).join("")
    : `<p>Nenhum release com status “${esc(filtro)}” na demonstração.</p>`;
  const atrasados = p.releases.atrasados.length
    ? `<div class="aviso">⚠ Atrasado: ${p.releases.atrasados.map(a =>
        `${esc(a.titulo)} (${a.dias_atraso} dia(s), ainda em ${esc(a.status)})`).join("; ")}</div>` : "";
  const crachas = p.contatos_prioritarios.map(c => `
    <div class="cracha">
      <div class="foto">${esc(c.nome.trim()[0] || "?")}</div>
      <b>${esc(c.nome)}</b><span>${esc(c.veiculo)}</span>
      <span>${esc(c.editoria)} · relação ${c.relacionamento}/5</span>
      <span>${c.dias_sem_contato} dia(s) sem contato</span>
      <div class="press">IMPRENSA</div>
    </div>`).join("");
  const m = p.mencoes;
  const itens = DADOS.crise.checklist.map((i, idx) => `
    <label><input type="checkbox" data-idx="${idx}" ${i.feito ? "checked" : ""}>
      <span>${esc(i.tarefa)} ${i.critico ? '<span class="critico">CRÍTICO</span>' : ""}
      <br><span class="meta">${esc(i.responsavel)} · prazo ${esc(i.prazo_horas)}h</span></span>
    </label>`).join("");
  document.getElementById("conteudo").innerHTML = `
    ${atrasados}
    <div class="grade">
      <section id="releases"><h2>Releases na mesa ${filtro!=="todos" ? "· "+esc(filtro) : ""}</h2>${folhas}
        <h2 style="margin-top:26px">Crachás — contatos prioritários</h2>
        <div class="crachas" style="padding-top:16px">${crachas}</div>
      </section>
      <section>
        <div class="prancheta" id="quadro-crise">
          <h2>Prancheta de crise · severidade ${esc(p.crise.severidade)}</h2>
          ${itens}
          <div class="termometro"><div style="width:${p.crise.percentual_feito}%"></div></div>
          <p class="leitura" id="leitura-crise">${p.crise.feitos}/${p.crise.total_itens} itens (${p.crise.percentual_feito}%) — ${esc(p.crise.leitura)}</p>
        </div>
        <h2 id="quadro-mencoes" style="margin-top:26px">Menções registradas</h2>
        <p class="mencoes">
          <span class="pos">● ${m.por_tom.positivo} positivas</span> ·
          <span class="neu">● ${m.por_tom.neutro} neutras</span> ·
          <span class="neg">● ${m.por_tom.negativo} negativas</span><br>
          Alcance total estimado: ${m.alcance_total_estimado.toLocaleString("pt-BR")}<br>
          Índice de reputação: <b>${m.indice_reputacao ?? "sem menções"}</b>/100
          (peso do tom × alcance)<br>
          Veículo mais presente: ${esc(m.veiculos[0]?.veiculo || "—")}
          (${m.veiculos[0]?.mencoes || 0} menções)
        </p>
      </section>
    </div>`;
  document.querySelectorAll(".prancheta input").forEach(cb =>
    cb.onchange = async () => {
      DADOS.crise.checklist[Number(cb.dataset.idx)].feito = cb.checked;
      const resp = await fetch("/api/crise", {method:"POST",
        headers:{"Content-Type":"application/json"},
        body: JSON.stringify(DADOS.crise)});
      DADOS.painel.crise = await resp.json();
      desenhar();
    });
}

fetch("/api/demo").then(r => r.json()).then(d => { DADOS = d; desenhar(); })
  .catch(() => document.getElementById("conteudo").innerHTML =
    "<p>Não consegui carregar /api/demo.</p>");
</script>
</body>
</html>
"""
