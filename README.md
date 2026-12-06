# TCC — Pipeline multiagente para geração de itens do ENEM (Ciências Humanas)

Pipeline em **n8n** que gera itens de História e Geografia no padrão ENEM, revisa cada item com três agentes (ética, Bloom e habilidade) e simula o desempenho de estudantes sintéticos (TRI) nos itens aprovados.

Autor: Caio César Farias da Silva — UFRPE (Bacharelado em Sistemas de Informação).
Repositórios relacionados: `multiagentes-tri-enem` (PIBIC, simulador em Linguagens e Códigos).

## Workflow completo

`workflows/00_pipeline_completo_multiagente.json` reúne tudo em um só fluxo:

1. **Seleção** — lê a matriz ENEM (H1–H30) e a planilha de specs, valida cada spec.
2. **Geração + revisão** — Gerador → Revisores Ética, Bloom e Habilidade → `Consolidar` (até 3 tentativas, feedback volta ao mesmo Gerador).
3. **Simulação** — itens aprovados são anonimizados e enviados ao Agente Simulador (20 lotes × 50 estudantes).

Diagrama e tabela dos agentes: [`docs/arquitetura.md`](docs/arquitetura.md).

### Como rodar
1. Importar o JSON no n8n (Workflows → Import from file).
2. Configurar as credenciais (não estão no repositório): **Google Gemini (PaLM) API**, **Ollama** e **DeepSeek**.
3. No Ollama: `ollama pull qwen3:8b`. Com n8n em Docker, usar `http://host.docker.internal:11434` na credencial.
4. Montar a pasta de trabalho como `/odg` no container (no PC do autor, `D:\ODG`). O workflow lê `/odg/input agente gerador/specs_v4.csv` e `enem_matriz_ch_habilidades.csv` (cópias em `data/input_geracao/`), `/odg/batches_n8n.json` (`data/estudantes/`) e grava em `/odg/saida/`.
5. Executar. Para testar o simulador com poucas chamadas, ligar o node `Limit (teste)` (vem desligado).

> Só entram as linhas com `rodar = sim` na planilha de specs. Itens de controle (viés injetado) e itens cujo texto cita um código de habilidade não seguem para o simulador.

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `workflows/` | `00_pipeline_completo_multiagente.json` (geral); `etapas/` (lote, ciclo do item, simulador — os três originais); `historico/` (versões v1, B1, B2); `pibic_simulador_lc/` (workflows do PIBIC) |
| `prompts/` | System messages, templates e schemas extraídos dos workflows: `B2_final/` (versão usada), `simulador/`, `v1_gemma4_e2b/`, `B1_etica_v21/`; `pibic_simulador_lc/` e `rascunhos/` |
| `apendices/` | Apêndices LaTeX dos prompts (A Gerador, B Ética, C Bloom, D Habilidade, E Simulador) |
| `data/` | `input_geracao/` (matrizes e specs), `enem/` (itens e microdados 2020–2023), `estudantes/` (lotes de θ), `simulador_ch/` (itens de CH selecionados) |
| `notebooks/` | `simulador_ch/` (filtragem e validação em CH), `pibic_multiagentes_tri/` (notebooks do PIBIC), `colab_ollama_revisores/` |
| `resultados/` | `geracao_revisao/` (logs por tentativa, resultado por spec, rodadas anteriores, análise e quadros do TCC), `simulador/` (20 itens gerados + piloto de 6), `simulador_ch_validacao/`, `pibic_lc/` |
| `tabelas/` | Planilhas (benchmarks, métricas do simulador, outputs das LLMs) |
| `figuras/` | Figuras do PIBIC (habilidades simuladas, CCI) |
| `referencias/` | Artigo camera-ready, matriz de referência de CH |
| `docs/` | Arquitetura e decisões |

## Observações
- Os arquivos foram **copiados**; os originais continuam nas pastas de origem.
- `notebooks/pibic_multiagentes_tri/` é cópia do repositório `multiagentes-tri-enem` (sem o histórico git dele) mais notebooks que estavam só em `D:\ODG`.
- Credenciais, chaves e tokens não estão versionados (`.gitignore`).
