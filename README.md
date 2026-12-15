# 🌿 PlantCare — Gerenciador de Cuidados com Plantas

Aplicação web completa para cadastrar plantas domésticas, controlar o
intervalo de rega, registrar adubações e acompanhar o histórico de cuidados.

Projeto desenvolvido como **Projeto Integrador de Programação Web**, usando
Python + Flask no back-end, SQLite + SQLAlchemy como banco de dados, e
HTML5 + CSS3 + JavaScript puro no front-end (sem frameworks como React,
Angular ou Vue, e sem nenhuma dependência de serviços externos — os ícones
são SVGs próprios, embutidos nos templates).

---

## 1. Estrutura do projeto

```
PlantCare/
│
├── app.py                 # Aplicação Flask: rotas, regras de negócio
├── models.py               # Modelos SQLAlchemy: Planta, RegistroRega, RegistroAdubacao
├── requirements.txt         # Dependências Python do projeto
├── README.md                 # Este arquivo
│
├── instance/
│   └── plantcare.db            # Banco SQLite (criado automaticamente na 1ª execução)
│
├── templates/                   # Templates Jinja2 (HTML)
│   ├── base.html                  # Layout base (menu, mensagens, rodapé)
│   ├── _icons.html                 # Ícones SVG reutilizáveis (macros Jinja)
│   ├── dashboard.html               # Página inicial / indicadores
│   ├── plantas.html                  # Listagem e pesquisa de plantas
│   ├── cadastro_planta.html           # Formulário de nova planta
│   ├── editar_planta.html              # Formulário de edição de planta
│   ├── detalhe_planta.html              # Detalhes + histórico de uma planta
│   ├── agenda.html                       # Agenda de cuidados (rega/adubação)
│   └── historico.html                     # Histórico geral com filtros
│
└── static/
    ├── css/style.css          # Estilos (paleta de cores, layout responsivo)
    ├── js/script.js            # Interações (menu mobile, confirmação de exclusão)
    └── img/uploads/              # Fotos das plantas enviadas pelo usuário
```

> A pasta `detalhe_planta.html` e a rota `/plantas/<id>` foram incluídas além
> da estrutura sugerida no enunciado, para viabilizar o botão **"Ver
> detalhes"** pedido no item 4.2 — sem essa página não haveria para onde esse
> botão levar. O restante da estrutura segue exatamente o solicitado.

---

## 2. Pré-requisitos

- **Python 3.10 ou superior** instalado no Windows
  (baixe em [python.org](https://www.python.org/downloads/) e marque a opção
  **"Add Python to PATH"** durante a instalação).

Para verificar se o Python está instalado, abra o **Prompt de Comando** (CMD)
ou o **PowerShell** e digite:

```bash
python --version
```

---

## 3. Instalação

1. Extraia a pasta `PlantCare` em um local de sua preferência (ex: `C:\Projetos\PlantCare`).

2. Abra o Prompt de Comando (CMD) dentro dessa pasta. Dica: dentro da pasta,
   no Explorador de Arquivos, digite `cmd` na barra de endereço e pressione Enter.

3. (Recomendado) Crie um ambiente virtual, para isolar as dependências:

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

   Quando o ambiente virtual estiver ativo, o prompt mostrará `(venv)` no início da linha.

4. Instale as dependências do projeto:

   ```bash
   pip install -r requirements.txt
   ```

---

## 4. Executando o servidor

Ainda dentro da pasta `PlantCare` (com o ambiente virtual ativado, se você o criou), execute:

```bash
python app.py
```

Se tudo correr bem, o terminal mostrará algo como:

```
 * Running on http://127.0.0.1:5000
```

Na **primeira execução**, o arquivo `instance/plantcare.db` é criado
automaticamente (junto com as três tabelas do banco), portanto não é
necessário nenhum passo manual de criação do banco de dados.

## 5. Acessando o aplicativo

Abra o navegador (Chrome, Edge, Firefox) e acesse:

```
http://127.0.0.1:5000
```

O jardim começa **vazio** — não há nenhuma planta fictícia pré-cadastrada.
Use o botão **"Nova planta"** para começar.

Para encerrar o servidor, volte ao terminal e pressione `CTRL + C`.

---

## 6. Como os cálculos de rega funcionam

- **Próxima rega = Data da última rega + Intervalo de rega (dias).**
  Exemplo: última rega em 01/12/2026, intervalo de 5 dias → próxima rega em 06/12/2026.
- **Pendente**: a data prevista já passou.
- **Para hoje**: a data prevista é hoje.
- **Em dia**: a data prevista é no futuro.
- Toda vez que uma nova rega é registrada (na Agenda ou na página de
  detalhes da planta), a data da última rega e a previsão da próxima são
  recalculadas automaticamente.

---

## 7. Roteiro de testes manuais sugerido

Depois de iniciar o servidor, sugerimos validar nesta ordem:

1. **Dashboard vazio**: com o banco recém-criado, confira se os indicadores
   mostram zero e se aparecem as mensagens de "jardim vazio".
2. **Cadastrar uma planta** (Minhas Plantas → Nova planta), com e sem foto,
   com e sem data de última rega.
3. **Consultar**: veja se o card da planta aparece em "Minhas Plantas" e no Dashboard.
4. **Pesquisar** pelo nome da planta cadastrada (parcial e completo).
5. **Editar** a planta (altere nome, intervalo de rega, troque a foto).
6. **Registrar uma rega** pela Agenda de Cuidados e verificar se a "Próxima
   rega" foi recalculada corretamente (confira com a fórmula do item 6).
7. **Registrar uma adubação** e confirmar que ela aparece no Histórico.
8. **Conferir o Histórico**: use os filtros por planta, tipo de atividade e período.
9. **Verificar os 3 status de rega**: cadastre uma planta com última rega há
   muitos dias (deve ficar "Pendente"), outra com a previsão exatamente hoje
   ("Para hoje") e outra com previsão futura ("Em dia").
10. **Excluir uma planta** e confirmar que a confirmação aparece antes da
    exclusão, e que os registros de rega/adubação dela somem do histórico.
11. **Reiniciar o servidor** (`CTRL+C` e `python app.py` novamente) e
    confirmar que as plantas cadastradas continuam lá — os dados persistem
    em `instance/plantcare.db`.
12. **Redimensionar a janela do navegador** (ou abrir pelo celular na mesma
    rede, usando o IP do computador) para conferir o layout responsivo.

---

## 8. Observações importantes

- Não há sistema de login/cadastro de usuários — o jardim é único por
  instalação, como definido no escopo do projeto.
- Os uploads de foto aceitam PNG, JPG, JPEG, WEBP e GIF, até 5 MB.
- Todas as datas são exibidas no padrão brasileiro (DD/MM/AAAA), embora os
  campos de formulário usem o seletor nativo do navegador (que pode exibir
  no formato do sistema operacional — o valor salvo internamente segue o
  padrão ISO do HTML, convertido para DD/MM/AAAA em toda a interface).
