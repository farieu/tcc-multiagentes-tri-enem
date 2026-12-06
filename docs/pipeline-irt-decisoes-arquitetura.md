# Pipeline Multi-Agente de Geração de Itens — Decisões de Arquitetura

*Notas da reunião com o orientador, a partir de transcrição de áudio.*

> **Contexto de implementação:** todo o pipeline está sendo construído em **n8n** (agentes como nodes do tipo AI Agent, SLMs e LLMs integrados via esses nodes). Ao ajudar com esse projeto, considerar sempre essa stack — sugestões de arquitetura, prompts e fluxo devem ser pensadas em termos de nodes/workflows do n8n, não como código solto ou outro orquestrador.

## 1. Estrutura geral do pipeline

- **Um agente por critério de validação** (ética, taxonomia de Bloom, dificuldade etc.) — não um validador genérico único que faz tudo. Analogia usada: numa empresa, cada pessoa exerce um papel específico; um único agente fazendo toda a validação corre risco de deixar coisa passar.
- **Problema identificado no esboço anterior**: se um item falha numa validação e é regenerado, ele precisa voltar a passar por **todos** os validadores de novo — não só seguir linear pro próximo passo. Caso contrário, o gerador pode corrigir um problema e introduzir outro (ex: um termo pejorativo) que não é recapturado porque o pipeline não reiniciou a validação completa.
- **Ordenação por custo**: agentes mais caros computacionalmente (ex: simulação de estudantes com TRI) devem ficar **no final do pipeline**, só executando depois que o item já passou pelas etapas mais baratas.

## 2. Agente gerador — inputs e outputs

**Inputs:**
- Assunto/área temática (ex: linguagens e códigos, ciências humanas)
- Habilidades da BNCC — filtradas pela área escolhida (não é o conjunto todo, só o subconjunto relevante à área)
- Nível da taxonomia de Bloom (pensado como agente próprio; geralmente correlaciona com dificuldade — Bloom baixo → item mais fácil, Bloom alto → item mais difícil — e serve de indicativo pro agente de dificuldade)

**Outputs:**
- Alternativas (5 é o padrão, mas parametrizável — número de alternativas afeta bastante o comportamento dos distratores)
- Gabarito
- Explicação de por que cada alternativa está certa ou errada
- **Importante**: o gabarito só é removido na etapa de simulação com estudantes (porque essa etapa está ligada à medição de dificuldade) — não em geral

## 3. Esclarecimento: item avulso vs. prova completa

Objetivo é gerar **itens avulsos**, parametrizados por dificuldade/assunto/Bloom/habilidade, para formar um **banco de questões**. A montagem de simulados/provas completas vem depois, puxando itens desse banco — não é o pipeline que gera uma prova inteira de uma vez.

(Referência: projeto similar da disciplina Mundo 1, que gera simulados para professores baseado no SAEPE, a prova equivalente ao ENEM em Pernambuco.)

## 4. Validador de ética

- Buscar questões antigas com problemas éticos genuínos (não anuladas por erro de gabarito, mas por polêmica real) — ex: questões de livros/provas de outras épocas.
- Ideia testada: focar o gerador em domínio factual (história/geografia) em vez de interpretação (linguagens/códigos) pode ajudar a capturar mais problemas de ética/viés — mas atenção: fatos mudam com o tempo, cuidado ao usar isso como treino.

## 5. Busca de benchmarks (LLM vs. SLM)

- Pesquisar se existe algum **benchmark de regionalismo/xenofobia** (na linha dos benchmarks que a colega usou no TCC dela — interação de adolescentes com LLM e segurança/orientação perigosa).
- Relevante tanto pra LLM quanto pra SLM, já que as SLMs vão estar integradas como agentes de validação (ex: ética) no gerador dentro do n8n.
- Ideia de teste: verificar se uma questão com viés/problema identificado **não é bem capturada por uma LLM genérica**, mas passa a ser capturada por uma **SLM fine-tunada especificamente** pra isso — isso reforça a escolha de usar SLMs por critério em vez de uma LLM genérica fazendo tudo.

## 6. Metodologia de teste do gerador

- Comparar geração **zero-shot vs. few-shot** (com exemplos do ENEM) e o efeito na qualidade/estruturação do item.
- Comparar desempenho **LLM vs. SLM** nesses testes.
- Risco de contexto demais: modelo pode "se perder". Vale testar **soft prompting** como alternativa ao few-shot.

## 7. Discretização de dificuldade (TRI)

- LLMs tendem a acertar itens fáceis de forma consistente, mas às vezes acertam itens difíceis sem justificativa robusta — isso distorce o parâmetro b da TRI.
- No trabalho submetido ao CBIE: classes fácil/médio ficaram boas, mas a classe difícil teve F1 baixo (porque o modelo acerta difícil demais, inflando o erro na escala do parâmetro b).
- Solução já usada: discretizar em classes em vez de validar o valor bruto do parâmetro b — reduz o erro.
- **Próximo passo**: ajustar as faixas de discretização de forma **assimétrica** — encolher a faixa "difícil" e esticar a faixa "médio", para corrigir o viés do modelo de acertar demais os itens difíceis (em vez de um ajuste equidistante/simétrico).

