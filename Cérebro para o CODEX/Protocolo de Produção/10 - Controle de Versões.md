---
id: protocolo-10-controle-de-versoes
tipo: protocolo-producao
agente: compartilhado
status: ATIVO
versao: 1.7
compatibilidade_operacional: 1.7
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, protocolo]
---

# Controle de Versões

## 1.0 — 2026-12-08
Define papéis, consulta dirigida, hierarquia, handoff, estados, geometria, contagem, identidade gráfica, validação, correção e salvamento. Alterações futuras registram versão/data, decisão/autoria, arquivos, motivo, impacto e migração. Versão principal muda permissões/contrato/regra obrigatória; secundária adiciona compatível; correção editorial só melhora clareza. Atualize índice e entradas. Preserve histórico sem tratar regra substituída como vigente. Não mude cânone para “alinhar” a operação.

## 1.1 — 2026-12-08
Reorganiza leitura em núcleo e módulos condicionais; identifica fontes por versão/limites; formaliza estados de storyboard/página e autorização direta para lotes; acrescenta ledger de continuidade, inventário de figurino, lateralidade, escala, validação por evidência, checkpoints e regressões. Atualiza os 53 documentos de produção e o AGENTS da raiz. Não altera cânone nem páginas. Autor: instrução explícita no anexo de atualização do Protocolo 1.1.

## 1.2 — 2026-12-11
Atualiza o Protocolo Oficial de Produção por instrução explícita do autor no anexo “ATUALIZAÇÃO DO PROTOCOLO OFICIAL DE PRODUÇÃO DO MANGÁ | VERSÃO 1.2”. Substitui a faixa padrão de 7–9 pelo intervalo oficial de 1–9 painéis, sem quantidade preferencial, e adapta métricas geométricas para não invalidar páginas de poucos painéis. Formaliza o perfil visual operacional ativo, o estado persistente de personagens ausentes, controles de penteado e inventário visual por peça, preparação de capítulo, manifesto autocontido, direção artística por intenção, validação específica e regressões. Atualiza pontos de entrada, AGENTS, módulos compartilhados e especializados, modelos, exemplos e critérios. Preserva e não altera páginas 102/117, quaisquer outras páginas históricas, roteiro do capítulo 11, fichas canônicas ou referências originais. Não gera arte nem reorganiza páginas antigas.

## 1.3 — 2026-12-16
Implementa direção artística, composição cinematográfica, ritmo, economia narrativa, hierarquia visual, splash pages, geometria ampliada, revisão de repetição e continuidade visual. Organizador decide a página após interpretar a cena; Gerador refina a execução sem alterar storyboard ou cânone. Mantém 1–9 painéis sem preferência/cotas e preserva proteções anteriores. Atualiza entradas, módulos, storyboard, manifesto, validação, regressões e catálogo equilibrado. Registra a auditoria visual do Capítulo 11 em `14 - Auditoria Visual do Capítulo 11.md`, com cobertura, amostra de contagens e limitações. Após autorização autoral posterior, corrigiu somente as duas cópias de referência trocadas de Fernanda/Miku e preservou cópias pré-correção; não modificou páginas, fontes originais, cânone, roteiro nem arte do capítulo.

## 1.4 — 2026-12-16
Por autorização expressa no anexo de atualização do Protocolo 1.4, estabelece perfis visuais operacionais e âncoras derivadas, vínculo de referências por personagem/perfil/finalidade, manifesto JSON externo, PGG determinístico local, registro GTL, inspeção VIV, métricas GEM e retomada baseada na sequência real. Preserva o cânone, os limites observáveis da ferramenta e a liberdade artística v1.3. Os 25 testes locais usam fixtures temporárias e não geram imagens. Não altera páginas nem manifestos históricos do Capítulo 12.

## 1.5 — 2026-12-16
Corrige o conflito descoberto na execução de P029 do Capítulo 12: a planta geométrica era aplicada como tolerância matemática e diferenças isoladas eram tratadas como falhas graves. Mantém rigor de identidade/cânone, contagem e continuidade; transforma geometria em referência compositiva e rejeita somente consequência material. Implementa `page_review`, compatibilidade somente leitura v1.4, até três imagens por página com justificativa de retentativa, testes A–T em braincheck.py, métricas que distinguem imagem de invocação técnica e revisão retrospectiva rastreada de P029. Preserva manifestos/candidatas fonte, seus hashes e histórico de decisão; não gera imagens nem altera páginas.

## 1.6 — 2026-12-17
Por autorização explícita do autor no anexo de implementação v1.6, separa ASL de VIL, mantém o perfil artístico pendente até decisão autoral, fortalece checagens VIL por painel e distinção de oclusão, divide prontidão estrutural/operacional/autorização de página e inclui o prompt transmitido e referências anexadas no fingerprint. Atualiza conversão de texto Markdown, emojis, pontuação, locutor, ordem RTL, recorrência entre páginas e estágios de aprovação/custo. `braincheck.py` conserva leitura histórica v1.4/v1.5 em modo explícito sem liberar geração. Adiciona templates externos de manifesto, checkpoint e revisão, testes documentais, referências candidatas e documentação de métricas. Preserva cânone, roteiro, páginas, imagens e lotes existentes; não gera imagem nem escolhe ASL definitivo.

## 1.7 — 2026-12-17
Por autorização explícita do autor, permite publicação autônoma das páginas conformes cobertas por lote, sem aprovação individual fictícia, e formaliza a exceção `AUTHOR_APPROVED_WITH_EXCEPTIONS` para decisão autoral específica a página/candidata/hash. A exceção preserva revisão técnica/artística e achados originais, não altera cânone nem se propaga. Adiciona coordenação sequencial `batch.py`, cópia e publicação segura/idempotente em `publication.py`, templates de autorização/revisão/publicação, métricas v1.7 separadas, regressões T70–T79 e testes com fixtures temporárias, lote simulado de dez páginas e simulação isolada da P048. Registra `edit-image`, P047 e pranchas consolidadas como rota observada na P048 sem limite universal de caminhos. Não houve geração de imagem nem alteração de página oficial, publicação de P048, início de P049, reescrita de métricas históricas, commit ou push.

### Versão global, última alteração e compatibilidade
A versão do índice é a versão global vigente. O campo versao de cada nota registra a última edição do arquivo. compatibilidade_operacional registra a regra operacional mais recente para a qual a nota foi conferida; versão antiga não significa obsolescência automática.

| Documento | Última alteração | Compatibilidade operacional / função |
|---|---:|---|
| Protocolo 00 — Índice | 1.7 | 1.7 |
| Protocolo 01–05 | 1.5 | 1.6, conferido |
| Protocolo 06 — Numeração | 1.3 | 1.6, conferido; sequência sempre medida na rota |
| Protocolo 07–11, 13 | 1.6 nas notas alteradas | 1.6, conferido |
| Protocolo 12 — Casos de Regressão | 1.7 | 1.7 |
| Protocolo 14 — auditoria Capítulo 11 | 1.3 | Histórico de auditoria; não é procedimento de produção |
| Protocolo 15 — Identidade Visual e Confiabilidade | 1.6 | Base de identidade e preflight, complementada pelo módulo 19 |
| Protocolo 16 — Relatório de Implementação | 1.4 | Evidência/relatório, não regra operacional |
| Protocolo 17 — Aprovação Artística e Economia de Gerações | 1.6 | Base de gravidade e aprovação, complementada pelo módulo 19 |
| Protocolo 18 — Relatório de Implementação v1.5 | 1.5 | Registro de causa, implementação, compatibilidade e evidências |
| Protocolo 19 — ASL, VIL e Prontidão Operacional | 1.6 | Fonte operacional para estilo, identidade e gate |
| Protocolo 20 — Relatório de Implementação v1.6 | 1.6 | Evidência de implementação e testes |
| Protocolo 21 — Métricas de Produção v1.6 | 1.6 | Definições e interpretação das métricas |
| Protocolo 10 — Controle de Versões | 1.7 | 1.7 |
| Protocolo 22 — Produção Autônoma, Soberania Autoral e Publicação | 1.7 | Regras operacionais de produção e publicação |
| Protocolo 23 — Relatório de Implementação v1.7 | 1.7 | Evidência de implementação e testes |
| Protocolo 24 — Métricas de Produção v1.7 | 1.7 | Agregação separada de métricas atuais |
| AGENTS.md, entradas e módulos alterados de Organizador/Gerador | 1.7 | 1.7 |

### Escopo dos arquivos históricos
Manifestos, páginas e registros-fonte do Capítulo 12 mantêm sua versão/hashes e histórico originais. Cópias externas v1.4/v1.5 são lidas por compatibilidade explícita; a validação histórica retorna `PAGE_READY` falso e nunca autoriza geração. Manifestos novos adotam modelo v1.6. Não recrie nem sobrescreva histórico ausente.
