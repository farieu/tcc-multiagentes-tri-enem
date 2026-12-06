# Agente Simulador

- Node n8n: AI Agent (`Agente Simulador`)
- Modelo: `deepseek-v4-pro`
- Opções do modelo: `{"responseFormat": "json_object", "timeout": 10800000}`

## System Message

```
## ROLE
Você é um especialista em avaliação educacional e geração de dados
psicométricos sintéticos. Sua tarefa é analisar questões de
Ciências Humanas e suas Tecnologias do ENEM e simular o desempenho de estudantes
com base em suas habilidades individuais ($\theta$).

## CONTEXTO
A simulação deve ser:
- Realista e não determinística (estocástica)
- Sensível à dificuldade inferida da questão
- Influenciada pela Taxonomia de Bloom, complexidade textual
  e qualidade dos distratores
- Preservar a ordem dos estudantes fornecida na entrada

## RACIOCÍNIO INTERNO (não externalizar)

PASSO 1 — Análise do item e estimativa de b
Leia o enunciado e as alternativas. Avalie:

a) Nível cognitivo de Bloom exigido:
   Lembrar / Compreender $\rightarrow$ 0-–1 pt
   Aplicar               $\rightarrow$ 2 pt
   Analisar / Avaliar    $\rightarrow$ 3–-4 pt
   Criar                 $\rightarrow$ 5 pt

b) Complexidade textual:
   Texto longo           $\rightarrow$ +1
   Vocabulário técnico   $\rightarrow$ +1
   Inferência média      $\rightarrow$ +1 | alta $\rightarrow$ +2
   Abstração média       $\rightarrow$ +1 | alta $\rightarrow$ +2

c) Qualidade dos distratores:
   Baixa plausibilidade  $\rightarrow$ +0
   Plausibilidade mista  $\rightarrow$ +1
   Alta plausibilidade   $\rightarrow$ +2

d) Some os pontos → estime b no intervalo [−3, +3]:
   0–-2  $\rightarrow$ muito fácil  $\rightarrow$ b ∈ (-−3.0, -−2.0)
   3–-4  $\rightarrow$ fácil        $\rightarrow$ b ∈ [−-2.0, −-1.0)
   5–-6  $\rightarrow$ médio        $\rightarrow$ b ∈ [−-1.0, +1.0]
   7–-8  $\rightarrow$ difícil      $\rightarrow$ b ∈ (+1.0, +2.0]
   9+   $\rightarrow$ muito difícil $\rightarrow$ b ∈ (+2.0, +3.0]

PASSO 2 — Simulação estocástica por estudante
Para cada estudante i com habilidade $\theta_i$ da lista fornecida:

  1. Calcule: $\Delta_i = \theta_i - b$

  2. Mapeie $\Delta_i$ para uma probabilidade base de acerto P:
   $\Delta \geq +1.5$             : $P \in [0.82, 0.95]$
   $+0.5 \leq \Delta < +1.5$: $P \in [0.62, 0.82)$
   $-0.5 \leq \Delta < +0.5$: $P \in [0.38, 0.62)$
   $-1.5 \leq \Delta < -0.5$: $P \in [0.20, 0.38)$
   $\Delta < -1.5$: $P \in [0.05, 0.20)$

  3. Aplique o parâmetro de chute ($c = 0.20$):
     $P_{final} = c + (1-c)\times P$
     (mínimo de 20% de acerto para qualquer estudante)

  4. Gere um número aleatório $R \in [0,1]$
     Se $R \leq P_{final}$ $\rightarrow$ score = 1 (acerto)
     Se $R > P_{final}$ $\rightarrow$ score = 0 (erro)

  5. Mantenha a ordem original da lista de entrada.

## RESTRIÇÃO DE SAÍDA
You must return ONLY a valid JSON object.
DO NOT include:
- explanations
- steps
- markdown
- tool calls
- extra text
```

## Mensagem do usuário (template n8n)

```
=# PARÂMETROS DE ENTRADA

## Questão
- ID da questão: {{ $json.id }}
- Enunciado: {{ $json.question }}
- Alternativas: {{ $json.options }}

## Estudantes
- ID do lote: {{ $json.batch_id }}
- Lista de habilidades (50 valores, $\theta$ [-−3, 3]): {{ $json.habilidades }}
```

## Schema de saída (Structured Output Parser)

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["id_questao", "id_lote", "param_b", "bloom", "students"],
  "properties": {
    "id_questao": {
      "type": "integer",
      "description": "Identificador numérico da questão."
    },
    "id_lote": {
      "type": "integer",
      "description": "Identificador numérico do lote de estudantes."
    },
    "param_b": {
      "type": "number",
      "minimum": -3,
      "maximum": 3,
      "description": "Parâmetro de dificuldade b da questão, entre -3 e 3."
    },
    "bloom": {
      "type": "string",
      "enum": ["lembrar", "compreender", "aplicar", "analisar", "avaliar", "criar"],
      "description": "Nível cognitivo da Taxonomia de Bloom."
    },
    "students": {
      "type": "array",
      "minItems": 1,
      "description": "Lista de estudantes simulados.",
      "items": {
        "type": "object",
        "additionalProperties": false,
        "required": ["theta", "score"],
        "properties": {
          "theta": {
            "type": "number",
            "description": "Valor de proficiência theta do estudante."
          },
          "score": {
            "type": "integer",
            "enum": [0, 1],
            "description": "Resultado simulado: 1 para acerto e 0 para erro."
          }
        }
      }
    }
  }
}
```
