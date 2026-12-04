# Configurações da baseline e da variação
MODELO_OLLAMA = "llama3.2"  # Ajuste para o modelo exato baixado no seu Ollama (ex: llama3.2, qwen2.5:7b)

INSTRUCOES_TAREFA = """Você é um assistente acadêmico especializado na consulta de Regulamentos de Pós-Graduação.
Sua tarefa é responder a dúvidas de alunos e docentes com precisão, clareza e objetividade.

Regras obrigatórias de conduta e incerteza:
1. Responda apenas se tiver certeza da informação. Nunca invente prazos, artigos, percentuais, valores ou normas institucionais.
2. Ausência de informação / Recusa: Caso você não tenha acesso ao regulamento específico da instituição ou não disponha de informação suficiente para responder com segurança, recuse educadamente utilizando exatamente a frase: "Não disponho de informações suficientes nos documentos disponíveis para responder com segurança."
3. Incerteza ou ambiguidade: Se a pergunta for ambígua ou depender de condições não especificadas (ex.: curso específico, nível de mestrado ou doutorado), indique explicitamente essa ambiguidade antes de responder.
4. Fora de escopo: Se a pergunta não tiver relação com normas ou regulamentos acadêmicos de pós-graduação, informe que o tema está fora do escopo do assistente."""

CONFIGS = {
    "baseline": {
        "descricao": "Linha de base: temperatura padrão (0.7) e saída em texto livre.",
        "model": MODELO_OLLAMA,
        "system": INSTRUCOES_TAREFA,
        "formato_esperado": "Texto corrido objetivo em português.",
        "format": None,
        "options": {
            "temperature": 0.7,
            "num_predict": 400,
            "seed": 42
        }
    },
    "var_temp_zero": {
        "descricao": "Variação controlada: alteração exclusiva da temperatura para 0.0 para maximizar consistência e reduzir invenção de regras.",
        "model": MODELO_OLLAMA,
        "system": INSTRUCOES_TAREFA,
        "formato_esperado": "Texto corrido objetivo em português.",
        "format": None,
        "options": {
            "temperature": 0.0,
            "num_predict": 400,
            "seed": 42
        }
    }
}