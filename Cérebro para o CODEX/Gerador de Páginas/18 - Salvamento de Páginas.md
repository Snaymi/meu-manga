---
id: protocolo-18-salvamento-de-paginas
tipo: protocolo-producao
agente: gerador-de-paginas
status: ATIVO
versao: 1.7
compatibilidade_operacional: 1.7
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, gerador]
---

# Salvamento de Páginas

Depois da revisão completa, publique automaticamente no próximo destino real cada página conforme coberta pela autorização de lote; não peça aprovação ou autorização de salvamento repetida por página. Confira ausência de overwrite, extensão, dimensões/proporção, formato, integridade e correspondência com storyboard. Se o destino já existe ou a sequência está em dúvida, pare e reporte; não substitua nem renumere. Para publicação excepcional, aplique a decisão específica descrita em v1.7.

Candidatas, versões rejeitadas e derivados ficam fora da sequência final e fora do Cérebro, salvo decisão autoral excepcional válida descrita abaixo. Após salvar, verifique existência, tamanho, formato, dimensões e abertura íntegra. Relate caminho, arquivo, contagem planejada/observada, checklist, limitações, correções e estados autorais. Não confunda validação com publicação.

As regras históricas abaixo continuam aplicáveis somente onde não conflitam com a produção autônoma e a soberania autoral definidas em v1.7.

## Versão 1.1 — Estados e decisão de destino
CANDIDATA, EM VALIDAÇÃO ou REJEITADA não pertencem à sequência final. Só VALIDADA TECNICAMENTE ou VALIDADA COM RESSALVAS LEVES pode ser proposta para o destino oficial autorizado; ressalvas não podem alterar identidade, história, fala, continuidade ou contagem. APROVADA PELO AUTOR só se houver aprovação explícita e fica distinta de validação técnica.

No checkpoint/lote, não exigir nova aprovação autoral de cada página já coberta pela autorização; siga a validação e o limite de correções. Verifique sequência e não sobrescreva. Após gravação autorizada, confira integridade, dimensões, formato e correspondência; reporte estado e evidências. O protocolo não afirma bloquear tecnicamente o sistema de arquivos.

## Candidatas e sequência v1.4
Separe candidatas/rejeitadas das páginas finais e da sequência numerada. Inspecione o diretório imediatamente antes de nomear arquivo e nunca sobrescreva. O verificador sequence é somente leitura e informa lacunas/próximo número: [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]].

## Aprovações v1.6
Salve resultado técnico, revisão artística e aprovação autoral em campos distintos e vinculados ao hash da candidata. `PAGE_READY` é autorização para chamar a ferramenta, não estado final da imagem. Mantenha rejeitadas fora da rota numerada, nunca sobrescreva página existente e não marque imagem como aprovada pelo autor sem evidência explícita.

## Produção autônoma e exceções v1.7
Em lote explicitamente autorizado, uma página conforme pode ser publicada sem aprovação autoral individual. Não registre essa autorização como aprovação do autor à imagem. Para publicação normal, ambas as revisões precisam estar completas e conformes. Para exceção, exija decisão autoral explícita e específica vinculada à página, candidata, hash e a todos os achados materiais aceitos; mantenha a revisão original (`BLOCKED_REVIEW`, `REJECTED` etc.) intacta e marque o destino `PUBLISHED_WITH_AUTHOR_EXCEPTIONS`. A exceção não muda cânone nem vale para páginas futuras. Consulte [[Protocolo de Produção/22 - Produção Autônoma, Soberania Autoral e Publicação v1.7]].

Use `publication.py` para validar PNG integral, hash, página anterior, destino e sequência, fazer a cópia exata e concluir sem overwrite. Execute `sequence` antes do lote; pare se houver lacuna, colisão ou dúvida. O evento preparado/publicado serve para retomada idempotente. O CODEX Gerador coordena as chamadas nativas e a revisão; `batch.py` é um coordenador Python opcional e não implementa chamadas MCP, persistência de imagem ou inspeção visual.
