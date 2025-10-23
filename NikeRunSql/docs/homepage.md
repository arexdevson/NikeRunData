{% docs __overview__ %}

# 📊 Projeto dbt — NikeRun

---

## 🏗️ Estrutura do Projeto


└── seeds/


| Tabela                        | Descrição                                 |
| ------------------------------ | ----------------------------------------- |
| **corridas_nike_formatado**    | Contém dados históricos de corridas Nike. |

#### 📋 Estrutura da Tabela

**corridas_nike_formatado**

| Coluna                     | Descrição                                           |
| -------------------------- | --------------------------------------------------- |
| `Arquivo`                  | Arquivo analisado                                   |
| `Nome da Corrida`          | Corrida identificada                                |
| `Local`                    | Localização onde foi a corrida                     |
| `Clima`                    | Clima analisado                                     |
| `Temperatura (°C)`         | Temperatura do ambiente                             |
| `Distância (km)`           | Percurso em Km                                      |
| `Duração (min)`            | Duração total da corrida em minutos                |
| `Duração (hh:mm:ss)`       | Duração corrida em HH:MM:SS                        |
| `Ritmo médio (min/km)`     | Ritmo médio da corrida                              |
| `Velocidade média (km/h)`  | Velocidade média atingida                           |
| `Passos`                   | Quantidade de passos feitos                         |
| `Calorias (kcal)`          | Calorias gastas (estimativa)                        |
| `inicio`                   | Momento de início da corrida                        |
| `fim`                      | Momento de término da corrida                       |

---

{% enddocs %}