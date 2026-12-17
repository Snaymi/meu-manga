---
id: protocolo-24-metricas-producao-v17
tipo: protocolo-producao
agente: compartilhado
status: ATIVO
versao: 1.7
compatibilidade_operacional: 1.7
revisado_em: 2026-12-17
tags: [producao-manga, metricas, publicacao]
---

# Métricas de Produção — v1.7

As métricas do v1.7 usam os registros de lote e `OFFICIAL_PUBLICATION`. Permanecem separadas das métricas retrospectivas v1.6 em [[Protocolo de Produção/21 - Métricas de Produção v1.6]]. Não edite GTLs ou relatórios históricos para fazê-los coincidir com os novos denominadores.

| Métrica | Regra |
|---|---|
| `pages_authorized` | Páginas explicitamente enumeradas na autorização do lote. |
| `pages_completed` / `pages_pending` | Página publicada e verificada / página autorizada sem publicação verificada. |
| `batch_attempts` | Iterações registradas pelo coordenador, incluindo erro pré-geração. |
| `tool_invocations` / `calls_with_tool_invocation_unknown` | Invocações comprovadas pelo adaptador e tentativas sem contagem comprovável. |
| `generation_calls` | Chamadas de geração com resultado de imagem; falha/recusa sem imagem não conta. |
| `images_generated` | Imagens/candidatas efetivamente entregues; recusa pré-geração não conta. |
| `rejected_candidates` | IDs distintos de candidatas com revisão rejeitada/incompleta, mesmo quando uma tentativa posterior é corrigida ou uma exceção é publicada. |
| `regenerations` | Imagens adicionais depois da primeira candidata da página. |
| `elapsed_seconds_observed` / `elapsed_time_measurements` | Duração observada acumulada e quantidade de medições informadas pelo adaptador. |
| `credits_consumed_known` / `calls_with_credit_unknown` | Créditos informados e chamadas invocadas/com contagem desconhecida sem custo comprovável. |
| `technical_conforming_pages` | Páginas publicadas com estado técnico original conforme. Não inclui publicação excepcional reprovada. |
| `author_approved_pages` | Páginas com decisão autoral explícita, incluindo as aprovadas com exceções. Publicação normal em lote não entra. |
| `author_approved_with_exceptions_pages` | Subconjunto explícito de aprovações autorais com exceções. |
| `officially_saved_pages` | Páginas com evento de publicação e hash do destino verificados. |
| `autonomous_publications` | Publicações padrão oriundas de autorização em lote; não alegam aprovação individual do autor. |
| `exceptional_publications` | Publicações autorizadas pelo mecanismo de soberania autoral. |
| `rejected_candidates_without_promotion` | Candidatas com revisão rejeitada/incompleta cujo ID não aparece em evento oficial de publicação. |
| `pages_rejected_without_promotion` | Páginas que terminaram `REJECTED_NOT_PROMOTED`; uma página pode ter várias candidatas rejeitadas. |
| `regenerations_avoided_by_author_decision` | Só decisão autoral explícita que documenta que a regeneração foi evitada. Ausência permanece desconhecida/fora do total. |

`batch.summarize_v17_metrics` agrega registros v1.7 e o coordenador inclui o resumo no resultado do lote; não consome nem modifica GTL histórico. Custos, duração ou eventos ausentes continuam desconhecidos e não viram zero. Identifique no relatório o período, lote, fonte e páginas para cada contagem.
