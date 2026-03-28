import streamlit as st
from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential
from azure.core.exceptions import HttpResponseError

st.set_page_config(
    page_title="Azure - Análise de Texto",
    page_icon="📝",
    layout="wide"
)

st.title("📝 Azure Cognitive Services — Análise de Texto")
st.markdown("Insira suas credenciais na barra lateral e experimente os recursos de PLN do Azure.")

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("🔑 Suas Credenciais Azure")
    endpoint = st.text_input(
        "Endpoint",
        placeholder="https://seu-recurso.cognitiveservices.azure.com/",
        help="Ex.: https://meu-texto.cognitiveservices.azure.com/"
    )
    api_key = st.text_input(
        "Chave de API",
        type="password",
        placeholder="Cole sua API Key aqui"
    )
    st.divider()
    st.caption("As credenciais não são armazenadas. Use as suas próprias chaves do Azure.")
    st.markdown(
        "[Como criar um recurso?](https://learn.microsoft.com/pt-br/azure/ai-services/language-service/quickstart)"
    )

# ── Helper ───────────────────────────────────────────────────────────────────
def get_client():
    if not endpoint or not api_key:
        st.error("⚠️ Preencha o Endpoint e a Chave de API na barra lateral.")
        st.stop()
    try:
        client = TextAnalyticsClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(api_key)
        )
        return client
    except Exception as e:
        st.error(f"Erro ao criar cliente: {e}")
        st.stop()

SENTIMENT_PT = {
    "positive": "😊 Positivo",
    "negative": "😠 Negativo",
    "neutral":  "😐 Neutro",
    "mixed":    "😕 Misto",
}

# ── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "💬 Sentimentos",
    "🔑 Frases-chave",
    "🌐 Idioma",
    "🏷️ Entidades",
    "🔒 Dados Pessoais (PII)",
])

# ── Tab 1: Sentiment ──────────────────────────────────────────────────────────
with tab1:
    st.subheader("Análise de Sentimentos")
    st.markdown("Detecta o sentimento geral do texto e de cada sentença.")

    text_input = st.text_area(
        "Texto para análise",
        height=160,
        placeholder="Ex.: Adorei o atendimento! Mas o produto demorou a chegar.",
        key="sentiment_text"
    )

    if st.button("Analisar Sentimento", key="btn_sentiment"):
        if not text_input.strip():
            st.warning("Digite um texto para analisar.")
        else:
            client = get_client()
            with st.spinner("Analisando..."):
                try:
                    results = client.analyze_sentiment([text_input], show_opinion_mining=True)
                    for doc in results:
                        if doc.is_error:
                            st.error(f"Erro: {doc.error.message}")
                            continue

                        st.markdown("### Resultado Geral")
                        c1, c2, c3, c4 = st.columns(4)
                        c1.metric("Sentimento", SENTIMENT_PT.get(doc.sentiment, doc.sentiment))
                        c2.metric("Positivo", f"{doc.confidence_scores.positive:.0%}")
                        c3.metric("Neutro",   f"{doc.confidence_scores.neutral:.0%}")
                        c4.metric("Negativo", f"{doc.confidence_scores.negative:.0%}")

                        st.markdown("### Por Sentença")
                        for sent in doc.sentences:
                            label = SENTIMENT_PT.get(sent.sentiment, sent.sentiment)
                            with st.expander(f"{label}  — *{sent.text[:80]}{'…' if len(sent.text)>80 else ''}*"):
                                col1, col2, col3 = st.columns(3)
                                col1.metric("Positivo", f"{sent.confidence_scores.positive:.0%}")
                                col2.metric("Neutro",   f"{sent.confidence_scores.neutral:.0%}")
                                col3.metric("Negativo", f"{sent.confidence_scores.negative:.0%}")

                                if sent.mined_opinions:
                                    st.markdown("**Opiniões detectadas:**")
                                    for opinion in sent.mined_opinions:
                                        target = opinion.target
                                        st.write(
                                            f"- **{target.text}** ({SENTIMENT_PT.get(target.sentiment, target.sentiment)}) "
                                            + ", ".join(a.text for a in opinion.assessments)
                                        )
                except HttpResponseError as e:
                    st.error(f"Erro da API: {e.message}")

# ── Tab 2: Key Phrases ────────────────────────────────────────────────────────
with tab2:
    st.subheader("Extração de Frases-chave")
    st.markdown("Identifica os termos mais relevantes do texto.")

    text_kp = st.text_area(
        "Texto para análise",
        height=160,
        placeholder="Ex.: A inteligência artificial está transformando a indústria de saúde no Brasil.",
        key="kp_text"
    )

    if st.button("Extrair Frases-chave", key="btn_kp"):
        if not text_kp.strip():
            st.warning("Digite um texto para analisar.")
        else:
            client = get_client()
            with st.spinner("Extraindo..."):
                try:
                    results = client.extract_key_phrases([text_kp])
                    for doc in results:
                        if doc.is_error:
                            st.error(f"Erro: {doc.error.message}")
                            continue
                        if doc.key_phrases:
                            st.success(f"**{len(doc.key_phrases)} frases-chave encontradas:**")
                            cols = st.columns(min(len(doc.key_phrases), 4))
                            for i, phrase in enumerate(doc.key_phrases):
                                cols[i % 4].markdown(f"🔹 `{phrase}`")
                        else:
                            st.info("Nenhuma frase-chave encontrada.")
                except HttpResponseError as e:
                    st.error(f"Erro da API: {e.message}")

# ── Tab 3: Language Detection ─────────────────────────────────────────────────
with tab3:
    st.subheader("Detecção de Idioma")
    st.markdown("Identifica o idioma principal do texto.")

    text_lang = st.text_area(
        "Texto para análise",
        height=160,
        placeholder="Digite qualquer texto em qualquer idioma...",
        key="lang_text"
    )

    if st.button("Detectar Idioma", key="btn_lang"):
        if not text_lang.strip():
            st.warning("Digite um texto para analisar.")
        else:
            client = get_client()
            with st.spinner("Detectando..."):
                try:
                    results = client.detect_language([text_lang])
                    for doc in results:
                        if doc.is_error:
                            st.error(f"Erro: {doc.error.message}")
                            continue
                        lang = doc.primary_language
                        col1, col2, col3 = st.columns(3)
                        col1.metric("Idioma", lang.name)
                        col2.metric("Código ISO", lang.iso6391_name)
                        col3.metric("Confiança", f"{lang.confidence_score:.0%}")
                except HttpResponseError as e:
                    st.error(f"Erro da API: {e.message}")

# ── Tab 4: Entities ───────────────────────────────────────────────────────────
with tab4:
    st.subheader("Reconhecimento de Entidades (NER)")
    st.markdown("Identifica pessoas, locais, organizações, datas e mais.")

    text_ner = st.text_area(
        "Texto para análise",
        height=160,
        placeholder="Ex.: Elon Musk fundou a SpaceX em 2002 em Hawthorne, Califórnia.",
        key="ner_text"
    )

    if st.button("Reconhecer Entidades", key="btn_ner"):
        if not text_ner.strip():
            st.warning("Digite um texto para analisar.")
        else:
            client = get_client()
            with st.spinner("Reconhecendo..."):
                try:
                    results = client.recognize_entities([text_ner])
                    for doc in results:
                        if doc.is_error:
                            st.error(f"Erro: {doc.error.message}")
                            continue
                        if doc.entities:
                            import pandas as pd
                            data = [
                                {
                                    "Entidade": e.text,
                                    "Categoria": e.category,
                                    "Subcategoria": e.subcategory or "—",
                                    "Confiança": f"{e.confidence_score:.0%}",
                                }
                                for e in doc.entities
                            ]
                            st.dataframe(pd.DataFrame(data), use_container_width=True)
                        else:
                            st.info("Nenhuma entidade reconhecida.")
                except HttpResponseError as e:
                    st.error(f"Erro da API: {e.message}")

# ── Tab 5: PII ────────────────────────────────────────────────────────────────
with tab5:
    st.subheader("Detecção de Dados Pessoais (PII)")
    st.markdown("Identifica e pode redactar informações sensíveis como CPF, e-mail, telefone, etc.")

    text_pii = st.text_area(
        "Texto para análise",
        height=160,
        placeholder="Ex.: Meu e-mail é joao@email.com e meu CPF é 123.456.789-00.",
        key="pii_text"
    )
    redact = st.checkbox("Mostrar texto com dados redigidos", value=True)

    if st.button("Detectar PII", key="btn_pii"):
        if not text_pii.strip():
            st.warning("Digite um texto para analisar.")
        else:
            client = get_client()
            with st.spinner("Analisando..."):
                try:
                    results = client.recognize_pii_entities([text_pii], language="pt")
                    for doc in results:
                        if doc.is_error:
                            st.error(f"Erro: {doc.error.message}")
                            continue
                        if doc.entities:
                            import pandas as pd
                            data = [
                                {
                                    "Dado detectado": e.text,
                                    "Categoria": e.category,
                                    "Confiança": f"{e.confidence_score:.0%}",
                                }
                                for e in doc.entities
                            ]
                            st.dataframe(pd.DataFrame(data), use_container_width=True)
                            if redact:
                                st.markdown("**Texto redigido:**")
                                st.info(doc.redacted_text)
                        else:
                            st.success("Nenhum dado pessoal detectado.")
                except HttpResponseError as e:
                    st.error(f"Erro da API: {e.message}")
