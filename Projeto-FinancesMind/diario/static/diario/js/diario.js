// ---------------- DIARIO JS --------------------------------------------------------------------------------------------

// ====================
// SELEÇÃO DE ELEMENTOS
// ====================
const diasElemento = document.querySelector(".dias");
const dataAtualElemento = document.querySelector(".data_atual");
const iconesAnteriorProximo = document.querySelectorAll(".icones span");

const btnRegistrar = document.querySelector(".btn-registrar");
const registroLateral = document.querySelector(".registro-lateral");
const historicoLateral = document.querySelector(".historico-lateral");
const fecharRegistro = document.querySelector(".fechar-registro");
const dataRegistroElemento = document.querySelector(".data-registro");

const fecharHistorico = document.querySelector(".fechar-historico");
const textoHistorico = document.querySelector(".texto-historico");
const dataHistoricoElemento = document.querySelector(".data-historico");
const emojiHistorico = document.querySelector(".emoji-historico");
const textoHumor = document.querySelector(".texto-humor");
const causaHistorico = document.querySelector(".causa-historico");
const causaImgHistorico = document.querySelector(".causa-img-historico");
const causaContainer = document.querySelector(".causa-historico-container");

const hoje = new Date();
const diaHoje = hoje.getDate();
const mesHoje = hoje.getMonth();
const anoHoje = hoje.getFullYear();

// ====================
// DATA ATUAL
// ====================
let data = new Date();
let anoAtual = data.getFullYear();
let mesAtual = data.getMonth();
let dataSelecionada = null; // ← GUARDA O DIA CLICADO

const meses = [
  "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
  "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
];

// ====================
// REGISTROS 
// ====================

const emojis = {
    feliz: "img/emojis/feliz.png",
    triste: "img/emojis/triste.png",
    ansioso: "img/emojis/ansioso.png",
    estressado: "img/emojis/irritado.png",
    normal: "img/emojis/normal.png"
};

const imagensCausas = {
    amigos: "img/amigos.png",
    coracao: "img/coracao.png",
    escola: "img/escola.png",
    familia: "img/familia.png",
    financas: "img/financas.png",
    imagem: "img/imagem.png",
    redes: "img/redes.png",
    trabalho: "img/trabalho.png"
};

let registros = {};

function carregarRegistros() {
    $.ajax({
        type: "GET",
        url: "/diario/listar-registros/",

        success: function(dados) {
            registros = {};

            dados.forEach(registro => {
                const caminhoEmoji = emojis[registro.emocao];

                if (!caminhoEmoji) return;

                const caminhoCausa = imagensCausas[registro.motivos];

                registros[registro.data] = {
                    emoji: window.DJANGO_CONFIG.staticURL + caminhoEmoji,
                    humor: registro.emocao,
                    texto: registro.texto,
                    causa: {
                        texto: registro.motivos,
                        imagem: caminhoCausa
                        ? window.DJANGO_CONFIG.staticURL + caminhoCausa
                        : null
                    }
                };
            });

            renderizarCalendario();
        },
        error: function(xhr) {
            console.error("Erro ao carregar registros:", xhr.responseText);
        }
    });
}

carregarRegistros();

// ====================
// RENDERIZAR CALENDÁRIO
// ====================
function renderizarCalendario() {
  const primeiroDia = new Date(anoAtual, mesAtual, 1).getDay();
  const ultimoDiaMes = new Date(anoAtual, mesAtual + 1, 0).getDate();
  const ultimoDiaSemana = new Date(anoAtual, mesAtual, ultimoDiaMes).getDay();
  const ultimoDiaMesAnterior = new Date(anoAtual, mesAtual, 0).getDate();

  

  let listaDias = "";

  // Dias do mês anterior
  for (let i = primeiroDia; i > 0; i--) {
    listaDias += `<li class="inactive">${ultimoDiaMesAnterior - i + 1}</li>`;
  }

  // Dias do mês atual
    for (let dia = 1; dia <= ultimoDiaMes; dia++) {
    const dataCompleta = `${anoAtual}-${String(mesAtual + 1).padStart(2, "0")}-${String(dia).padStart(2, "0")}`;

    const registro = registros[dataCompleta];

    const temRegistro = registro ? "com-registro" : "sem-registro";

    const ehHoje =
        dia === diaHoje &&
        mesAtual === mesHoje &&
        anoAtual === anoHoje
        ? "hoje"
        : "";

    const emoji = registro
    ? `<img src="${registro.emoji}" alt="${registro.humor}" class="emoji-dia">`
    : "";

    listaDias += `
        <li class="${temRegistro} ${ehHoje}" data-data="${dataCompleta}">
        <span class="numero-dia">${dia}</span>
        ${emoji}
        </li>
    `;
    }


  // Dias do próximo mês
  for (let i = ultimoDiaSemana; i < 6; i++) {
    listaDias += `<li class="inactive">${i - ultimoDiaSemana + 1}</li>`;
  }

  dataAtualElemento.innerText = `${meses[mesAtual]} ${anoAtual}`;
  diasElemento.innerHTML = listaDias;
}

renderizarCalendario();

// ====================
// NAVEGAÇÃO DE MESES
// ====================
iconesAnteriorProximo.forEach(icone => {
  icone.addEventListener("click", () => {
    mesAtual = icone.id === "prev" ? mesAtual - 1 : mesAtual + 1;

    if (mesAtual < 0 || mesAtual > 11) {
      data = new Date(anoAtual, mesAtual);
      anoAtual = data.getFullYear();
      mesAtual = data.getMonth();
    }

    renderizarCalendario();
  });
});

// ====================
// FUNÇÕES DE TELAS
// ====================

function formatarData(dataISO) {
  const [ano, mes, dia] = dataISO.split("-");
  return `${dia} de ${meses[Number(mes) - 1]} de ${ano}`;
}

function abrirRegistro(data) {
  historicoLateral.classList.remove("aberto");
  registroLateral.classList.add("aberto");

  dataRegistroElemento.innerText = formatarData(data);
}

function abrirHistorico(data) {
  registroLateral.classList.remove("aberto");
  historicoLateral.classList.add("aberto");

  const registro = registros[data];

  dataHistoricoElemento.innerText = formatarData(data);
  textoHistorico.innerText = registro.texto || "";

  if (registro.emoji && registro.humor) {
    emojiHistorico.src = registro.emoji;
    emojiHistorico.alt = registro.humor;
    textoHumor.innerText = registro.humor;

    emojiHistorico.style.display = "inline-block";
    textoHumor.style.display = "inline-block";
  } else {
    emojiHistorico.style.display = "none";
    textoHumor.style.display = "none";
  }

  if (registro.causa) {
    causaImgHistorico.src = registro.causa.imagem;
    causaImgHistorico.alt = registro.causa.texto;
    causaHistorico.innerText = registro.causa.texto;

    causaContainer.style.display = "flex";
  } else {
    causaContainer.style.display = "none";
  }
}

// ====================
// CLICK NOS DIAS
// ====================
diasElemento.addEventListener("click", (event) => {
  const dia = event.target.closest("li");

  if (!dia || dia.classList.contains("inactive")) return;

  dataSelecionada = dia.dataset.data;

  if (registros[dataSelecionada]) {
    abrirHistorico(dataSelecionada); //  dia com registro
  } else {
    abrirRegistro(dataSelecionada); //  dia sem registro
  }
});

document.querySelector('.btn-salvar').addEventListener("click", () => {

    const sentimentoEl = document.querySelector('input[name="sentimento"]:checked');
    const causaEl = document.querySelector('input[name="causa[]"]:checked');
    const descricao = document.querySelector("textarea").value;

    if (!sentimentoEl || !causaEl) {
        alert("Selecione um sentimento e uma causa.");
        return;
    }

    if (!dataSelecionada) {
        alert("Selecione uma data.");
        return;
    }

    $.ajax({
        type: "POST",

        url: window.DJANGO_CONFIG.registroUrl.replace(
            "2000-01-01",
            dataSelecionada
        ),

        data: {
            csrfmiddlewaretoken: window.CSRF_TOKEN,
            data: dataSelecionada,
            emocao: sentimentoEl.value,
            motivos: causaEl.value,
            descricao: descricao
        },

        success: function(response) {

            console.log("Sucesso:", response);

            const sentimento = sentimentoEl.value;
            const causa = causaEl.closest("label");

            const textoCausa = causa.querySelector("p").innerText;
            const imagemCausa = causa.querySelector("img").src;

            registros[dataSelecionada] = {
                texto: descricao,
                emoji: window.DJANGO_CONFIG.staticURL + emojis[sentimento],
                humor: sentimento,
                causa: {
                    texto: textoCausa,
                    imagem: imagemCausa
                }
            };

            carregarRegistros();

            registroLateral.classList.remove("aberto");

            alert("Registro salvo com sucesso!");
        },

        error: function(xhr) {
            console.error("Erro:", xhr.status, xhr.responseText);
            alert("Não foi possível salvar o registro.");
        }
    });
});

// ====================
// BOTÕES
// ====================
btnRegistrar.addEventListener("click", () => {
  if (!dataSelecionada) {
    const hoje = new Date();
    dataSelecionada = `${hoje.getFullYear()}-${String(hoje.getMonth() + 1).padStart(2, "0")}-${String(hoje.getDate()).padStart(2, "0")}`;
  }

  abrirRegistro(dataSelecionada);
});

fecharRegistro.addEventListener("click", () => {
  registroLateral.classList.remove("aberto");
});

fecharHistorico.addEventListener("click", () => {
  historicoLateral.classList.remove("aberto");
});

