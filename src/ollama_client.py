import time
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"


def consultar_ollama(pergunta: str, config: dict) -> dict:
    payload = {
        "model": config["model"],
        "messages": [
            {"role": "system", "content": config["system"]},
            {"role": "user", "content": pergunta}
        ],
        "stream": False,
        "options": config["options"]
    }

    if config.get("format"):
        payload["format"] = config["format"]

    inicio = time.perf_counter()
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=180)
        response.raise_for_status()
        latencia = round(time.perf_counter() - inicio, 3)
        dados = response.json()

        tokens_entrada = dados.get("prompt_eval_count", 0)
        tokens_saida = dados.get("eval_count", 0)

        return {
            "sucesso": True,
            "resposta": dados.get("message", {}).get("content", "").strip(),
            "latencia_seg": latencia,
            "tokens_entrada": tokens_entrada,
            "tokens_saida": tokens_saida,
            "tokens_total": tokens_entrada + tokens_saida,
            "erro": None
        }
    except requests.exceptions.ConnectionError:
        latencia = round(time.perf_counter() - inicio, 3)
        return {
            "sucesso": False,
            "resposta": None,
            "latencia_seg": latencia,
            "tokens_entrada": 0,
            "tokens_saida": 0,
            "tokens_total": 0,
            "erro": "Erro de conexão: verifique se o servidor do Ollama está em execução (ollama serve)."
        }
    except Exception as e:
        latencia = round(time.perf_counter() - inicio, 3)
        return {
            "sucesso": False,
            "resposta": None,
            "latencia_seg": latencia,
            "tokens_entrada": 0,
            "tokens_saida": 0,
            "tokens_total": 0,
            "erro": f"{type(e).__name__}: {str(e)}"
        }