const API = "/api/lendas/";
const ATRIBUTOS = [
  { id: "forca", nome: "Força" },
  { id: "destreza", nome: "Destreza" },
  { id: "defesa", nome: "Defesa" },
  { id: "velocidade", nome: "Velocidade" },
];
const STATUS_MAX = 9;
const SOMA_EXIGIDA = 22;

const lista = document.getElementById("lista");
const formulario = document.getElementById("formulario");
const mensagem = document.getElementById("mensagem");
const soma = document.getElementById("soma");

// Campo numérico vazio vai como null, para a API responder "campo obrigatório".
function lerNumero(id) {
  const valor = document.getElementById(id).value;
  return valor === "" ? null : Number(valor);
}

// Mostra os pontos usados enquanto o usuário digita (a API exige 22).
function atualizarSoma() {
  let total = 0;
  for (const atributo of ATRIBUTOS) {
    total += lerNumero(atributo.id) || 0;
  }
  soma.textContent = "Pontos usados: " + total + " / " + SOMA_EXIGIDA;
  soma.className = total === SOMA_EXIGIDA ? "certo" : total > SOMA_EXIGIDA ? "errado" : "";
}

async function mostrarErro(resposta) {
  const dados = await resposta.json();
  mensagem.textContent = dados.erro;
}

// Cria um elemento com classe e texto (o texto vai por textContent, nunca como HTML).
function criar(tag, classe, texto) {
  const elemento = document.createElement(tag);
  if (classe) elemento.className = classe;
  if (texto !== undefined) elemento.textContent = texto;
  return elemento;
}

function criarCartao(lenda) {
  const item = criar("li", lenda.desbloqueado ? "lenda" : "lenda bloqueado");

  const topo = criar("div", "lenda-topo");
  topo.append(
    criar("span", "lenda-nome", lenda.nome),
    criar("span", lenda.desbloqueado ? "selo livre" : "selo", lenda.desbloqueado ? "Desbloqueado" : "Bloqueado"),
  );

  const armas = criar("div", "lenda-armas", "Armas: " + lenda.arma1 + " / " + lenda.arma2);

  const status = criar("div", "lenda-status");
  for (const atributo of ATRIBUTOS) {
    const valor = lenda[atributo.id];
    const barra = criar("div", "barra");
    const preenchido = criar("span");
    preenchido.style.width = (valor / STATUS_MAX) * 100 + "%";
    barra.appendChild(preenchido);
    status.append(criar("span", "", atributo.nome), barra, criar("span", "", valor));
  }

  const botaoDesbloquear = criar("button", "", lenda.desbloqueado ? "Bloquear" : "Desbloquear");
  botaoDesbloquear.onclick = () => alterarDesbloqueado(lenda);

  const botaoExcluir = criar("button", "excluir", "Excluir");
  botaoExcluir.onclick = () => excluirLenda(lenda);

  const botoes = criar("div", "lenda-botoes");
  botoes.append(botaoDesbloquear, botaoExcluir);

  item.append(topo, armas, status, botoes);
  return item;
}

async function carregarLendas() {
  const resposta = await fetch(API);
  const dados = await resposta.json();
  lista.innerHTML = "";

  if (dados.lendas.length === 0) {
    lista.appendChild(criar("li", "lenda", "Nenhuma lenda cadastrada ainda."));
    return;
  }

  for (const lenda of dados.lendas) {
    lista.appendChild(criarCartao(lenda));
  }
}

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();

  const novaLenda = {
    nome: document.getElementById("nome").value,
    arma1: document.getElementById("arma1").value,
    arma2: document.getElementById("arma2").value,
    forca: lerNumero("forca"),
    destreza: lerNumero("destreza"),
    defesa: lerNumero("defesa"),
    velocidade: lerNumero("velocidade"),
    desbloqueado: document.getElementById("desbloqueado").checked,
  };

  const resposta = await fetch(API, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(novaLenda),
  });

  if (resposta.status === 201) {
    mensagem.textContent = "";
    formulario.reset();
    atualizarSoma();
    carregarLendas();
  } else {
    mostrarErro(resposta);
  }
});

async function alterarDesbloqueado(lenda) {
  const resposta = await fetch(API + lenda.id + "/", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ desbloqueado: !lenda.desbloqueado }),
  });
  if (resposta.status !== 200) {
    await mostrarErro(resposta);
  }
  carregarLendas();
}

async function excluirLenda(lenda) {
  if (!confirm("Excluir a lenda " + lenda.nome + "?")) {
    return;
  }
  const resposta = await fetch(API + lenda.id + "/", { method: "DELETE" });
  if (resposta.status !== 204) {
    await mostrarErro(resposta);
  }
  carregarLendas();
}

for (const atributo of ATRIBUTOS) {
  document.getElementById(atributo.id).addEventListener("input", atualizarSoma);
}

carregarLendas();
