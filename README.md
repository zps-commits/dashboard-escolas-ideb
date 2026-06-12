# 🎓 Dashboard de Educação Brasileira — IDEB

Dashboard interativo em **Streamlit** para análise de escolas brasileiras:
IDEB (2021 e 2023), quantidade de alunos e infraestrutura escolar (internet e biblioteca).

## ✨ Funcionalidades

- **Filtros** na barra lateral: Região, UF, mínimo de alunos, Internet e Biblioteca
- **KPIs**: total de escolas, total de alunos, médias do IDEB 2021/2023, variação e % de infraestrutura
- **Gráficos interativos (Plotly)** organizados em abas:
  - IDEB 2023 por escola
  - Comparação IDEB 2021 × 2023
  - Média do IDEB por Região e por UF
  - Infraestrutura (internet e biblioteca)
- **Tabela completa** dos dados filtrados (expander)
- Tratamento de erro de arquivo ausente e de filtros sem resultado

## 🚀 Como rodar

```bash
# 1. Criar e ativar o ambiente virtual
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Executar o dashboard
streamlit run app.py
```

O app abre em `http://localhost:8501`.

## 📁 Estrutura

```
dashboard-escolas/
├── app.py            # Aplicação Streamlit
├── escolas.csv       # Base de dados das escolas
├── requirements.txt  # Dependências
└── README.md
```

## 🛠️ Tecnologias

- [Streamlit](https://streamlit.io/) — interface do dashboard
- [Pandas](https://pandas.pydata.org/) — manipulação dos dados
- [Plotly](https://plotly.com/python/) — gráficos interativos
