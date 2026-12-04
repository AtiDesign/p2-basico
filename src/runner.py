import csv
import json
from datetime import datetime
from pathlib import Path
from configs import CONFIGS
from ollama_client import consultar_ollama

BASE_DIR = Path(__file__).resolve().parent.parent
CAMINHO_CASOS = BASE_DIR / "data" / "casos_teste.json"
DIR_OUTPUTS = BASE_DIR / "outputs"


def carregar_casos() -> list:
    with open(CAMINHO_CASOS, "r", encoding="utf-8") as f:
        return json.load(f)


def executar_experimento():
    DIR_OUTPUTS.mkdir(parents=True, exist_ok=True)
    casos = carregar_casos()
    registros = []

    print(f"Iniciando execução de {len(casos)} casos em {len(CONFIGS)} configurações...\n")

    for nome_config, config in CONFIGS.items():
        print(f"=== Configuração: {nome_config} (Modelo: {config['model']}) ===")
        for caso in casos:
            id_caso = caso["id_caso"]
            pergunta = caso["pergunta"]
            print(f"  -> Executando {id_caso} ({caso['categoria']})...", end=" ", flush=True)

            resultado = consultar_ollama(pergunta, config)
            data_execucao = datetime.now().isoformat(timespec="seconds")

            registro = {
                "id_caso": id_caso,
                "categoria": caso["categoria"],
                "pergunta": pergunta,
                "referencia_esperada": caso["referencia_esperada"],
                "configuracao": nome_config,
                "modelo": config["model"],
                "data": data_execucao,
                "parametros": config["options"],
                "resposta_produzida": resultado["resposta"],
                "latencia_seg": resultado["latencia_seg"],
                "indicador_consumo": "tokens (prompt_eval_count + eval_count)",
                "tokens_entrada": resultado["tokens_entrada"],
                "tokens_saida": resultado["tokens_saida"],
                "tokens_total": resultado["tokens_total"],
                "erro": resultado["erro"],
                "nota_avaliacao": None,
                "observacao_comparativa": ""
            }
            registros.append(registro)

            status = f"OK ({resultado['latencia_seg']}s | {resultado['tokens_total']} tokens)" if resultado["sucesso"] else f"ERRO: {resultado['erro']}"
            print(status)
        print()

    # Salva log completo em JSON
    caminho_json = DIR_OUTPUTS / "execucoes_basico.json"
    with open(caminho_json, "w", encoding="utf-8") as f:
        json.dump(registros, f, ensure_ascii=False, indent=2)

    # Salva CSV para preenchimento das notas e comparação lado a lado
    caminho_csv = DIR_OUTPUTS / "tabela_comparativa.csv"
    campos_csv = [
        "id_caso", "categoria", "configuracao", "modelo", "data", "parametros",
        "latencia_seg", "indicador_consumo", "tokens_entrada", "tokens_saida", "tokens_total",
        "erro", "pergunta", "referencia_esperada", "resposta_produzida",
        "nota_avaliacao", "observacao_comparativa"
    ]
    with open(caminho_csv, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=campos_csv, delimiter=";", extrasaction="ignore")
        writer.writeheader()
        for reg in registros:
            linha = reg.copy()
            linha["parametros"] = json.dumps(reg["parametros"], ensure_ascii=False)
            writer.writerow(linha)

    print(f"Concluído! Resultados salvos em:\n - {caminho_json}\n - {caminho_csv}")


if __name__ == "__main__":
    executar_experimento()