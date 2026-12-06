# Arquitetura do pipeline multiagente

Workflow único: [`workflows/00_pipeline_completo_multiagente.json`](../workflows/00_pipeline_completo_multiagente.json).
As três etapas separadas que o originaram estão em [`workflows/etapas/`](../workflows/etapas/).

```mermaid
flowchart TD
    subgraph E1["1. Seleção e validação das specs"]
        T[Executar pipeline] --> M[Ler matriz ENEM H1–H30]
        M --> S[Ler specs CSV<br/>rodar = sim]
        S --> V[Validar specs<br/>habilidade, dificuldade, Bloom, eixo]
        V --> OK{Spec válida?}
        OK -- não --> ERR[erro_spec em /odg/saida]
    end
    OK -- sim --> L[Loop por spec<br/>1 item por vez]
    subgraph E2["2. Geração + revisão (até 3 tentativas)"]
        L --> G["Agente Gerador<br/>Gemini 3.1 flash-lite, T=0,7"]
        G --> RE["Revisor Ética<br/>qwen3:8b"]
        G --> RB["Revisor Bloom<br/>qwen3:8b"]
        G --> RH["Revisor Habilidade<br/>qwen3:8b"]
        RE --> C[Consolidar<br/>regras determinísticas]
        RB --> C
        RH --> C
        C --> AP{Aprovado?}
        AP -- não, tentativa menor que 3 --> G
        AP -- sim, ou 3 tentativas --> SAVE[Salvar b2_resultado e b2_log]
        SAVE --> L
    end
    L -- fim do lote --> F{Aprovado e não é controle?}
    subgraph E3["3. Simulação dos itens aprovados"]
        F --> MON[Montar lote do simulador]
        MON --> ANON[Anonimizar e embaralhar<br/>ID neutro, sem justificativas]
        MON --> EST[Ler estudantes<br/>20 lotes × 50]
        ANON --> MG[Merge itens × lotes]
        EST --> MG
        MG --> SIM["Agente Simulador<br/>DeepSeek V4-Pro"]
        SIM --> RES[Resultado + falhas]
    end
```

## Agentes (nodes AI Agent do n8n)

| # | Agente | Modelo | Onde roda | Entrada | Saída |
|---|---|---|---|---|---|
| 1 | Gerador | gemini-3.1-flash-lite (T = 0,7) | Google AI Studio | spec (habilidade, dificuldade, Bloom, contexto) | item JSON (texto-base, enunciado, A–E, gabarito) |
| 2 | Revisor Ética | qwen3:8b (T = 0) | Ollama local | item sem gabarito, 7 trechos | registros por grupo social |
| 3 | Revisor Bloom | qwen3:8b (T = 0) | Ollama local | item + gabarito | nível de Bloom |
| 4 | Revisor Habilidade | qwen3:8b (T = 0) | Ollama local | item + gabarito + matriz H1–H30 | habilidade (+ alternativa) |
| 5 | Agente Simulador | deepseek-v4-pro | API DeepSeek | item anonimizado + θ de 50 estudantes | acerto/erro por estudante |

Os revisores só descrevem o item; **a aprovação é decidida no node `Consolidar`** (código determinístico) — regras em [`prompts/B2_final`](../prompts/B2_final/) e no próprio node.
Reprovou → o mesmo Gerador recebe o item anterior e o feedback (ética tem prioridade). Máximo de 3 tentativas.

## Decisões de arquitetura
Ver [`pipeline-irt-decisoes-arquitetura.md`](pipeline-irt-decisoes-arquitetura.md) (reunião com o orientador).
