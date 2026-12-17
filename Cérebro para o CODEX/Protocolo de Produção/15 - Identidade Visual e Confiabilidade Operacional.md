---
id: protocolo-15-identidade-visual-e-confiabilidade-operacional
tipo: protocolo-producao
agente: compartilhado
status: ATIVO
versao: 1.6
revisado_em: 2026-12-17
compatibilidade_operacional: 1.6
tags: [producao-manga, protocolo, identidade-visual, confiabilidade]
---

# Identidade Visual e Confiabilidade Operacional — base v1.5, aplicação v1.6

Esta nota é a fonte única das regras de **Visual Identity Lock (VIL)**, **Reference Binding System (RBS)**, **Pre-Generation Gate (PGG)**, **Generation Trace Log (GTL)**, **Visual Identity Verification (VIV)** e **Generation Efficiency Monitor (GEM)**. Os módulos de Organizador e Gerador remetem a ela e descrevem somente a tarefa própria de cada função. Ela orienta a produção; o validador local executa os critérios que podem ser decididos por dados.

## Aplicação vigente v1.6
Este módulo conserva a base VIL/RBS/GTL. O ASL independente, a matriz VIL ampliada, o registro em quatro estados de referência e o gate `STRUCTURAL_READY` / `OPERATIONAL_READY` / `PAGE_READY` estão em [[Protocolo de Produção/19 - ASL, VIL e Prontidão Operacional v1.6]]. O resultado `PRONTO` de validação histórica v1.5 não libera chamada em v1.6. Métricas vigentes: [[Protocolo de Produção/21 - Métricas de Produção v1.6]].

## 1. Fonte de autoridade e escopo

O protocolo não cria cânone. Para história e aparência, aplique [[Protocolo de Produção/02 - Hierarquia Canônica]]. Dados do perfil são derivados de fichas, guias, referências e instruções autorizadas existentes. Não copie a ficha inteira para cada painel e não crie uma ficha concorrente.

Diferencie fatos narrativos, identidade permanente, aparência ativa, continuidade, decisão artística, resultado mecânico, observação semântica e dado não verificável. Não preencha lacunas com inferência. Um registro operacional incompleto não autoriza mudar uma personagem.

### Visual Identity Lock (VIL)

Cada entrada da página referencia um ID inequívoco da personagem e um ID de perfil. O ID identifica a pessoa; o perfil identifica uma forma e um estado visual em um intervalo.

O perfil externo combina:

- **Identidade permanente:** raça/espécie, anatomia, proporções, face, olhos, cabelo natural, marcas e outros traços confirmados. Cada âncora discriminativa aponta a uma fonte.
- **Aparência ativa:** forma, figurino e peças, estrutura do penteado, acessórios, equipamento, ferimentos, danos e estado temporário. Cada campo aponta à fonte que o definiu e ao intervalo válido.
- **Histórico de perfis:** perfis anteriores não são apagados. Ausência não termina a validade; uma troca exige uma transição autorizada com fonte, evento e página/painel.

Use apenas âncoras curtas que diferenciem a pessoa de participantes parecidos. Âncoras protegem identidade, não fixam pose, expressão, iluminação, câmera ou atuação. Se uma âncora não estiver sustentada por fonte, deixe-a fora do perfil. Não conclua que um traço está ausente quando a câmera o oculta legitimamente.

IDs operacionais podem desambiguar homônimos sem alterar nomes do cânone. Quando houver os dois Kaels, use IDs distintos, por exemplo **KAEL-RIVAL** e **KAEL-VORRAN**, e associe nome completo/alias à ficha existente correta. Não mescle fichas pelo primeiro nome.

### Reference Binding System (RBS)

No manifesto, cada imagem associa explicitamente **personagem/ID → perfil → referência → finalidade → painel → posição → estado/ação**. Registre caminho, ID, uso, perfil, validade, ativo/inativo, SHA-256 e evidência de inspeção semântica quando aplicável. Use finalidades distintas: **IDENTITY**, **OUTFIT**, **FORM**, **EQUIPMENT**, **TEMPORARY_STATE**, **ENVIRONMENT**, **STYLE**, **COMPOSITION** e **CONTINUITY**.

SHA-256 confirma somente que os bytes não mudaram. Ele não prova quem está na imagem nem que a imagem serve à finalidade. Para referência ligada a personagem, registre a inspeção real, o ID visual reconhecido e uma observação breve. Referência de estilo, ambiente ou composição não serve como fonte de identidade. Página anterior é apoio de continuidade e nunca supera ficha canônica.

Use exatamente estes estados, sem antecipá-los: **LOCALIZADA**, **LIDA**, **INSPECIONADA**, **SELECIONADA**, **PREPARADA PARA ENVIO**, **ENVIADA**, **ACEITA PELA FERRAMENTA**, **NÃO VERIFICÁVEL**, **VALIDADA NO RESULTADO**. Localizar, listar ou ler uma descrição não prova que a imagem foi inspecionada ou enviada. **ACEITA PELA FERRAMENTA** exige recibo observável. Sem recibo, registre **NÃO VERIFICÁVEL**; não fabrique confirmação. A ausência de recibo não bloqueia, por si só, uma página se as referências essenciais foram preparadas e os requisitos observáveis estão atendidos. Referência essencial indisponível bloqueia a página dependente.

## 2. Manifesto estruturado por página

Use um arquivo JSON por página fora do Cérebro, baseado em [[Protocolo de Produção/ferramentas/manifesto-pagina-v1.5.template.json]]. Esse JSON é a fonte estruturada do registro da página; o storyboard continua legível e governa narrativa/intenção compositiva. Não mantenha uma segunda cópia manual dos mesmos dados.

O manifesto deve registrar: capítulo/página/protocolo; ID e estado aprovado do storyboard; contagem de 1–9 painéis; elenco global e elenco por painel; personagens e IDs; perfis ativos com fontes/validade/âncoras; referências e finalidade; posição/ação/expressão; figurino/penteado/forma/estado temporário; entradas, transições e saídas; objetos com IDs/proprietários/estado/localização; prompt preparado e SHA-256; ferramenta/capacidades conhecidas; pré-validação; candidatas; inspeção visual; tentativas reais de geração; e `page_review` separado de geometria observada.

Não coloque acontecimentos novos no manifesto. Uma transição requer event_id, authorized_by, estado anterior/novo e caminho da fonte autorizadora. Sem transição, o perfil e os objetos continuam no último estado válido, inclusive após ausência.

## 3. Pre-Generation Gate (PGG)

Antes de cada página, rode o validador local em modo somente leitura. O pedido ou uma referência editados depois do gate exigem nova execução. O fingerprint exibido deve ser copiado ao registro da tentativa; antes de chamar a ferramenta, passe-o como valor esperado. Uma diferença bloqueia.

O gate verifica estrutura JSON; capítulo/página/storyboard aprovado; contagem e IDs dos painéis; IDs, fontes, validade e âncoras dos perfis; caminho/tipo/tamanho/hash das imagens; finalidade e associação personagem/perfil; status ativo e inspeção semântica registrada; elenco global/individual; prompt específico por personagem e âncoras visíveis; figurino, cabelo, forma e estado; transições e propriedade/localização de objetos; prompt preparado/hash; e candidatas rejeitadas. Uma lacuna crítica bloqueia antes da geração. Mudanças autorizadas passam quando sua fonte/evento constam no manifesto.

Estados do gate: **PRONTO** ou **BLOQUEADO**. Requisitos sem recibo ou com limite/capacidade não exposta mantêm o campo **NÃO VERIFICÁVEL**, separado do resultado do gate. Se não for possível confirmar perfil, identidade visual, referência essencial ou transição crítica, registre o bloqueio; não transforme a lacuna em conformidade.

### Verificador local

Arquivo: [[Protocolo de Produção/ferramentas/braincheck.py]]. Usa somente a biblioteca padrão do Python 3.12 disponível no ambiente; não chama rede ou ferramenta de imagem, não grava manifestos, fichas, referências ou páginas.

~~~powershell
python -B "K:\meu-manga\Cérebro para o CODEX\Protocolo de Produção\ferramentas\braincheck.py" validate "CAMINHO\pagina.json"
python -B "K:\meu-manga\Cérebro para o CODEX\Protocolo de Produção\ferramentas\braincheck.py" validate "CAMINHO\pagina.json" --expected-fingerprint SHA256_REGISTRADO
python -B "K:\meu-manga\Cérebro para o CODEX\Protocolo de Produção\ferramentas\braincheck.py" sequence "K:\meu-manga\2° temporada\Capitulo 12 - Paz pós-tempestade"
python -B "K:\meu-manga\Cérebro para o CODEX\Protocolo de Produção\ferramentas\braincheck.py" review "CAMINHO\pagina.json"
python -B "K:\meu-manga\Cérebro para o CODEX\Protocolo de Produção\ferramentas\braincheck.py" metrics "CAMINHO\gtl.jsonl"
~~~

Código de saída: **0 = PRONTO**, **2 = BLOQUEADO ou NÃO VERIFICÁVEL**, **3 = JSON/estrutura ilegível**. A saída --json serve para integração. O comando sequence lê somente PNGs numerados no diretório indicado; lacuna/corrompimento bloqueia a retomada até a sequência ser resolvida. Nunca sobrescreve ou cria páginas. Se houver lacunas, aponta a primeira lacuna e informa o maior número existente.

O validador confirma caminhos, bytes, hashes e consistência dos metadados. Não interpreta pixels para identificar personagem, avaliar arte, texto, geometria ou semântica. `inspection.status=PASS` e `visual_review` exigem inspeção visual real. `review` bloqueia falhas de identidade/cânone, contagem, narrativa ou legibilidade com impacto material e registros incompletos; geometria explicitamente não material permanece informativa. `NOT_VERIFIABLE` mantém decisão pendente. O código de saída é 0 apenas para PRONTO/POTENCIALMENTE APROVÁVEL e 2 para BLOQUEADO/NÃO VERIFICÁVEL.

## 4. Capacidade da ferramenta e barreira

A ferramenta de imagem aceita `referenced_image_paths` ou `num_last_images_to_include` (não ambos); o segundo mecanismo limita a seleção recente a até cinco imagens. Em P029 v1.4 foi observada recusa de chamada com mais de cinco caminhos de referência; essa evidência contextual não estabelece um limite universal para outros modos ou ferramentas. Confirme a capacidade na tarefa concreta. A chamada retorna imagem e, possivelmente, uma dica de saída; não há recibo por arquivo que prove quais referências foram aceitas.

Não foi observada integração que condicione a chamada de imagem ao código de saída do script. Portanto o PGG é **bloqueio operacional obrigatório**, com fingerprint e resultado registrados, não bloqueio técnico inviolável. O Gerador não inicia a chamada se o PGG estiver BLOQUEADO. Se uma referência essencial não puder ser fornecida, bloqueia apenas a página dependente e pode prosseguir com páginas independentes quando a continuidade permitir. Não remova personagem da narrativa para contornar capacidade desconhecida.

## 5. Preparar, gerar, verificar e corrigir

No pedido preparado, descreva cada personagem em bloco próprio e dentro de cada painel: ID/perfil, âncoras visíveis, referência correspondente, posição, ação, expressão, roupa, forma e estado. O manifesto registra o texto preparado e seu hash. Só registre texto transmitido e anexos enviados quando realmente observáveis; texto preparado não prova transmissão.

Após gerar, o Gerador e a inspeção semântica registram por personagem e painel: esperado, observado, evidência, gravidade (**CRITICAL**, **MAJOR**, **MINOR**, **ART_VARIATION**) e decisão (**PASS**, **FAIL**, **NOT_VERIFIABLE**, **NOT_APPLICABLE**, **ACCEPTABLE_VARIATION**). Rode `braincheck.py review` no manifesto. Um FAIL de identidade/cânone bloqueia; outras falhas bloqueiam se a consequência for material. Geometria sem impacto material é informativa/aceitável. `NOT_VERIFIABLE` mantém revisão pendente. O comando valida cobertura e coerência dos registros, não inspeciona pixels. Câmera, oclusão, distância, luz, expressão e perspectiva justificadas não são alteração canônica. NOT_APPLICABLE requer motivo; característica oculta não é característica alterada.

Uma candidata rejeitada não pode ser promovida a final nem a referência canônica. Preserve candidatas com erro, motivo e tentativa, em pasta de revisão fora da sequência numerada. Distinga candidata inicial/rejeitada/corrigida, aprovação técnica e aprovação autoral. Não apague a candidata que evidencia o erro.

Antes de cada tentativa adicional, identifique erro crítico/grave, consequência material, hipótese causal, mudança de estratégia e elementos a proteger; use correção localizada somente quando a capacidade estiver confirmada. Padrão operacional: no máximo três imagens por página (uma inicial e até duas adicionais). Não gere novamente por geometria, gosto ou variação aceitável. Após três imagens sem aprovação, interrompa e apresente o bloqueio ao autor. Não aprove falha crítica pelo limite. Revalide personagens, painéis, textos e elementos protegidos após correção.

## 6. Generation Trace Log (GTL)

Mantenha no pacote externo uma entrada por tentativa, conforme o objeto trace do modelo. Registre horário, capítulo/página/protocolo, manifesto/fingerprint, pedido preparado/hash, texto transmitido/hash se disponível, IDs/caminhos/ordem das referências preparadas e enviadas, PGG, ferramenta/versão observável, resposta/recibo, candidata, inspeção, falha, correção e resultado. Registre NÃO VERIFICÁVEL quando a interface não expõe um dado. Não preencha lacunas históricas nem salve credenciais/tokens.

## 7. Generation Efficiency Monitor (GEM)

Resuma os registros GTL somente quando houver dados. Conte páginas iniciadas/aprovadas/aprovadas na primeira tentativa, chamadas realizadas/rejeitadas, candidatas rejeitadas, correções, intervenções autorais, falhas por categoria e reincidências. Mantenha chamadas de ferramenta e créditos consumidos em campos/colunas distintos; rejeição não prova crédito consumido. Calcule taxas apenas sobre denominadores conhecidos e indique quantidade de páginas/ensaios. Não invente histórico nem trate a estimativa de 120 gerações por dia como limite oficial. O comando read-only metrics resume linhas JSONL do GTL e separa créditos conhecidos de chamadas sem dado de crédito.

## 8. Liberdade artística e autonomia

O PGG atua sobre identidade, estado, fonte, associação, sequência e integridade de dados; não pontua gosto artístico nem fixa pose/composição. O Organizador continua escolhendo de 1 a 9 painéis por intenção narrativa, sem preferência, quota, limite de elenco ou padrão geométrico. Splash page, formatos verticais/horizontais/diagonais, assimetria, perspectivas, escalas, cenas coletivas, romance, ação, suspense, pausa e variação de profundidade permanecem permitidos. Mudança de luz não é mudança de identidade. Não acrescente painéis ou personagens para satisfazer o validador.

Pedido do autor para um lote autoriza sua produção dentro do escopo; não peça confirmação por página. Resolva inconsistências com fontes já autorizadas. Peça intervenção só para conflito canônico, dado essencial indisponível, limitação impeditiva ou mudança narrativa/estratégia que exija nova autorização.

## 9. Retomada do Capítulo 12

A rota consultada é K:\meu-manga\2° temporada\Capitulo 12 - Paz pós-tempestade. A inspeção automática feita na implementação leu a sequência real no momento e confirmou arquivos numerados 001–028, consecutivos; o próximo número livre calculado é 029. Os manifestos existentes permanecem registros históricos v1.3. Não são convertidos retroativamente.

Para retomar o lote interrompido, valide cópias externas de execução dos manifestos originais `029.manifest.json`–`032.manifest.json` com `--compat-v1.4`; leia o storyboard associado e preserve os originais e fingerprints. A compatibilidade interpreta geometria sob v1.5, sem reescrever narrativa ou arquivo-fonte. Antes de página nova, confira a rota real com `sequence`; 029–032 são a faixa observada no pacote do lote, não uma constante nem autorização para sobrescrever.

## 10. Prompts oficiais curtos

### Organizador de Páginas

> Organize o trecho/capítulo conforme as regras e a hierarquia do Cérebro. Releia AGENTS.md, a entrada do Organizador, o índice e as notas v1.5 pertinentes; consulte fichas/fontes. Preserve roteiro, cânone e 1–9 painéis. Entregue storyboard com ordem, geometria aproximada como referência, falas literais, elenco/ID, posição, ação, expressão, perfis, transições, objetos e estados. Use o modelo JSON v1.5 externo. Rode braincheck.py validate e reporte fingerprint, bloqueios e pendências; não gere imagens nem declare referências enviadas.

### Gerador de Páginas

> Produza apenas o storyboard/lote autorizado fora do Cérebro. Releia AGENTS.md, a entrada do Gerador, o índice e as notas v1.5. Confira rota, storyboard, manifesto JSON e fontes canônicas; rode validate e gere somente com gate PRONTO/fingerprint atual. Preserve identidade, estado, contagem, ordem, eventos, texto e leitura. Geometria é flexível sem consequência material; nunca regenere só por percentuais. Inspecione cada personagem/painel e a página, registre `visual_review`, `page_review` e GTL, rode review e aplique o limite de três imagens. Não alegue recibos ausentes nem altere cânone ou páginas anteriores.

## 11. Limite comprovado

Os testes automatizados demonstram que os metadados e estruturas simulados são bloqueados/liberados conforme as regras locais. Eles não comprovam a qualidade semântica de gerações futuras, a identidade dos pixels, a aceitação individual de anexos ou uma barreira técnica contra chamadas diretas. A eficácia visual será medida nos próximos lotes com inspeção por painel e registros GTL.
