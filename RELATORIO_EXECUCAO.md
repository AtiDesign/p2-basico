# Relatório de Execução — Sistema de Apoio à Consulta de Regulamentos de Pós-Graduação via LLM e RAG

## 1. Delimitação do Projeto (Decisões Iniciais)
- **Domínio:** Normas e Regulamentos Acadêmicos de Pós-Graduação.
- **Tarefa Específica:** Responder a dúvidas pontuais de discentes e docentes sobre prazos, créditos, matrícula, trancamento e defesa, recusando perguntas sem respaldo documental ou fora de escopo.
- **Corpus de Referência:** *(Liste aqui os 2 ou 3 PDFs públicos escolhidos, ex.: Regimento Geral da Pós-Graduação 2025 e Calendário Acadêmico 2026)*.
- **Provedor e Modelo:** Ollama local — modelo `llama3.2` (3B).

## 2. Procedimentos de Reprodução
1. Instalar o Ollama (`ollama --version`) e baixar o modelo:
   ```bash
   ollama pull llama3.2