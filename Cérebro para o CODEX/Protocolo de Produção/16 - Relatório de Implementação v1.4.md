---
id: protocolo-16-relatorio-implementacao-v1-4
tipo: relatorio-implementacao
agente: compartilhado
status: CONCLUIDO
versao: 1.4
revisado_em: 2026-12-16
tags: [producao-manga, protocolo, implementacao, auditoria, capitulo-12]
---

# Relatório técnico — implementação do Protocolo 1.4

## 1. Resumo executivo

Implementei no Cérebro a v1.4 de identidade visual e confiabilidade operacional. O protocolo agora tem uma fonte única para VIL, RBS, PGG, GTL, VIV e GEM; um manifesto estruturado por página; um validador local somente leitura; 25 regressões automatizadas; e instruções atualizadas para Organizador e Gerador. Também reconciliei a preparação do Capítulo 12 com a sequência real da rota.

Evidência verificada nesta execução: a rota possui PNGs numerados de 001 a 028 sem lacunas, e a próxima página calculada é 029. O modelo JSON é válido, o comando de métricas aceita dados sintéticos e as 25 regressões passaram. Não alterei páginas, manifestos históricos nem conteúdo canônico; não gerei imagens, não consumi créditos e não fiz operações de Git.

O ganho técnico tem limites claros: o validador confere metadados, arquivos, hashes e transições registradas, mas não reconhece personagens nos pixels. A barreira antes da chamada de imagem é operacional, porque o ambiente não expõe um mecanismo suportado para interceptar ou bloquear tecnicamente a ferramenta.

## 2. Versões, escopo e preservação

- Versão global anterior: **1.3**. Versão implementada: **1.4**, em 2026-12-16.
- A última edição de cada documento e sua compatibilidade operacional agora são campos distintos. A nota 06 conserva a última versão 1.3 e foi conferida para compatibilidade com 1.4; a nota 14 continua um registro histórico v1.3, não uma instrução obsoleta.
- A auditoria anterior descreve casos concretos A–D; não nomeia dez falhas como F1–F10. Para atender à matriz solicitada, F1–F10 abaixo são dez classes de falha de processo sintetizadas desses casos e das lacunas auditadas, não IDs existentes nem causas internas comprovadas do modelo de imagem.
- Antes da edição foram conferidos o estado do Git, arquivos alterados/não rastreados, relações entre notas e dependências. O estado local já continha alterações de outros trabalhos, inclusive notas de personagens e exclusões/candidatas do Capítulo 11. Preservei-as e não as atribuo a esta implementação. Não executei `reset`, `clean`, `checkout`, commit ou push.

## 3. Arquitetura implementada

[[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]] é a fonte única dos procedimentos v1.4. O índice, `AGENTS.md` e as portas de entrada indicam quando consultá-la. As notas de função explicam a aplicação própria do Organizador ou do Gerador, sem replicar o protocolo inteiro.

O manifesto JSON externo é o registro estruturado de uma página; a nota legível do Obsidian continua sendo documentação. O manifesto aponta a fichas, fontes e storyboard existentes e não cria cânone. O validador lê o manifesto e os arquivos citados, devolve `PRONTO` ou `BLOQUEADO`, mensagens e fingerprint, sem gravar nos dados de produção. Informações não verificáveis são separadas do resultado do gate.

Fluxo operacional: fonte narrativa autorizada → storyboard e elenco por painel → manifesto por página → PGG e fingerprint → preparo/registro observável da chamada → candidata → inspeção semântica por personagem e painel → eventual correção delimitada e nova validação → registro GTL. O Gerador continua subordinado à geometria, contagem, texto, estado e eventos aprovados no storyboard.

## 4. Documentos e arquivos alterados

**Criados nesta implementação:**

- [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]] — regras v1.4, limitações, retomada e dois prompts oficiais.
- [[Protocolo de Produção/16 - Relatório de Implementação v1.4]] — este relatório.
- [[Protocolo de Produção/ferramentas/braincheck.py]] — validador, sequência e métricas, usando a biblioteca padrão de Python.
- [[Protocolo de Produção/ferramentas/test_braincheck.py]] — 25 testes locais com fixtures temporárias.
- [[Protocolo de Produção/ferramentas/manifesto-pagina-v1.4.template.json]] — modelo de manifesto por página.

**Atualizados para apontar à regra única e manter compatibilidade:**

- `AGENTS.md` da raiz do Cérebro; índice e notas centrais do Protocolo 00–05 e 07–13; registro de versões 10; documentação de modelo, regressões, hierarquia, consulta, estados e diretrizes afetadas.
- Módulos operacionais distribuídos entre `Organizador de Páginas` e `Gerador de Páginas`, com remissões à fonte v1.4 e procedimentos próprios de cada função.
- Fichas operacionais do Capítulo 12: `Temporada 2/Capítulo 12 - Paz pós-tempestade.md`, `Temporada 2/Capítulo 12 - Preparação.md` e `Temporada 2/Referências Visuais/Capítulo 12/Participantes e figurinos.md`.

Não alterei fichas canônicas de personagem, imagens de referência canônicas, páginas, storyboards ou manifestos de produção existentes. Os dois manifestos do Capítulo 12 permanecem registrados como v1.3.

### Resolução dos 15 stubs

Os 15 arquivos vazios da raiz, de `00 - Índice do Protocolo.md` a `14 - Auditoria Visual do Capítulo 11.md`, foram conferidos: zero bytes, arquivos regulares, sem reparse point; cada um tinha documento equivalente não vazio na pasta `Protocolo de Produção`; a busca não encontrou links internos que dependessem do stub e a configuração/processo do Obsidian não indicou uso ativo. Para preservar caminhos e dados, substituí os arquivos vazios por notas curtas que apontam explicitamente à fonte oficial aninhada. Nenhum documento com conteúdo foi apagado.

## 5. Mecanismos v1.4

### Visual Identity Lock (VIL)

O ID identifica a pessoa; o ID do perfil registra a forma/aparência vigente e seu intervalo. O perfil distingue traços permanentes de forma, figurino, penteado, acessórios, equipamento, ferimentos, danos e estados temporários. Âncoras curtas, cada uma sustentada por fonte, ajudam a distinguir participantes sem fixar pose, luz, expressão ou atuação. A ausência de uma personagem não encerra o perfil. Mudança exige evento, autorização e fonte. IDs operacionais distintos evitam mesclar Kael rival e Kael Vorran.

### Reference Binding System (RBS)

Cada referência tem caminho, hash, personagem, perfil, finalidade, validade, estado, inspeção semântica registrada e associação ao painel/membro. As finalidades distinguem identidade, roupa, forma, equipamento, estado, ambiente, estilo, composição e continuidade. O código verifica arquivos, assinatura/extensão básica, hash, identidade declarada e compatibilidade personagem–perfil. Hash só atesta integridade dos bytes, nunca a identidade dos pixels. Para não assumir que o nome do arquivo é verdade, a inspeção registra `visual_subject_id`, resultado e evidência textual.

Os estados são ordenados e distintos: `LOCALIZADA`, `LIDA`, `INSPECIONADA`, `SELECIONADA`, `PREPARADA PARA ENVIO`, `ENVIADA`, `ACEITA PELA FERRAMENTA`, `NÃO VERIFICÁVEL`, `VALIDADA NO RESULTADO`. O gate exige evidência de envio para declarar `ENVIADA`, recibo para `ACEITA PELA FERRAMENTA` e evidência para validação do resultado. Sem recibo, pode haver `NÃO VERIFICÁVEL` sem inventar aceitação.

### Pre-Generation Gate (PGG)

`braincheck.py validate` confere estrutura e campos requeridos, storyboard/página, contagem de 1–9, IDs, fontes e validade de perfis, referências essenciais preparadas, caminhos/tamanho/hash, finalidade e associação, elenco por painel, âncoras/prompts, cabelo/roupa/forma/estado, eventos de transição, objetos, hash do pedido e candidatas rejeitadas. Mudança de prompt ou insumos invalida fingerprint anterior. Uma referência essencial indisponível, conflito de identidade ou transição crítica bloqueia.

O gate aceita variação de luz/perspectiva sem confundi-la automaticamente com alteração de identidade, e aceita oclusão justificada pela câmera. Regeneração de página inteira exige listar todos os painéis, delimitar o alvo, proteger os demais personagens da página e revalidar o conjunto. A ferramenta não confirma capacidade de edição localizada; o registro mantém essa informação como não verificável.

### Generation Trace Log (GTL), VIV e GEM

O objeto `trace` do modelo registra tentativa, manifesto/fingerprint, pedido preparado e transmitido separadamente, IDs/caminhos/ordem de referências preparados/enviados, gate, resposta/recibo disponível, candidata, inspeção, falha, correção e resultado. Ausência de dado permanece desconhecida. Não foram fabricados registros históricos.

O bloco `visual_review` registra por painel e personagem o traço esperado/observado, evidência, gravidade e resultado. O agente faz a comparação semântica; o comando `review` verifica cobertura, IDs, evidência, decisão, gravidade e justificativa, mas não lê os pixels para provar identidade. Qualquer FAIL bloqueia aprovação; resultado não verificável mantém a aprovação pendente. Candidatas rejeitadas ficam fora da sequência e não viram fonte canônica.

O comando `metrics` resume JSONL do GTL sem gravar. Páginas, chamadas e créditos têm campos separados; créditos desconhecidos não viram zero, rejeição não implica crédito consumido e taxas sem denominador ficam nulas. Não há histórico real v1.4 a agregar ainda; o smoke test foi sintético e não é métrica de produção.

## 6. Validador e execução

Requisitos: Python 3.12 disponível no ambiente. Sem dependências pagas, rede ou geração de imagem. Todos os comandos são somente leitura:

~~~powershell
python -B "K:\meu-manga\Cérebro para o CODEX\Protocolo de Produção\ferramentas\braincheck.py" validate "CAMINHO\pagina.json"
python -B "K:\meu-manga\Cérebro para o CODEX\Protocolo de Produção\ferramentas\braincheck.py" validate "CAMINHO\pagina.json" --expected-fingerprint SHA256_REGISTRADO
python -B "K:\meu-manga\Cérebro para o CODEX\Protocolo de Produção\ferramentas\braincheck.py" sequence "K:\meu-manga\2° temporada\Capitulo 12 - Paz pós-tempestade"
python -B "K:\meu-manga\Cérebro para o CODEX\Protocolo de Produção\ferramentas\braincheck.py" review "CAMINHO\pagina.json"
python -B "K:\meu-manga\Cérebro para o CODEX\Protocolo de Produção\ferramentas\braincheck.py" metrics "CAMINHO\gtl.jsonl"
~~~

Códigos de saída: `0` = PRONTO; `2` = BLOQUEADO ou NÃO VERIFICÁVEL; `3` = manifesto/registro ilegível. `--json` produz saída estruturada. `sequence` só lê PNGs numerados e informa lacunas/próxima numeração; não cria nem sobrescreve páginas. `review` roda depois da geração e verifica a completude dos registros VIV por personagem/painel, sem analisar a imagem. A checagem de imagem confere assinatura e extensão do arquivo, não decodifica todos os pixels nem mede qualidade visual.

## 7. Capacidades da ferramenta de imagem

Consulta à descrição real da ferramenta declarada no ambiente, sem gerar imagem:

| Capacidade | Constatação |
|---|---|
| Fornecer referências | Há entradas para `referenced_image_paths` ou `num_last_images_to_include`; não podem ser usadas simultaneamente. |
| Imagens recentes da conversa | A documentação do parâmetro limita essa modalidade a até cinco imagens recentes. Isso não estabelece limite para caminhos locais. |
| Limite de referências locais | Não foi declarado; permanece **não verificável**. Não adotei cinco como teto técnico. |
| Recibo por referência/aceitação | O retorno documentado não fornece recibo individual de anexação/aceitação. Não é possível provar que cada caminho foi processado. |
| Interceptar chamada pelo validador | Não há hook ou mecanismo de gate exposto na interface disponível. |
| Edição localizada | A descrição permite pedir edições, mas não confirma máscara/inpainting nem preservação perfeita fora da área editada; permanece não verificável. |
| Formatos e ordem efetivamente processados | A descrição não dá recibo de processamento individual nem confirmação suficiente para garantir formato/ordem aceita pela ferramenta; registrar apenas o que a interface mostrar. |

**Conclusão:** PGG é um bloqueio operacional: o Gerador deve executar o validador e só chamar a ferramenta quando o estado for PRONTO e o fingerprint continuar igual. Não é uma barreira técnica inviolável. O protocolo não troca de ferramenta, não chama API paga e não cria custo adicional.

## 8. Testes de regressão

Execução: `python -B -m unittest -v test_braincheck.py`, em `Protocolo de Produção/ferramentas`. Resultado: **25 testes, 25 passaram**, em 0,344 s. Fixtures e imagens mínimas sintéticas foram criadas em diretórios temporários; nenhum dado de produção foi escrito. O JSON do modelo foi carregado com sucesso. `--help` lista `validate`, `sequence`, `review` e `metrics`; `review` passou smoke test e o próprio teste T25 executou `metrics` em JSONL sintético.

| ID | Entrada e resultado esperado | Resultado observado / evidência | Limite do teste |
|---|---|---|---|
| T01 | Referência de Ryo descrita como Miku/vinculada ao perfil de Miku; VIV com FAIL MAJOR → bloquear. | Bloqueou `visual_subject_id` divergente, perfil de outro personagem e resultado VIV com falha. Um registro sintético PASS cobriu o par de painel/personagem. | Campos sintéticos; não reconhece os pixels de uma referência real. |
| T02 | Remover âncora discriminativa visível → bloquear. | Bloqueou a âncora RYO-A2 omitida do bloco preparado. | Verifica texto/IDs registrados, não se a âncora é visualmente adequada. |
| T03 | Máscara passa de mão para rosto sem transição → bloquear. | Bloqueou mudança em `temporary.mask`. | Não infere posição da máscara a partir de imagem. |
| T04 | Figurino de Layla diverge do perfil vigente → bloquear. | Bloqueou ID de roupa incompatível. | ID e estado são fixture, não checagem de ilustração. |
| T05 | Personagem retorna depois de 15 páginas sem transição → manter perfil aberto. | Perfil RYO-P1 permaneceu válido na página 16; manifesto passou. | Simula intervalo aberto em estrutura, não reproduz 15 páginas reais. |
| T06 | Figurino e cabelo mudam sem evento autorizado → bloquear ambos. | Bloqueou `outfit_id` e `hairstyle_id`. | Não avalia variações de traço em pixels. |
| T07 | Transição dracônica → humanoide com fonte/evento → aceitar. | Transição com storyboard-fonte existente passou. | Valida os metadados do evento, não a transformação desenhada. |
| T08 | Seis personagens no elenco coletivo → não impor teto arbitrário. | Seis IDs, perfis e referências passaram. | Integridade do elenco é estrutural; não testa legibilidade da arte. |
| T09 | Caminho da referência inexistente → bloquear antes de gerar. | Bloqueado como arquivo inexistente. | Teste de filesystem local. |
| T10 | Referência vazia → bloquear. | Arquivo de zero bytes foi bloqueado. | Não testa corrupção interna além do cabeçalho/formato verificado. |
| T11 | Referência inativa marcada selecionada → bloquear. | Bloqueou referência inativa selecionada. | Verifica sinalizadores do manifesto. |
| T12 | `ENVIADA` sem evidência, `ACEITA` sem recibo e resultado sem VIV → não fabricar prova. | Bloqueou envio/aceitação/validação sem evidência; aceitou `NÃO VERIFICÁVEL` sem recibo e VIV com evidência sintética. | Evidência sintética; interface real pode expor menos dados. |
| T13 | Página anterior usada como fonte identitária → bloquear. | Fonte `PREVIOUS_PAGE` foi recusada como âncora canônica. | Não determina precedência de documentos sozinho. |
| T14 | Correção de página inteira omite painel ou não protege elenco → bloquear; escopo completo → aceitar. | Bloqueou a lista parcial; passou com todos os painéis, alvo Ryo e os outros cinco personagens explicitamente protegidos. | Não executa nem garante qualidade da correção. |
| T15 | Número de referências não documentado → não inventar limite nem descartar refs. | Várias refs passaram; saída marcou limite técnico como não verificável. | Não chama ferramenta para medir capacidade. |
| T16 | Kael rival e Kael Vorran → IDs separados. | Dois registros distintos passaram. | Não verifica a correspondência com ficha visual externa. |
| T17 | Alterar iluminação sem alterar perfil → aceitar. | Variação de luz passou. | Não mede luz ou identidade visual. |
| T18 | Âncora fora do quadro com justificativa de câmera → aceitar. | Oclusão justificada passou sem exigir a âncora no prompt. | Confia na justificativa declarada; não inspeciona enquadramento. |
| T19 | Objeto muda de proprietário sem evento → bloquear. | Mudança de dono da espada foi bloqueada. | Estado/localização são strings estruturadas. |
| T20 | Contagens de 1 a 9 painéis → aceitar cada quantidade válida. | Todas as nove contagens passaram. | Não avalia ritmo ou mérito artístico. |
| T21 | Splash coletiva como um painel narrativo → aceitar. | Um painel com seis personagens passou. | Não avalia a composição resultante. |
| T22 | Manifesto sem storyboard ou com ID inválido em tipo inesperado → bloquear sem exceção. | Campo obrigatório ausente e roster contendo lista em vez de ID textual foram bloqueados. | Cobertura estrutural definida pelo esquema atual. |
| T23 | Pedido muda depois do fingerprint ou texto transmitido diverge do preparado → bloquear. | Fingerprint antigo bloqueou mesmo com hash recalculado; divergência entre preparado e transmitido também bloqueou. | Fingerprint não prova que a ferramenta recebeu o texto. |
| T24 | Candidata rejeitada apontada como final → bloquear. | Promoção indevida bloqueada. | Não abre nem julga pixels da candidata. |
| T25 | Rota com lacuna → identificar lacuna sem escrever/sobrescrever; resumir GTL sem converter crédito desconhecido em zero. | Fixture 001,002,003,005 reportou lacuna 004; rota contínua apontou próxima 004; bytes permaneceram iguais. CLI `metrics` na fixture contou uma chamada e um crédito desconhecido. | Checa nomes, sequência e assinatura; não atribui conteúdo narrativo nem estima créditos ausentes. |

Os 25 são testes automatizados sobre dados locais/sintéticos. A inspeção semântica de uma imagem futura será um passo humano/agentivo separado, registrado no VIV; não é resultado destes testes.

## 9. Matriz F1–F10 solicitada

Os rótulos F1–F10 abaixo são uma decomposição operacional para rastreabilidade. O material de auditoria recebido usa os casos A–D e lacunas arquiteturais, sem rótulos F numerados.

| Classe | Falha de processo representada | Mitigação implementada | Evidência / estado |
|---|---|---|---|
| F1 | Identidade sem ID/perfil ativo persistente por página. | VIL com ID, perfil, validade, fontes e âncoras. | Esquema e checagem; parcialmente mitigada até revisão semântica real. |
| F2 | Referência não vinculada por personagem, perfil, finalidade e painel. | RBS e associação no membro do elenco; checagem cruzada inclusive personagem–perfil. | T01, T08; técnica para metadados. |
| F3 | Associação errada de conteúdo com Fernanda/Miku ou identificação de Ryo. | Evidência de inspeção semântica, identidade esperada e teste de perfil incompatível. | T01 simula erro; inspeção visual futura ainda é necessária. |
| F4 | Página anterior/estilo artístico contaminando identidade canônica. | Hierarquia canônica e tipos de fonte; página anterior/estilo não pode ser âncora identitária. | T13; mitigação documental e estrutural. |
| F5 | Perda de perfil/figurino/cabelo após ausência ou retorno. | Intervalo de perfil não expira por ausência; mudanças exigem transição. | T04–T07; continuidade em dados estruturados. |
| F6 | Perda de estado de máscara, arma ou objeto entre painéis. | Estados temporários e rastreio de objeto por dono/estado/localização com evento. | T03 e T19. |
| F7 | Elenco coletivo diluído ou características misturadas no pedido. | Bloco individual por personagem/painel e associação explícita; sem limite arbitrário de elenco. | T08 e T21; não substitui avaliação de legibilidade. |
| F8 | Pedido preparado confundido com envio/aceitação efetivos; gate presumido técnico. | Estados separados, evidência obrigatória quando declarado, campo não verificável e gate operacional explícito. | T12; limitação de recibo/hook documentada. |
| F9 | Falta de pré-validação/fingerprint e correção ampla sem proteger outros elementos. | PGG, hashes, fingerprint, escopo/proteções e nova validação. | T14, T22, T23. |
| F10 | Falta de revisão por painel, preservação de rejeições e métricas que expliquem reincidência/custo. | VIV estruturado, candidatas e GTL/GEM com créditos desconhecidos separados. | T24 e smoke de `metrics`; histórico real v1.4 ainda indisponível. |

## 10. Casos históricos e classificação das soluções

**Caso A — Capítulo 12, página 012:** o autor reportou alteração de Layla e Foros e pediu correção. Os antigos manifestos não provam quais imagens foram anexadas/aceitas nem o prompt transmitido. O fluxo v1.4 pode detectar associação e estado mal documentados antes da chamada e exige inspeção por painel depois; a causa da imagem inicial permanece indeterminada.

**Caso B — página 018:** Foros apareceu mascarada contra o estado de rosto descoberto/máscara na mão; Ryo também precisou correção. O campo `temporary_state` e transições/objetos agora explicitam a máscara; IDs e referências individualizadas apoiam detecção de Ryo. Sem prompt, storyboard e recibo histórico completos, não é possível provar em qual etapa surgiu cada divergência.

**Caso C — Capítulo 10, páginas 102 e 117:** alteração reportada de figurino e cabelo de Fernanda. Perfil ativo, `outfit_id`, `hairstyle_id` e bloqueio de mudança sem transição são agora determinísticos nos dados; T04/T06 cobrem esses metadados. As imagens históricas não foram regeneradas nem alteradas.

**Caso D — Capítulo 11, páginas 225–228:** a transformação de Syrax é autorizada quando a transição narrativa a sustenta. A auditoria visual existente classifica a diferença aparente de Miku entre 225 e 227 como provável divergência a comparar com referência canônica, não como fato canônico. Câmera, transformação e origem do desvio não podem ser separados sem os artefatos de geração ausentes. Páginas preservadas.

**Solucionado documentalmente:** fonte única, hierarquia, estados distintos, perfil e ausência persistentes, responsabilidades por função, prompts curtos, limites da ferramenta, autonomia do lote e migração.

**Solucionado tecnicamente dentro do que é determinístico:** validação de JSON/campos, IDs, arquivos e hashes, vínculos, elenco, estados, transições, objetos, contagens, fingerprint, cobertura/estrutura do VIV, candidatos e sequência. Testado contra fixtures.

**Parcialmente mitigado:** inspeção de identidade/figurino/pixels; preenchimento honesto de `inspection` e VIV depende do agente executar e registrar observação real. Não existe reconhecimento semântico implementado nem prova de que o modelo de imagem respeitará a referência.

## 11. Liberdade artística, riscos e limitações

Permanecem livres 1–9 painéis sem quota/preferência, splash de um painel, qualquer orientação, assimetria, perspectiva, escala, luz, atuação, cenas coletivas, romance, ação, suspense e pausa narrativa. As âncoras protegem traços discriminativos, não pose/câmera/expressão. O gate verifica identidade, estado, associação, fontes e integridade; não classifica gosto artístico nem acrescenta painéis/personagens.

Limitações que permanecem: (1) nenhuma barreira técnica impede um agente de chamar a ferramenta diretamente; (2) sem recibo, não há prova do anexo ou do prompt final transmitido; (3) limite simultâneo de referências locais e edição localizada não foram confirmados; (4) teste de metadados não prova identidade visual de pixels; (5) transições continuam dependentes de fonte autorizada e julgamento; (6) o verificador confere assinatura básica de PNG, não a decodificação completa; (7) não há histórico GTL v1.4 para medir redução de custo ou reincidência; (8) o resultado pode ser tão confiável quanto os IDs e observações informados no manifesto.

Risco de regressão: um manifesto preenchido com associação falsa pode descrever coerentemente o erro; mitigue conferindo conteúdo visual, não filename/hash apenas. Mudança em modelo/regra requer atualizar regressões. Corrigir uma página inteira pode alterar elementos preservados mesmo quando o plano está correto; revalide todos eles. Mudanças na ferramenta podem alterar seus parâmetros e exigem reconferir a documentação/capacidades antes da produção.

## 12. Retomada do Capítulo 12

O comando `sequence` foi executado contra a rota real `K:\meu-manga\2° temporada\Capitulo 12 - Paz pós-tempestade`: `PRONTO`, 28 páginas em sequência (001–028), sem lacunas, última contínua 028 e próxima 029. Isso é observação desta execução, não numeração fixa.

Os manifestos existentes P001–P012 e P013–P028 permanecem marcados v1.3. O último beat registrado não revela o resultado do Thunder Bolt: P027 deixa Escanor encoberto e Kael exausto; P028 não decide o confronto. As fichas operacionais anotam essa incerteza, sem inventar resultado ou presença futura. Não existe storyboard pendente separado no pacote consultado.

Para retomar, o Organizador recebe e interpreta o trecho ainda não produzido, consulta a sequência de novo, aprova storyboard e prepara manifesto JSON v1.4 fora do Cérebro. O Gerador valida manifesto e fingerprint antes da chamada; páginas antigas/candidatas não migram nem são reescritas. Esta implementação não inicia a produção nem autoriza gerar a página 029.

## 13. Prompts oficiais curtos

**Organizador de Páginas**

> Organize o trecho/capítulo que forneci conforme as regras e a hierarquia do Cérebro em K:\meu-manga\Cérebro para o CODEX. Releia AGENTS.md, a entrada do Organizador, o índice do protocolo e a nota v1.4 de Identidade Visual e Confiabilidade Operacional; consulte fichas e fontes pertinentes. Preserve o roteiro e marque lacunas sem inventar cânone. Escolha livremente de 1 a 9 painéis por necessidade narrativa. Entregue storyboard com geometria, ordem, texto literal, elenco/ID por painel, posição, ação, expressão, perfil visual ativo, transições, objetos e estados. Prepare o manifesto JSON externo usando o modelo v1.4, sem repetir fichas completas. Rode braincheck.py validate, corrija bloqueios documentais e entregue resultado/fingerprint, fontes e pendências. Não gere imagens nem declare referências enviadas.

**Gerador de Páginas**

> Produza somente o storyboard/lote autorizado fora do Cérebro. Releia AGENTS.md, a entrada do Gerador, o índice e a nota v1.4 de Identidade Visual e Confiabilidade Operacional. Confira a sequência real, storyboard aprovado, manifesto JSON e fontes canônicas. Rode braincheck.py validate para cada página; só gere com status PRONTO e fingerprint correspondente ao pedido/ref atuais. Associe cada referência ao personagem, perfil e finalidade corretos, preservando estados e geometria. A chamada de imagem é operacionalmente condicionada ao gate; não alegue recibo que a ferramenta não exiba. Inspecione cada personagem em cada painel, preencha esperado/observado/evidência no VIV e rode braincheck.py review; registre candidatas/rejeições no GTL. Depois corrija e revalide tudo que a correção possa afetar. Salve somente candidata/página autorizada e informe limites reais. Não altere cânone, fichas, páginas anteriores nem o Cérebro.

## 14. Recomendação

O Cérebro está **pronto para preparar**, mas não declara uma garantia absoluta de identidade visual nem inicia produção por conta própria. Na retomada já autorizada pelo autor, o passo seguinte é preparar o próximo storyboard e seu manifesto; executar `sequence` e `validate`; resolver qualquer bloqueio documental; então aplicar o gate operacional e registrar, com fidelidade, o que a ferramenta mostrar. Após cada candidata, fazer inspeção semântica, preencher VIV painel a painel, executar `review` e registrar o GTL. A eficácia prática só poderá ser avaliada com as primeiras execuções v1.4 e seus registros observados.
