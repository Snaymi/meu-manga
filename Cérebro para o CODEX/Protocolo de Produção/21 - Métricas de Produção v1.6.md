---
id: protocolo-21-metricas-producao-v16
tipo: protocolo-producao
agente: compartilhado
status: ATIVO
versao: 1.6
compatibilidade_operacional: 1.6
revisado_em: 2026-12-17
tags: [producao-manga, metricas, recorrencia, custo]
---

# Métricas de Produção — v1.6

O comando `braincheck.py metrics <GTL.jsonl> --json` agrega registros sem escrever no lote. Interprete as métricas junto a [[Protocolo de Produção/19 - ASL, VIL e Prontidão Operacional v1.6]]. O GTL é a fonte dos fatos observados; um campo ausente permanece desconhecido.

## Contagens e denominadores

| Campo | Definição |
|---|---|
| `tool_invocations` | Linhas em que `generation_called` registra tentativa de chamada à ferramenta, inclusive recusas/erros. |
| `generation_calls` | Chamadas com evidência de imagem/candidata gerada; uma recusa sem imagem não conta como geração. |
| `pages_started` | Páginas iniciadas, chamadas ou bloqueadas antes da geração. |
| `pages_approved` | Páginas distintas com outcome aprovado técnico/artístico/autor; o valor não implica aprovação autoral sem estado explícito. |
| `pages_approved_first_attempt` | Páginas aprovadas cujo `attempt_number` é 1. |
| `rejected_candidates` | Soma de rejeições registradas nas linhas. `candidates_counted` e taxa de aproveitamento só existem quando há `candidate_events` ou contagem total conhecida. |
| `failed_tool_calls` | Chamadas registradas como recusadas, falhas ou erro. |

Taxas disponíveis: primeira tentativa / páginas aprovadas; gerações / páginas aprovadas; páginas aprovadas / páginas com geração; candidatas aprovadas / candidatas contabilizadas; recusas / invocações; páginas com intervenção autoral / páginas iniciadas. Denominador zero ou desconhecido produz `null`, nunca zero artificial.

## Recorrência de falhas

O registro usa `failure_events` com `category`, `page_id` e, quando aplicável, `character_id`. Uma categoria repetida na mesma página conta uma única página. Para cada grupo, `distinct_pages` é o total de páginas diferentes e `recurrence_count = max(0, distinct_pages - 1)`. O resultado aparece em `cross_page_recurrence_groups`, `recurrences_by_category` e `recurrences_by_character`.

Dados antigos que só contêm `failure_categories` ainda alimentam recorrência por categoria, mas ficam em `UNSPECIFIED` por personagem. O campo legado `recurrence` é reportado separadamente e não infla a nova contagem. Não infira qual personagem causou uma falha sem ID rastreado.

As categorias de nova geração são derivadas de `regeneration_reason_categories` (ou, para registros antigos, `failure_categories`). O script separa identidade, contagem, narrativa e motivo exclusivamente geométrico. Correção só é contada como justificada quando o GTL contém gravidade/impacto, hipótese, mudança, elementos protegidos e estratégia. Variação geométrica aceitável não constitui motivo material.

## Aprovações e custos

`pages_approved_technical`, `pages_reviewed_artistic` e `pages_approved_author` vêm de campos de estado distintos. Uma revisão visual concluída não prova aprovação autoral; outcome legado `APPROVED` também não é promovido silenciosamente a `APPROVED_AUTHOR`.

`credits_consumed_known` soma observações numéricas de `credits_consumed`, inclusive zero explicitamente informado. `calls_with_credit_unknown` conta chamadas sem valor numérico confiável. Créditos desconhecidos não são tratados como zero. O mesmo princípio vale para total de candidatas e taxa de aproveitamento.

## Leitura retrospectiva do lote P041–P048

Execução somente leitura de `GTL-P041-P048-parcial.jsonl` em 2026-12-17 com o validador v1.6:

- 17 linhas de tentativa, 8 páginas iniciadas, 7 outcomes aprovados no histórico;
- 16 invocações da ferramenta, 15 gerações com resultado de imagem, 1 chamada malsucedida;
- 1 página aprovada na primeira tentativa; média 2,14 gerações por página aprovada;
- 8 candidatas rejeitadas registradas, mas total de candidatas desconhecido; não há taxa de aproveitamento calculável;
- 11 recorrências entre páginas: continuidade (3), diálogo (1), identidade (2), estado de ferimento (2), figurino (2) e ordem de leitura (1);
- nenhuma recorrência por personagem calculável: os eventos históricos não carregam `character_id`;
- 7 páginas com revisão visual registrada, nenhuma aprovação técnica explícita e nenhuma aprovação autoral explícita no GTL; zero aqui significa “não registrado”, não “reprovado”;
- custos: nenhuma observação numérica de créditos e 16 chamadas com créditos desconhecidos;
- uma página foi bloqueada antes da geração, P048. O registro da execução informa zero imagens e zero chamadas para essa página.

Esta leitura demonstra a nova agregação retrospectiva, não corrige os registros de origem nem prova qualidade dos pixels. Para os resultados integrais, consulte [[Protocolo de Produção/20 - Relatório de Implementação v1.6]].
