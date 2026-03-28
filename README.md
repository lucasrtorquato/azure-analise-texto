# 📝 Azure Cognitive Services — Análise de Texto

Aplicação Streamlit para explorar os recursos de PLN (Processamento de Linguagem Natural) do **Azure AI Language Service**.

## Funcionalidades

| Aba | O que faz |
|-----|-----------|
| 💬 Sentimentos | Detecta sentimento positivo, negativo, neutro ou misto por sentença, com mineração de opiniões |
| 🔑 Frases-chave | Extrai os termos mais relevantes do texto |
| 🌐 Idioma | Identifica o idioma com código ISO e confiança |
| 🏷️ Entidades (NER) | Reconhece pessoas, locais, organizações, datas e mais |
| 🔒 PII | Detecta e redige dados pessoais sensíveis (e-mail, CPF, telefone…) |

## Como usar

1. Acesse a aplicação no Streamlit Cloud (link acima)
2. Na **barra lateral**, insira:
   - **Endpoint** do seu recurso Azure (ex.: `https://meu-recurso.cognitiveservices.azure.com/`)
   - **Chave de API** do recurso
3. Escolha uma aba e insira o texto desejado
4. Clique no botão de análise

> As credenciais **não são armazenadas** — cada aluno usa as suas próprias.

## Criar um recurso Azure

1. Acesse o [Portal Azure](https://portal.azure.com)
2. Crie um recurso **"Language Service"** (Azure AI Language)
3. Anote o **Endpoint** e a **Key 1** em *Chaves e Ponto de Extremidade*

## Executar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Dependências

```
streamlit
azure-ai-textanalytics
azure-core
pandas
```
