---
id: protocolo-22-producao-autonoma-soberania-publicacao-v17
tipo: protocolo-producao
agente: compartilhado
status: ATIVO
versao: 1.7
compatibilidade_operacional: 1.7
revisado_em: 2026-12-17
tags: [producao-manga, lote, soberania-autoral, publicacao]
---

# Produção Autônoma, Soberania Autoral e Publicação — v1.7

Este módulo complementa a validação e os limites de qualidade v1.6. A autorização explícita de um lote permite ao Gerador produzir, inspecionar, corrigir dentro do orçamento vigente e publicar as páginas conformes abrangidas, sem aprovação autoral página a página. Ela não aprova imagens e não permite editar o Cérebro, o cânone ou o protocolo.

## Estados independentes

Mantenha estados separados por página e candidata:

| Dimensão | Estados/fonte |
|---|---|
| Prontidão estrutural e operacional | `STRUCTURAL_READY`, `OPERATIONAL_READY`, `PAGE_READY`, validados pelo braincheck v1.6 |
| Revisão técnica | resultado original, por exemplo `PASS`, `BLOCKED_REVIEW` ou `REJECTED` |
| Revisão artística | resultado original, por exemplo `PASS` ou `REJECTED` |
| Decisão autoral | `PENDING`, aprovação explícita ou `AUTHOR_APPROVED_WITH_EXCEPTIONS` |
| Elegibilidade | `ELIGIBLE_STANDARD` ou `ELIGIBLE_WITH_AUTHOR_EXCEPTIONS`, calculada a partir das evidências |
| Salvamento oficial | `PUBLISHED` ou `PUBLISHED_WITH_AUTHOR_EXCEPTIONS`, somente após gravação e verificação |

Revisão reprovada continua reprovada. Exceção autoral nunca altera revisão, conformidade, estado da candidata nem cânone. “Publicado com exceções” não entra na contagem de páginas tecnicamente/artisticamente conformes.

## Fluxo sequencial do lote

1. Registre a autorização do autor, o ID do lote, as páginas exatas, a fonte do storyboard e o pacote externo. Um lote exige escopo explícito; não infira páginas adicionais.
2. Consulte `sequence` e confirme que a primeira página autorizada é o próximo número. Prepare e valide cada manifesto v1.6 antes da chamada; `PAGE_READY=true` continua obrigatório.
3. Gere fora da sequência oficial; inspecione a candidata integralmente e painel a painel. Revisão documental automática não substitui a inspeção visual.
4. Registre a candidata e seus hashes, chamada, imagens obtidas, referências efetivamente transmitidas, limitações, revisão técnica e revisão artística como fatos separados.
5. Se as duas revisões passarem, não houver falha material e a página estiver no lote autorizado, a publicação é elegível sem aprovação autoral individual. Use `publication.py` para copiar e confirmar a candidata.
6. Havendo falha material, registre o desvio, hipótese, estratégia direcionada e elementos protegidos. Preserve a tentativa. Só tente outra candidata com estratégia concreta, até o limite vigente de uma inicial e duas correções; geometria aceitável não justifica regeneração.
7. Se o orçamento acabar, não promova a rejeitada. Registre `REJECTED_NOT_PROMOTED` e pare no bloqueio ou prossiga apenas com páginas independentes cujo storyboard e continuidade permaneçam válidos.
8. A página seguinte só recebe como continuidade a última página oficial salva e integralmente decodificada. Refaça o preflight a cada página e checkpoint de lote/transição.

`batch.py` é um coordenador Python opcional: `run_batch(...)` requer callbacks Python para geração/revisão e construção do pedido. O repositório não implementa callback MCP, não conecta o processo Python às ferramentas nativas e não interpreta pixels ou narrativa. Não se deve inventar essa integração.

No fluxo CODEX, o Gerador pode atuar como coordenador agente: chamar suas ferramentas nativas, inspecionar visualmente a saída, manter os registros e invocar os utilitários locais disponíveis, sem delegar comunicação ao autor. Isso não prova que uma saída de ferramenta possa ser persistida localmente. A ferramenta de imagem exposta nesta instalação documenta retorno `{image_url, output_hint?}` e não documenta um caminho de arquivo de saída. Os registros P048 provam a existência local da candidata, seu hash e a declaração de que foi copiada, mas não registram o mecanismo de cópia/materialização. Portanto, antes de iniciar cada lote real, o agente precisa identificar um meio suportado nesta ferramenta/modo/sessão para obter os bytes, persistir a candidata em caminho externo e validar seu hash/decodificação. Se não houver esse meio, interrompa antes da geração destinada à publicação e relate o bloqueio; não peça transferência manual nem comandos intermediários ao autor. Não use a saída apenas visível na conversa como se fosse um arquivo local.

Uma autorização simples para produzir um capítulo cobre o conjunto de storyboards organizados e prontos desse escopo; um intervalo explicitamente menor limita o lote. A partir daí, a falha material sem estratégia de correção encerra as tentativas daquela página após o limite vigente; não exige intervenção do supervisor durante produção normal. Páginas independentes podem prosseguir se sua prontidão e continuidade não dependerem da página bloqueada.

## Soberania Autoral — exceção de candidata única

`AUTHOR_APPROVED_WITH_EXCEPTIONS` é uma decisão editorial explícita, não um estado de conformidade. Ela precisa identificar autor, evidência, ID da decisão, página, candidata, SHA-256 e todos os IDs dos achados materiais aceitos. O aceite deve corresponder exatamente aos achados materiais documentados. O arquivo de autorização e o evento de publicação guardam seus próprios hashes.

A exceção permite elegibilidade e publicação da candidata íntegra mesmo com revisão técnica/artística rejeitada. O evento final conserva os resultados originais, os achados aceitos, os hashes de manifesto/revisão/autorização, a decisão e o hash de destino. Não transforme essa decisão em correção de cânone, autorização para nova página ou permissão para repetir o desvio. Uma nova página volta a cumprir todos os critérios normais.

O agente não pode criar a decisão excepcional, inferi-la de silêncio nem registrar aprovação autoral fictícia. Para publicação normal do lote, o evento declara que a aprovação individual não foi exigida; não afirma que ocorreu.

## Salvamento oficial seguro

O comando `publication.py <pedido-v1.7.json>` exige pacote, candidata, PNG decodificável, revisão completa, autorização, hash e rota/numeração coerentes. Ele verifica CRC dos chunks, fluxo zlib, dimensões e scanlines; compara SHA-256, revalida a página anterior, cria uma cópia de bytes idêntica e finaliza sem operação de substituição. Qualquer destino existente, sequência com lacuna, artefato ausente/corrompido ou vínculo divergente bloqueia a promoção.

O comando cria eventos independentes `*.prepared.json` e `*.published.json`. Uma interrupção pode ser retomada apenas quando o evento/arquivo e os hashes correspondem à mesma publicação. Não reutilize um evento para outra candidata. Os artefatos de publicação ficam fora do Cérebro e não editam manifesto, revisão nem origem.

## Rotas e referências — aprendizado P048

A rota nativa demonstrada para P048 foi `image_gen.imagegen`, modo `edit-image`, com P047 como imagem-base e quatro pranchas consolidadas para as referências. Os nove IDs e hashes de origem (P047 e oito referências) foram mantidos; o manifesto registra composição, posição e dimensão das pranchas, hash de cada fonte e de cada saída consolidada. As imagens originais foram preservadas, sem substituição. Aceitação interna individual permaneceu `UNKNOWN` quando não observada.

A chamada com nove caminhos foi recusada antes da geração; uma chamada com cinco caminhos foi aceita naquela sessão/wrapper. Esse teto observado é específico àquela rota e sessão, não é limite universal de ferramenta. Não fixe quantidade de pranchas: selecione a composição segundo a página, proveniência e capacidades efetivamente observadas na ferramenta/modo. Se a capacidade mudar ou for desconhecida, não alegue suporte; verifique a rota antes de usar.

## Compatibilidade e registros

Registros históricos v1.6 são imutáveis e não concedem autorização retroativa. Um pacote operacional v1.6 pode ser publicado sob as regras v1.7 quando houver autorização de lote v1.7 e uma revisão completa v1.7 vinculada aos hashes atuais; candidata marcada `REJECTED` continua exigindo decisão excepcional. Evidências antigas só sustentam a exceção quando estão vinculadas à candidata/hash e o autor aceitou os achados, como no teste isolado P048. Para operação nova, continue o preflight v1.6 e use os templates v1.7 de autorização, revisão e publicação. Métricas v1.7 são agregadas em trilha separada; não recalcule nem sobrescreva saídas históricas v1.6.

Veja [[Protocolo de Produção/24 - Métricas de Produção v1.7]] e [[Protocolo de Produção/23 - Relatório de Implementação v1.7]].
