
// ---------------- BOTÃO FLUTUANTE -------------------------

function openButton() {
    const containerButtons = document.getElementById('buttons');
    const addTransiction = document.querySelector('.add-transaction');
    const main = document.getElementById('content');

    if (!containerButtons || !addTransiction || !main) return;

    if (containerButtons.classList.contains('open')) {
        containerButtons.classList.remove('open');
        containerButtons.classList.add('buttons');
        addTransiction.id = 'add-transaction';
    } else {
        containerButtons.classList.remove('buttons');
        containerButtons.classList.add('open');
        addTransiction.id = 'open-buttons';
    }

    // Evita adicionar vários eventos de clique ao elemento principal
    if (!main.dataset.clickConfigurado) {
        main.addEventListener('click', (e) => {
            if (
                (main.contains(e.target) || e.target === main) &&
                addTransiction.id === 'open-buttons'
            ) {
                containerButtons.classList.remove('open');
                containerButtons.classList.add('buttons');
                addTransiction.id = 'add-transaction';
            }
        });

        main.dataset.clickConfigurado = 'true';
    }
}


// ---------------- FORMATAÇÃO DO VALOR -------------------------

function EditPreco() {
    const inputDinheiro = document.getElementById('valor-dinheiro');

    if (!inputDinheiro || inputDinheiro.dataset.eventoConfigurado) return;

    inputDinheiro.addEventListener('input', function (e) {
        let valor = e.target.value;

        valor = valor.replace(/\D/g, '');
        valor = (Number(valor) / 100).toFixed(2);

        valor = new Intl.NumberFormat('pt-BR', {
            style: 'currency',
            currency: 'BRL'
        }).format(Number(valor));

        e.target.value = valor;
    });

    inputDinheiro.dataset.eventoConfigurado = 'true';
}

// ---------------- VALIDAÇÕES DE TRANSAÇÕES -------------------------

function validarTransacaoESeguir(event) {
    event.preventDefault();

    const inputValor = document.getElementById('valor-dinheiro');

    if (!inputValor) return;

    const valor = inputValor.value.trim();

    if (!valor || valor === 'R$ 0,00') {
        alert('Por favor, insira um valor válido');
        return;
    }

    console.log('Transação válida:', valor);

    fecharTela();
}


// ---------------- NOVA DESPESA -------------------------

