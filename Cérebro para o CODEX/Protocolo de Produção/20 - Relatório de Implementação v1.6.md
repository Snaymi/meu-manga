---
id: protocolo-20-relatorio-implementacao-v16
tipo: relatorio-implementacao
agente: compartilhado
status: CONCLUÍDO
versao: 1.6
compatibilidade_operacional: 1.6
revisado_em: 2026-12-17
tags: [producao-manga, implementacao, evidencias, v16]
---

# Relatório de Implementação do Protocolo v1.6

## 1. Escopo e preservação

Implementação concluída conforme autorização explícita do autor em `IMPLEMENTAÇÃO DO PROTOCOLO OFICIAL DE PRODUÇÃO DO MANGÁ v1.6`. O commit-base v1.5 era `19074d6cf5bd7117f5c36f464eb7e8730cdccd88`. Antes da edição, foi criado o tag recuperável `codex/protocolo-v1.5-pre-v1.6-2026-12-17`. As alterações v1.6 continuam no working tree sem commit.

Não houve geração ou regeneração de imagem, produção de P048/P049, mudança do roteiro original, modificação de imagens, fichas canônicas, manifestos históricos ou registros originais do lote. A fonte v1.5 foi preservada no tag; os arquivos ativos v1.6 estão descritos abaixo.

## 2. Arquivos criados

- [[Protocolo de Produção/19 - ASL, VIL e Prontidão Operacional v1.6]] — regra normativa do ASL, VIL e gates.
- [[Protocolo de Produção/ASL - Referências Candidatas v1.6]] — opções A/B/C aguardando escolha explícita do autor.
- [[Protocolo de Produção/20 - Relatório de Implementação v1.6]] — este relatório.
- [[Protocolo de Produção/21 - Métricas de Produção v1.6]] — fórmulas, denominadores, recorrência e leitura do lote.
- `Protocolo de Produção/ferramentas/manifesto-pagina-v1.6.template.json`.
- `Protocolo de Produção/ferramentas/checkpoint-pagina-v1.6.template.json`.
- `Protocolo de Produção/ferramentas/revisao-candidata-v1.6.template.json`.
- `Protocolo de Produção/ferramentas/test_braincheck_v16.py`.
- `Protocolo de Produção/ferramentas/resultado-testes-v1.6.txt` — saída individual do comando automatizado.

## 3. Arquivos modificados

- `AGENTS.md` e módulos de entrada do protocolo: `Protocolo de Produção/00 - Índice do Protocolo.md`, `10 - Controle de Versões.md`, `11 - Modelo de Manifesto de Referências, Estados e Validação.md`, `12 - Casos de Regressão Documentais.md`, `15 - Identidade Visual e Confiabilidade Operacional.md` e `17 - Aprovação Artística e Economia de Gerações v1.5.md`.
- Organizador: `00 - LEITURA OBRIGATÓRIA.md`, `01 - Fluxo de Trabalho.md`, `05 - Direção Artística e Câmera.md`, `06 - Identidade e Figurinos.md`, `07 - Posicionamento e Continuidade.md`, `09 - Diálogos e Balões.md`, `17 - Modelo Oficial de Storyboard.md` e `18 - Validação Obrigatória.md`.
- Gerador: `00 - LEITURA OBRIGATÓRIA.md`, `01 - Fluxo de Trabalho.md`, `02 - Recebimento do Storyboard.md`, `03 - Seleção de Referências.md`, `04 - Fidelidade de Identidade.md`, `05 - Figurinos e Equipamentos.md`, `06 - Continuidade Visual.md`, `07 - Execução da Composição.md`, `08 - Anatomia e Posicionamento.md`, `12 - Diálogos e Tipografia.md`, `13 - Construção do Prompt.md`, `14 - Identidade Gráfica.md`, `15 - Validação Painel por Painel.md`, `16 - Critérios de Rejeição.md`, `17 - Correções e Regeneração.md`, `18 - Salvamento de Páginas.md` e `19 - Limitações e Métodos Alternativos.md`.
- Ferramenta e testes históricos: `Protocolo de Produção/ferramentas/braincheck.py` e `test_braincheck.py`.

Os cabeçalhos de versão dos módulos operacionais alterados foram alinhados a 1.6. O trecho operacional v1.5 do módulo de execução agora é identificado como histórico e aponta ao gate `PAGE_READY`.

## 4. Alterações no braincheck.py e arquitetura v1.6

`validate` separa `STRUCTURAL_READY`, `OPERATIONAL_READY` e `PAGE_READY`. O primeiro avalia esquema, vínculos, elenco, contagem, ordem e texto; o segundo exige ASL aprovado, referências essenciais disponíveis/preparadas e rota de anexação rastreável; o terceiro também exige autorização autoral explícita que inclua a página. Nenhum estado técnico aprova arte.

O manifesto contém ASL independente de VIL. O SHA-256 do ASL cobre uma projeção canônica e versionada de ID, versão, protocolo compatível, domínios, controles e IDs das referências próprias; o validador recalcula o hash. Referências `STYLE` não podem estar associadas a personagem. Nenhum perfil definitivo foi inventado.

VIL registra dez categorias por personagem/painel, visibilidade e justificativa para não aplicável. Elenco é conferido por painel. A revisão v1.6 requer `PANEL_COUNT`, `TEXT_FIDELITY`, `CAST_PRESENCE` e `ASL_RENDERING`, além das verificações já existentes. Inversão de lateralidade ou texto divergente bloqueia; característica realmente encoberta não vira falha automática.

Entrega de referência distingue preparação, anexação, transmissão e aceitação. Evidência acompanha cada estado observado. Aceitação permanece desconhecida sem recibo. Rota é vinculada a ferramenta/modo e não se assume limite universal de cinco referências. O fingerprint inclui o texto efetivamente transmitido, seu hash e IDs/estados/hashes de referências transmitidas.

A validação estrutural confere texto-fonte, superfície visível após marcadores Markdown suportados, emoji, locutor no elenco do painel, conteúdo presente no prompt e ordem aprovada. `review` e registros mantêm aprovação técnica, artística e autoral separadas. Métricas deduplicam eventos por páginas distintas, permitem grupos por personagem quando há IDs e deixam custos/taxas não observados como desconhecidos. `--compat-v1.4` e `--compat-v1.5` são somente históricos e sempre retornam `PAGE_READY=false`.

## 5. Testes automatizados e documentais

Comando final: `py -3 -X utf8 -B -m unittest -v test_braincheck.py test_braincheck_v16.py`, executado em `Protocolo de Produção/ferramentas`. Resultado: **70 testes, 70 PASS, 0 falhas**. A saída detalhada por método está em `ferramentas/resultado-testes-v1.6.txt`; os cenários v1.6 estão catalogados como T52–T69 em [[Protocolo de Produção/12 - Casos de Regressão Documentais]]. Os testes usam imagens sintéticas de fixture; não geram nem alteram pixels.

Também foram executadas leituras somente leitura:

- `048.manifest.json --compat-v1.5 --json`: `VALIDADO_HISTORICO`, `STRUCTURAL_READY=true`, `OPERATIONAL_READY=false`, `PAGE_READY=false`, sem bloqueio de estrutura. Fingerprint reportado: `5EE7084A1F8A4E4EE2CF83C8583EC9F30C666BE1B4155603D0E3775CAB455960`.
- `metrics GTL-P041-P048-parcial.jsonl --json`: saída integral resumida em [[Protocolo de Produção/21 - Métricas de Produção v1.6]]. O arquivo-fonte não foi alterado.

## 6. Problemas corrigidos

- Validade estrutural anterior era tratada como se fosse prontidão para geração; agora os três gates são estados distintos.
- ASL não tinha aprovação, versão, referências próprias e hash verificável independentes de identidade de personagem.
- VIL não enumerava com consistência lateralidade, estados físicos/mágicos e invisibilidade por enquadramento/roupa, nem garantia elenco por painel.
- Registros anteriores misturavam capacidade/limite de referência e entrega efetiva; v1.6 separa os estágios e não inventa confirmação.
- O fingerprint anterior não cobria de forma suficiente o prompt efetivamente transmitido e referências anexadas/transmitidas.
- Recorrência legada não contava páginas distintas nem permitia decomposição confiável por personagem; agora a métrica usa IDs de evento/página/personagem e expõe limites de dados antigos.
- Testes de robustez novos cobrem hash ASL, estados malformados, categorias obrigatórias de revisão e falha textual em qualquer severidade.
- A rota declarada precisa corresponder ao modo atual da ferramenta e referências do ASL precisam ser próprias, selecionadas, essenciais e disponíveis.

## 7. Limitações ainda existentes

- O validador confere registros e hashes, não pixels, fidelidade de arte, legibilidade ou oclusão. A revisão visual continua humana.
- Não há gate técnico comprovado dentro da ferramenta de geração. O protocolo exige `PAGE_READY=true` operacionalmente e registra o limite; não alega ACL ou bloqueio da API.
- Nenhuma referência ASL foi aprovada. Os perfis do manifesto template são intencionalmente pendentes.
- O conversor verifica os marcadores Markdown cobertos e igualdade dos textos declarados; a inspeção visual ainda deve conferir glifos, pontuação renderizada, balões e leitura RTL na imagem.
- O GTL histórico não registra IDs de personagem nas falhas, estágios técnicos/autorais em todos os casos, total de candidatas ou créditos consumidos. As métricas correspondentes permanecem incompletas/desconhecidas.
- A ferramenta e a rota de anexação precisam ser comprovadas para a sessão/modo que realmente aceitará as referências. O limite de referência continua contextual.

## 8. Referências candidatas ao ASL

Consulte [[Protocolo de Produção/ASL - Referências Candidatas v1.6]]. A opção A reúne P041–P044; B, P045–P046; C, P047. Cada opção descreve contrastes editoriais para apreciação. Não são ranking nem seleção. Folhas compostas de personagens não entram automaticamente como estilo. Todas permanecem pendentes.

## 9. Condições de desbloqueio de P048

O manifesto e checkpoint históricos identificam P048 como página de sete painéis, com storyboard aprovado, seis referências essenciais de identidade/figurino (Snaymi, Fernanda, Riley, Miku, Zack e Lufa), zero imagens e zero chamadas na execução bloqueada. A validação histórica não libera a página.

Antes de qualquer futura chamada, será necessário: (a) decisão autoral explícita do ASL e registro do perfil, versão, hash canônico, controles e referências próprias; (b) pacote externo v1.6 derivado do storyboard autorizado sem sobrescrever manifestos/checkpoints de origem; (c) conferir perfis, estados, referências e VIL por painel, bem como os sete painéis e leitura RTL; (d) demonstrar uma rota atual que realmente entregue todas as referências essenciais ao modo/ferramenta de geração; (e) preencher transmissão/hash, rota e evidências sem inferir aceite; (f) autorização autoral futura que inclua P048; e (g) `validate` retornar `PAGE_READY=true` com fingerprint atual.

Na sessão de implementação, não foi demonstrada rota compatível de anexação dessas referências a uma geração nova. Portanto, a prontidão operacional atual de P048 permanece bloqueada. A etapa de `review`, com hash de candidata e estados técnico/artístico/autor, só ocorre após uma geração que tenha autorização própria. P049 permanece fora do escopo e depende da sequência real depois da conclusão autorizada de P048.

## 10. Parecer para piloto controlado

**Pronto para piloto documental e operacional supervisionado; ainda não demonstrado estável para produção de imagens.** A bateria automatizada passou e os gates reconhecem lacunas conhecidas. Um piloto controlado ainda depende de decisão autoral do ASL, validação em sessão da rota de anexação, manifestação externa v1.6 completa e inspeção humana das candidatas. A ausência dessas evidências impede declarar estabilidade operacional. Esta autorização não inclui iniciar geração; aguarda-se aprovação autoral posterior antes de qualquer imagem.
