import os
import json
import pandas as pd

def tratar_dados():
    # Caminho da pasta onde estão os JSONs
    pasta_json = r"C:\Users\User\.vscode\Py\NikeRun\activities"

    dados = []

    for arquivo in os.listdir(pasta_json):
        if arquivo.endswith(".json"):
            caminho_arquivo = os.path.join(pasta_json, arquivo)
            try:
                with open(caminho_arquivo, "r", encoding="utf-8") as f:
                    conteudo = json.load(f)
            except Exception as e:
                print(f"⚠️ Erro ao ler {arquivo}: {e}")
                continue
            
            # Coleta informações principais
            run_id = conteudo.get("id")
            start = conteudo.get("start_epoch_ms")
            end = conteudo.get("end_epoch_ms")
            duracao_ms = conteudo.get("active_duration_ms")
            tags = conteudo.get("tags", {})
            summaries = conteudo.get("summaries", [])
            
            # Cria um dicionário base
            info = {
                "arquivo": arquivo,
                "id_corrida": run_id,
                "inicio": start,
                "fim": end,
                "duracao_ms": duracao_ms,
                "nome": tags.get("com.nike.name"),
                "local": tags.get("location"),
                "temperatura": tags.get("com.nike.temperature"),
                "clima": tags.get("com.nike.weather"),
            }
            
            # Adiciona métricas resumidas (steps, distance, calories, pace, etc.)
            for resumo in summaries:
                metric = resumo.get("metric")
                value = resumo.get("value")
                summary_type = resumo.get("summary")
                chave = f"{metric}_{summary_type}"
                info[chave] = value
            
            dados.append(info)

    # Cria DataFrame
    df = pd.DataFrame(dados)

    # Converter timestamps e manter só a data
    df["inicio"] = pd.to_datetime(df["inicio"], unit="ms", errors="coerce")
    df["fim"] = pd.to_datetime(df["fim"], unit="ms", errors="coerce")
    df["inicio"] = df["inicio"].dt.date
    df["fim"] = df["fim"].dt.date

    # Adicionar coluna de dia da semana (em português)
    dias_semana = {
        0: "Segunda-feira",
        1: "Terça-feira",
        2: "Quarta-feira",
        3: "Quinta-feira",
        4: "Sexta-feira",
        5: "Sábado",
        6: "Domingo"
    }
    df["Dia da Semana"] = pd.to_datetime(df["inicio"]).dt.weekday.map(dias_semana)

    # Calcular duração em minutos e hh:mm:ss
    df["duracao_min"] = (df["duracao_ms"] / 60000).round(2)
    df["duracao_hhmmss"] = pd.to_timedelta(df["duracao_ms"], unit="ms")

    # Arredondar valores numéricos (convertendo antes)
    colunas_num = [
        "nikefuel_total", "calories_total", "distance_total", "steps_total",
        "nikefuel_mean", "pace_mean", "speed_mean", "temperatura"
    ]
    for c in colunas_num:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").round(2)

    # Renomear colunas
    df = df.rename(columns={
        "arquivo": "Arquivo",
        "nome": "Nome da Corrida",
        "local": "Local",
        "temperatura": "Temperatura (°C)",
        "clima": "Clima",
        "calories_total": "Calorias (kcal)",
        "distance_total": "Distância (km)",
        "steps_total": "Passos",
        "pace_mean": "Ritmo médio (min/km)",
        "speed_mean": "Velocidade média (km/h)",
        "duracao_min": "Duração (min)",
        "duracao_hhmmss": "Duração (hh:mm:ss)",
    })

    # Reorganizar colunas
    ordem = [
        "Arquivo", "Nome da Corrida", "Dia da Semana", "inicio", "fim", 
        "Local", "Clima", "Temperatura (°C)",
        "Distância (km)", "Duração (min)", "Duração (hh:mm:ss)",
        "Ritmo médio (min/km)", "Velocidade média (km/h)",
        "Passos", "Calorias (kcal)"
    ]
    df = df[[c for c in ordem if c in df.columns]]

    # Salvar em CSV
    saida = rf"C:\Users\User\.vscode\Py\NikeRun\NikeRunSql\seeds\corridas_nike_formatado.csv"
    df.to_csv(saida, index=False, encoding="utf-8-sig")

    print(f"✅ Arquivo salvo com sucesso em: {saida}")
    print(df.head())

    return df
