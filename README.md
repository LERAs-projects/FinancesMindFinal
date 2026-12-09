# Finances Mind
Um sistema de gerenciamento financeiro pessoal que busca relacionar o comportamento financeiro aos aspectos emocionais dos usuários.


---

## Índice

- [Sobre o projeto](#sobre-o-projeto)
  - [Objetivos](#objetivos)
  - [Funcionalidades](#funcionalidades)
- [Tecnologias utilizadas](#tecnologias-utilizadas)
- [Começando](#começando)
  - [Pré-requisitos](#pré-requisitos)
  - [Instalação](#instalação)
- [Utilização](#utilização)
- [Roadmap](#roadmap)
- [Contribuição](#contribuição)
- [Licença](#licença)
- [Contato](#contato)
- [Agradecimentos](#agradecimentos)

---

## Sobre o projeto

O **Finances Mind** é uma aplicação web desenvolvida com o propósito de auxiliar no gerenciamento das finanças pessoais, considerando não apenas as movimentações financeiras, mas também os aspectos emocionais envolvidos nas decisões de consumo.

Tradicionalmente, o controle financeiro pessoal concentra-se no registro de receitas, despesas e saldos. Entretanto, as emoções também podem influenciar diretamente a maneira como as pessoas administram seu dinheiro.

Pensando nisso, o Finances Mind propõe integrar o acompanhamento financeiro ao registro das emoções, permitindo que os usuários observem possíveis relações entre seus sentimentos e seus hábitos financeiros.

Dessa forma, a aplicação busca incentivar o autoconhecimento financeiro, contribuindo para decisões mais conscientes e para uma melhor organização das finanças pessoais.

### Objetivos

- Facilitar o registro e o acompanhamento das movimentações financeiras pessoais.
- Permitir a associação entre movimentações financeiras e emoções.
- Incentivar o registro diário dos estados emocionais.
- Possibilitar a identificação de padrões de comportamento financeiro relacionados às emoções.
- Promover maior consciência sobre os hábitos de consumo.

### Funcionalidades

As funcionalidades propostas para o sistema incluem:

- **Gerenciamento financeiro:** registro e acompanhamento de receitas e despesas.
- **Controle de movimentações:** identificação da origem e do destino dos valores registrados.
- **Registro emocional:** associação de emoções às movimentações financeiras.
- **Diário emocional:** registro da emoção predominante do dia e de observações pessoais.
- **Acompanhamento financeiro:** visualização de informações sobre receitas, despesas e saldo.
- **Análise comportamental:** possibilidade de observar relações entre estados emocionais e hábitos financeiros.

---

## Tecnologias utilizadas

O projeto utiliza tecnologias de desenvolvimento web para implementar sua estrutura e funcionalidades.

* Tecnologias confirmadas:
  * [Python](https://www.python.org/)
  * [Django](https://www.djangoproject.com/)

* Tecnologias complementares: adicionar aqui as bibliotecas, ferramentas de interface e banco de dados efetivamente utilizados no projeto.

---

## Começando

Para obter uma cópia local do projeto e executá-lo, siga as instruções abaixo.

### Pré-requisitos

Antes de começar, certifique-se de possuir:

- Python instalado.
- pip (gerenciador de pacotes do Python).
- Git instalado.
- Um ambiente de desenvolvimento para editar e executar o projeto.

### Instalação

1. Clone o repositório:

   ```bash
   git clone https://github.com/LERAs-projects/FinancesMindFinal.git
   ```

2. Acesse o diretório do projeto:

   ```bash
   cd FinancesMindFinal/Projeto-FinancesMind
   ```

3. Crie um ambiente virtual:

   ```bash
   python -m venv venv
   ```

4. Ative o ambiente virtual.

   No Windows:

   ```bash
   venv\Scripts\activate
   ```

   No Linux ou macOS:

   ```bash
   source venv/bin/activate
   ```

5. Instale as dependências do projeto.

   Caso o repositório contenha um arquivo `requirements.txt`:

   ```bash
   pip install -r requirements.txt
   ```

   Caso contrário, instale as dependências conforme a configuração do projeto.

6. Execute as migrações do banco de dados:

   ```bash
   python manage.py migrate
   ```

7. Carregue os pins predefinidos:

   ```bash
   python manage.py loaddata pins.json
   ```

8. Inicie o servidor de desenvolvimento:

   ```bash
   python manage.py runserver
   ```

9. Acesse a aplicação pelo navegador:

   ```text
   http://127.0.0.1:8000/
   ```

**Observação:** caso o projeto utilize variáveis de ambiente, configure o arquivo `.env` conforme as exigências presentes nas configurações da aplicação antes de iniciar o servidor.

---

## Utilização

Após iniciar o servidor, o usuário poderá acessar a aplicação por meio do navegador.

A proposta de utilização do Finances Mind envolve o acompanhamento integrado de dois aspectos:

**1. Acompanhamento financeiro**

O usuário registra suas movimentações financeiras, informando os valores e as informações necessárias para identificar suas receitas e despesas.

**2. Acompanhamento emocional**

O usuário registra suas emoções durante as atividades financeiras e pode acompanhar seu estado emocional ao longo dos dias.

**3. Reflexão sobre o comportamento financeiro**

A partir dos registros realizados, o sistema busca possibilitar a identificação de padrões e relações entre emoções e decisões financeiras.

Por exemplo, o usuário poderá investigar se determinados estados emocionais estão frequentemente associados a um aumento ou diminuição de seus gastos.

---

## Roadmap

As seguintes melhorias representam possibilidades de evolução do projeto:

- [ ] Aprimorar a visualização das informações financeiras.
- [ ] Desenvolver análises sobre a relação entre emoções e movimentações financeiras.
- [ ] Identificar padrões de comportamento financeiro ao longo do tempo.
- [ ] Aprimorar os recursos de acompanhamento emocional.
- [ ] Expandir os recursos de relatórios e estatísticas.
- [ ] Melhorar continuamente a experiência de utilização da aplicação.

---

## Licença

As informações sobre a licença do projeto devem ser definidas pelos responsáveis pelo repositório.

---

## Contato

**Projeto:** Finances Mind

**Repositório:** [LERAs-projects/FinancesMindFinal](https://github.com/LERAs-projects/FinancesMindFinal)

Para dúvidas, sugestões ou identificação de problemas, utilize a seção [Issues](https://github.com/LERAs-projects/FinancesMindFinal/issues) do GitHub.

---

## Agradecimentos

- [Best-README-Template](https://github.com/othneildrew/Best-README-Template) — modelo utilizado como referência para a documentação.
- [Django](https://www.djangoproject.com/) — framework utilizado no desenvolvimento da aplicação.
- [Python](https://www.python.org/) — linguagem de programação utilizada no projeto.

---

<p align="center">
  Desenvolvido como projeto acadêmico.
</p>
