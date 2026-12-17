---
id: protocolo-23-relatorio-implementacao-v17
tipo: relatorio-implementacao
agente: compartilhado
status: CONCLUÍDO
versao: 1.7
compatibilidade_operacional: 1.7
revisado_em: 2026-12-17
tags: [producao-manga, implementacao, evidencias, v17]
---

# Relatório de Implementação do Protocolo v1.7

## 1. Escopo e preservação

Implementado conforme autorização explícita do autor em `AUTORIZAÇÃO DE IMPLEMENTAÇÃO — CÉREBRO v1.7`. O tag `codex/protocolo-v1.6-pre-v1.7-2026-12-17` preserva o HEAD v1.6; o tag histórico v1.5 continua disponível. Na conclusão da etapa inicial, as alterações ainda não tinham sido consolidadas por commit/push. A seção 9 registra a conclusão autorizada posterior, incluindo a publicação excepcional da P048.

Na implementação inicial não houve geração de imagens, edição do cânone, gravação na sequência oficial, publicação de P048, início de P049, atualização de GTL histórico ou alteração dos arquivos de execução externos da P048. A simulação inicial P048 copiou a candidata real e publicou somente em diretório temporário. A seção 9 registra a publicação oficial posteriormente autorizada.

## 2. Arquivos criados

- [[Protocolo de Produção/22 - Produção Autônoma, Soberania Autoral e Publicação v1.7]] — estados, fluxo de lote, exceções, salvamento e rota de referências.
- [[Protocolo de Produção/23 - Relatório de Implementação v1.7]] — este registro.
- [[Protocolo de Produção/24 - Métricas de Produção v1.7]] — métricas separadas do histórico v1.6.
- `Protocolo de Produção/ferramentas/batch.py` — coordenador sequencial com limite de candidatas, revisão obrigatória, correção direcionada, publicação e retorno de métricas.
- `Protocolo de Produção/ferramentas/publication.py` — validação do pedido, candidato, PNG, hashes, sequência, decisão excepcional e cópia final atômica/idempotente sem substituição.
- `Protocolo de Produção/ferramentas/test_publication_v17.py` — regressões v1.7 em fixtures e diretórios temporários.
- Templates externos v1.7: autorização de lote, decisão excepcional, revisão e pedido de publicação.

## 3. Arquivos modificados

- `AGENTS.md`, `Protocolo de Produção/00 - Índice do Protocolo.md`, `10 - Controle de Versões.md` e `12 - Casos de Regressão Documentais.md` (T70–T79).
- Entradas operacionais: `Organizador de Páginas/00 - LEITURA OBRIGATÓRIA.md`, `Gerador de Páginas/00 - LEITURA OBRIGATÓRIA.md` e `Gerador de Páginas/01 - Fluxo de Trabalho.md`.
- Regras do Gerador: `Gerador de Páginas/18 - Salvamento de Páginas.md` e `19 - Limitações e Métodos Alternativos.md`.

`braincheck.py`, seus relatórios, templates e registros históricos v1.6 não foram alterados. O preflight `STRUCTURAL_READY`/`OPERATIONAL_READY`/`PAGE_READY` permanece no validador v1.6; a nova etapa de publicação adiciona verificações pós-revisão.

## 4. Estados, comandos e proteção de publicação

Estados permanecem independentes: prontidão, revisão técnica, revisão artística, autorização de lote, decisão autoral, elegibilidade e salvamento oficial. O caminho padrão produz `ELIGIBLE_STANDARD` → `PUBLISHED`. Uma exceção exige `AUTHOR_APPROVED_WITH_EXCEPTIONS`, identificação de página/candidata/hash e aceite de todos os achados materiais; gera `ELIGIBLE_WITH_AUTHOR_EXCEPTIONS` → `PUBLISHED_WITH_AUTHOR_EXCEPTIONS` sem alterar a revisão original. O limite de geração continua sendo uma candidata inicial e até duas correções direcionadas.

`batch.py` expõe `run_batch(...)` e `summarize_v17_metrics(...)`. `run_batch(...)` depende de callbacks Python de geração/revisão e construção do pedido; o repositório não implementa adaptador MCP nem conexão viva com ferramentas nativas. A simulação de dez páginas usa callbacks de teste e não comprova geração/persistência real. O CODEX pode coordenar chamadas nativas, inspeção e utilitários locais, mas a ferramenta de imagem exposta nesta instalação documenta retorno `{image_url, output_hint?}`, sem caminho local de saída. Portanto, o agente só pode iniciar lote real depois de confirmar um canal suportado de persistência local na ferramenta/modo/sessão. Sem esse canal, não se deve pedir transferência manual ao autor nem iniciar geração destinada à publicação.

`publication.py <pedido-publicacao-v1.7.json>` valida hash SHA-256 do candidato e dos três registros, decodifica integralmente PNG (CRC, zlib, dimensões, filtros/scanlines), confere revisão e escopo, confirma a sequência e decodifica a página anterior. Faz cópia binária idêntica, staging verificado e finalização sem overwrite. Eventos `prepared`/`published` permitem retomada apenas para a mesma identidade/hash; colisão ou evidência divergente bloqueia. A publicação em lote não declara aprovação autoral individual.

## 5. Resultado dos testes

Comando final: `py -3 -X utf8 -B -m unittest test_braincheck.py test_braincheck_v16.py test_publication_v17.py`, executado em `Protocolo de Produção/ferramentas`. Após adequar a regressão P048 para preservar uma publicação oficial já existente, resultado: **96 testes, 96 PASS, 0 falhas**.

Os testes v1.7 cobrem publicação padrão e excepcional, decisão ausente/hash errado, candidato inexistente/corrompido, falha material, overwrite, lacuna, retomada após interrupção, preservação de revisão/cânone, compatibilidade do manifesto v1.6 com autorização/revisão v1.7, budget, correção direcionada, falha de continuidade, métricas e o caso real P048. Não chamam ferramenta de geração; PNGs mínimos são somente fixtures sintéticas.

## 6. Simulação autônoma de dez páginas

O teste `test_ten_page_autonomous_batch_publishes_and_carries_continuity` percorreu páginas 001–010 numa rota temporária vazia: **10 autorizadas, 10 publicadas, 10 PNGs de fixture, 10 chamadas/saídas simuladas, 0 regenerações, 0 rejeições, 10 publicações autônomas, 0 aprovações autorais individuais**. Em cada página, a chamada seguinte recebeu somente a publicação anterior verificada. Não houve acesso ao imagegen nem gravação em sequência oficial.

## 7. Simulação isolada da P048

O teste leu, sem editar, `048.manifest.json`, `P048-review-candidate-01-v1.6.md`, `P048-author-approval-record-v1.6.md` e `GTL-P048-v1.6.jsonl`, conferiu a candidata `P048-EDIT-01` pelo hash `2EF7D5BF3ACBB05B229C9362EF0D9499AD86467D88ABAB781E1BF5C67DB6283E` e encontrou o evento autoral `T2-C12-P048-AUTHOR-DECISION-01`. A revisão preservada continua `BLOCKED_REVIEW` tecnicamente e `REJECTED` artisticamente/candidata.

O evento documenta três desvios aceitos: falas extras em P02 (aparecem em achados narrativo e fidelidade textual), cabelo de Riley em P03 e cabeçalho divergente do ASL-B. A simulação inicial derivou uma revisão vinculada ao hash, copiou o PNG real e promoveu-o a `048.png` somente numa rota temporária, com status `PUBLISHED_WITH_AUTHOR_EXCEPTIONS` e bytes/hash idênticos. Confirmou `final_candidate_id` original nulo e não alterou manifesto, candidata ou GTL. A publicação oficial posterior está documentada na seção 9.

Rota registrada no manifesto P048:

| Entrada na chamada | Fonte(s) mapeada(s) | SHA-256 da prancha |
|---|---|---|
| P047 diretamente | `R-P047-CONTINUITY`; página oficial 047, SHA-256 `9165B645E9191A94693B9E981188B8E3EBCF0BF473F30F9EBD48E398DE43030B` | imagem-base original |
| `C01-IDENTITY-SNAYMI-FERNANDA.png` | `R-SNAYMI`, `R-FERNANDA` | `266471E3B321548051AA754FECE03409B446503514DE2B2DDD45F579BBD08068` |
| `C02-IDENTITY-RILEY-MIKU.png` | `R-RILEY`, `R-MIKU` | `50254EED5E89B2CD4EDD64AB528402A380FD21B877942E43E32D17E004CDA562` |
| `C03-IDENTITY-ZACK-LUFA.png` | `R-ZACK`, `R-LUFA` | `21C71017281F48EDA5BBC1C917EFEC9DAE649B38CC837DA7DF96BB447D781972` |
| `C04-ASL-B-P045-P046.png` | `R-ASL-B-P045`, `R-ASL-B-P046` | `C9B4F6745FBF0D0B880F3B796D23D23D43E4AE8C3D37B0426F82382D473A932C` |

O manifesto registra os hashes de todas as fontes, os IDs ligados a cada posição, dimensões nativas, composição sem recorte/redimensionamento/redesenho e hashes das quatro saídas consolidadas. A integridade das fontes foi conferida; os originais permaneceram no local. A rota observada foi `image_gen.imagegen`, modo `edit-image`, com cinco entradas. A recusa anterior com nove caminhos pertence àquela sessão/wrapper e não vira limite universal. Aceite interno individual ficou `UNKNOWN` sem recibo.

## 8. Sequência oficial antes da autorização final e limitações

Na verificação anterior à autorização final, a sequência real estava em `001–047`, com próximo número `048`; naquele momento `048.png` e `049.png` não existiam. Esse estado fundamentou a publicação autorizada em seguida. P049 não foi iniciada.

`batch.py` não é serviço em background nem cliente autônomo da API de imagem. A inspeção artística e a checagem do storyboard/cânone permanecem com o agente. A assinatura local não é autenticação criptográfica de autor: hashes provam correspondência dos bytes dos registros, e a evidência da decisão precisa ser preservada da conversa/fonte autoral. O publicador aceita PNG; outros formatos precisam conversão autorizada. A ferramenta de geração não tem gate de API comprovado.

## 9. Conclusão operacional e publicação autorizada — 2026-12-17

### Prontidão

| Item | Estado | Evidência/limite |
|---|---|---|
| Estrutura documental e publicador v1.7 | PRONTO | Regras, estados independentes, templates, hash, decodificação PNG, sequência e publicação sem overwrite; 96 testes aprovados. |
| CODEX como coordenador agente | PRONTO para orquestrar ferramentas e utilitários | O agente pode conduzir geração, inspeção, revisão, correções e publicação com as ferramentas disponíveis; a persistência da saída local ainda precisa ser comprovada por sessão. |
| Execução autônoma real do lote ponta a ponta | NÃO COMPROVADO | O agente pode coordenar chamadas nativas e inspeção, mas a ferramenta não documenta caminho local de saída. A simulação de dez páginas usa callbacks e imagens de fixture. |
| `batch.py` | PRONTO como coordenador opcional; PENDENTE como integração real | A função Python requer callbacks; nenhum adaptador MCP/host está implementado. Não é dependência da coordenação pelo agente e não se deve fabricar interface. |
| Persistência de candidatas da ferramenta nativa | PENDENTE | A descrição da ferramenta fornece `image_url` e `output_hint` opcional, sem API documentada para caminho local. O rastro P048 diz que a saída foi copiada para o pacote, mas não registra por qual operação/canal. |
| Instruções antigas do Gerador | PRONTO após ajustes desta revisão | Fluxo e salvamento não pedem confirmação individual; regras v1.1–v1.6 conflitantes passam a ser históricas/subordinadas a v1.7. Rejeição continua preservada salvo exceção válida. |
| Compatibilidade com Organizador v1.6 | PRONTO | Storyboards v1.6 podem seguir após validação de identidade, versão, contagem, manifesto e prontidão; a metodologia artística/narrativa do Organizador não foi alterada nesta revisão. |
| Publicação excepcional P048-EDIT-01 | PRONTO (publicada) | Publicação oficial executada e verificada conforme abaixo. |

### P048-EDIT-01

Antes da escrita, a candidata local foi integralmente decodificada (PNG, 1024×1536, 3.075.622 bytes); seu SHA-256 `2EF7D5BF3ACBB05B229C9362EF0D9499AD86467D88ABAB781E1BF5C67DB6283E` coincidiu com o manifesto, GTL e decisão autoral `T2-C12-P048-AUTHOR-DECISION-01`. A sequência era contínua `001–047`, o destino `048.png` estava ausente e `049.png` também não existia.

`publication.py` publicou bytes idênticos em `048.png`, com estado `PUBLISHED_WITH_AUTHOR_EXCEPTIONS` e evento `2EA6C3B252A09EC146E942CD9FABE2FE783F36412B3387A4E2B2BA1603222365`. O hash final coincide com o candidato. Os resultados originais permanecem `BLOCKED_REVIEW` tecnicamente e `REJECTED` artisticamente; o evento contém os quatro IDs de achados materiais (duas verificações separadas das falas extras de P02, cabelo de Riley em P03 e cabeçalho ASL-B) vinculados aos três desvios aceitos pelo autor. A publicação não marcou conformidade técnica/artística nem alterou cânone. O manifesto original mantém `final_candidate_id: null`; candidata, manifesto, GTL e revisão de origem foram preservados.

Após a publicação, `sequence` confirmou `001–048`, sem lacunas ou issues, próximo número `049`; `049.png` não existe e P049 não foi iniciada. Métricas do evento: páginas oficialmente salvas 1, aprovadas pelo autor 1, aprovadas com exceções 1, tecnicamente conformes 0, publicações excepcionais 1, regenerações evitadas por decisão autoral 1. Nenhuma métrica histórica v1.6 foi reescrita.

### Ajustes e bloqueio remanescente

Esta revisão corrigiu o passo de gravação em `Gerador de Páginas/01`, explicitou a precedência v1.7 em `18`, ajustou critérios v1.6 em `00`, `16` e `17`, esclareceu o adaptador e o limite de persistência em `19`, `AGENTS.md` e no Protocolo 22. O teste da P048 agora aceita uma página oficial já existente e verifica que a simulação temporária não a modifica. O pedido de produção de capítulo cobre os storyboards organizados e utilizáveis desse escopo; intervalos menores permanecem delimitados.

O bloqueio operacional para produção autônoma permanece sendo a ausência de caminho de persistência local documentado/comprovado para a saída da ferramenta nativa. Em lote futuro, o próprio agente precisa confirmar esse caminho antes da geração; nenhuma etapa de transferência ou comando deve ser delegada ao autor. Se a ferramenta/modo/sessão não oferecer essa capacidade, pare antes de gerar, sem afirmar prontidão ponta a ponta. Nenhuma imagem nova foi gerada nesta conclusão.
