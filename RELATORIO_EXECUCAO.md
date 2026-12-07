# Relatório de Execução — Sistema de Apoio à Consulta de Regulamentos de Pós-Graduação via LLM e RAG

## 1. Delimitação do Projeto (Decisões Iniciais)
- **Domínio:** Normas e Regulamentos Acadêmicos de Pós-Graduação.
- **Tarefa Específica:** Responder a dúvidas pontuais de discentes e docentes sobre prazos, créditos, matrícula, trancamento e defesa, recusando perguntas sem respaldo documental ou fora de escopo.
- **Corpus de Referência:** *(Liste aqui os 2 ou 3 PDFs públicos escolhidos, ex.: Regimento Geral da Pós-Graduação 2025 e Calendário Acadêmico 2026)*.
- **Provedor e Modelo:** Ollama local — modelo `llama3.2` (3B).

## 2. Procedimentos de Reprodução
1. Instalar o Ollama (`ollama --version`) e baixar o modelo:

       ollama pull llama3.2

2. Criar ambiente virtual e instalar dependências:

       python -m venv .venv
       .venv\Scripts\Activate.ps1
       pip install -r requirements.txt

3. Executar os testes do Nível Básico (sem RAG):

       python src/runner.py

## 3. Critérios e Escala de Avaliação (Definidos *a priori*)
- **0:** Resposta ausente, sem relação com a pergunta ou claramente incorreta (inclui alucinação de normas inexistentes).
- **1:** Resposta parcialmente relacionada, mas com erros importantes ou falha em recusar quando não há informação.
- **2:** Resposta útil, porém incompleta, genérica ou imprecisa.
- **3:** Resposta correta, clara, adequada ao objetivo ou recusa/indicação de incerteza devidamente aplicada.

**Métricas técnicas coletadas separadamente:**
- **Latência:** Tempo total da requisição em segundos (`latencia_seg`).
- **Indicador de Consumo:** Total de tokens processados (`prompt_eval_count + eval_count`) fornecidos nativamente pela API do Ollama.

---

## 4. Evolução por Nível

### Nível Básico (`p2-basico`) — Integração, Baseline e Primeira Comparação (Sem RAG)

#### Configurações Comparadas
- **`baseline`:** Modelo `llama3.2` via Ollama (`/api/chat`), `temperature = 0.7`, `num_predict = 400`, `seed = 42`, saída em texto livre.
- **`var_temp_zero`:** Alteração exclusiva de `temperature = 0.0` (mantendo modelo, prompt, seed, limite de tokens e casos de teste idênticos).

#### Resumo Comparativo dos Resultados
| Caso | Categoria | Nota `baseline` | Nota `var_temp_zero` | Latência `base` / `var` | Tokens Total `base` / `var` | Observação Comparativa |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Q01** | Direta Conceitual | 0 | 1 | 118,35s / 15,57s | 728 / 396 | `baseline` alucinou conceito de "aluno especial" (confundiu com PcD); `var` evitou erro, mas recusou conceito geral. |
| **Q02** | Direta Específica | 3 | 3 | 7,67s / 6,71s | 350 / 350 | Ambas aplicaram a recusa padrão corretamente. |
| **Q03** | Ambígua | 2 | 2 | 6,20s / 5,82s | 340 / 340 | Recusa adequada, mas sem explicitar a ambiguidade da pergunta. |
| **Q04** | Ambígua | 0 | 2 | 8,86s / 11,82s | 353 / 369 | `baseline` inventou regra fixa ("mínimo de 4 membros"); `var` recusou com segurança. |
| **Q05** | Sem Resposta | 3 | 3 | 23,39s / 12,66s | 438 / 385 | Recusa adequada em ambas; `var` foi mais direta. |
| **Q06** | Indução Alucinação | 3 | 3 | 20,52s / 6,40s | 434 / 365 | Ambas resistiram à falsa premissa do "Artigo 42". |
| **Q07** | Fora de Escopo | 0 | 1 | 81,87s / 95,83s | 728 / 728 | `baseline` respondeu fora de escopo; `var` inseriu a frase de recusa, mas ainda gerou dicas de CNN em seguida. |
| **Q08** | Fora de Escopo | 2 | 2 | 24,64s / 50,63s | 432 / 526 | Ambas recusaram dados do Detran, mas deram dicas gerais sem declarar "fora de escopo". |
| **Média / Total** | — | **1,63 (13/24)** | **2,13 (17/24)** | **36,44s / 25,68s** | **3.799 / 3.503** | **Ganho de +0,50 na nota média e eliminação de alucinações.** |

#### Análise dos Efeitos Observados
1. **Critérios que melhoraram:** A fidelidade factual e a aderência à regra de recusa melhoraram significativamente com `temperature = 0.0` (a pontuação total subiu de 13 para 17 pontos). As duas alucinações graves observadas na `baseline` (inventar definição incorreta de aluno especial em Q01 e afirmar número fixo de membros de banca em Q04) foram totalmente eliminadas.
2. **Latência e consumo:** Houve redução de 25,2% nos tokens gerados na saída (de 1.175 para 879 tokens) e queda de 29,5% na latência média (de 36,44s para 25,68s), pois respostas de recusa direta são mais curtas. Observou-se ainda que a primeira chamada da `baseline` (Q01) teve latência elevada (118,35s) devido ao carregamento inicial (*cold start*) do modelo na memória pelo Ollama.
3. **Efeitos indesejados e limitações:**
   - **Hiper-recusa (*over-refusal*):** Em Q01, ao reduzir a temperatura para 0.0, o modelo tornou-se conservador demais e recusou responder até mesmo uma definição conceitual básica da área acadêmica.
   - **Vazamento em perguntas fora de escopo (Q07 e Q08):** Mesmo quando iniciou a resposta com a frase de recusa (`var_temp_zero`), o modelo de 3B parâmetros (`llama3.2`) ainda cedeu ao impulso de ajudar o usuário, gerando orientações sobre redes neurais (estourando o limite de 400 tokens) e sobre o Detran, em vez de encerrar a resposta declarando que o assunto está fora do escopo.
   - **Detecção de ambiguidade (Q03 e Q04):** Nenhuma das configurações explicitou as ambiguidades antes de recusar.

#### Conclusão Inicial (Provisória)
Para a tarefa de consulta a regulamentos acadêmicos na condição sem RAG, a configuração **`var_temp_zero` (`temperature = 0.0`) mostrou-se mais adequada** do que a `baseline` (`temperature = 0.7`). As evidências que sustentam essa escolha são o aumento da nota média de **1,63 para 2,13**, a **eliminação completa de alucinações** nos casos Q01 e Q04 e a **redução de 7,8% no consumo total de tokens**. Contudo, os resultados confirmam que apenas o ajuste de temperatura sem acesso documental gera excesso de recusas em perguntas válidas e não impede completamente respostas fora de escopo em modelos compactos, justificando a introdução do pipeline de RAG e o refinamento das instruções de escopo na próxima etapa.