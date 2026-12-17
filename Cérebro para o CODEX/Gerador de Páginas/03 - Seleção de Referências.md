---
id: protocolo-03-selecao-de-referencias
tipo: protocolo-producao
agente: gerador-de-paginas
status: ATIVO
versao: 1.6
compatibilidade_operacional: 1.6
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, gerador]
---

# Seleção de Referências

Selecione o menor conjunto que preserve identidade, roupa/forma, local, continuidade e perfil gráfico. Para cada arquivo registre ID, caminho, papel, personagem/cena associada, encontrado/lido/visualmente inspecionado e realmente enviado. Não presuma que a ferramenta associa referências ao personagem certo; escreva essa correspondência no prompt.

Auditoria de produção anterior relatou sucesso até cinco imagens de referência e falha com seis. Trate **5 como limite operacional provisório**, teste a capacidade atual de forma segura antes de afirmar compatibilidade e siga limite menor se ferramenta impuser. Não instale ou modifique ferramenta. Se faltar referência essencial, proponha seleção/corte derivado apenas em área temporária autorizada, ou peça solução; não descarte silenciosamente.

Não altere originais do Cérebro. Diferencie ficha de identidade de referência de composição. Uma arte com bordas/quadros decorativos não deve guiar layout se o storyboard não quiser essas molduras. Considere referências de forma/roupa separadas; qualquer método de crop/sheet/staging deve ser testado, não presumido.

## Versão 1.1 — Estados de consulta e identidade
Diferencie referência localizada, aberta/lida, imagem inspecionada, enviada à ferramenta e regra aplicada. Registre caminho/ID, personagem/forma/peça/local associado e finalidade. Hash só quando os bytes originais estiverem acessíveis. Nunca marque como enviada uma imagem apenas mencionada.

O número máximo observado continua provisório; não transforme cinco referências em limite universal. Se ferramenta atual impuser limite, registre evidência e selecione por prioridade sem descartar uma referência essencial silenciosamente. Não use imagem gerada anteriormente como autoridade superior ao guia canônico. Recortes/pranchas só se forem viáveis e autorizados; os originais permanecem intactos.

## Versão 1.2 — Referências associadas ao perfil
Para cada referência, confirme o personagem e perfil operacional, a peça/forma/penteado, a cena e sua finalidade. Use o figurino e a referência capilar vigentes. Não misture imagens de roupa de capítulos diferentes, não use uma referência de estilo ou cenário para inferir aparência e não propague erros de arte anterior. Registre evidência de inspeção e envio; imagem apenas listada/anexada não prova que foi analisada ou encaminhada. Não omita referência essencial silenciosamente.

## RBS v1.4
Confirme ID visual, perfil, finalidade, validade, hash e estados de cada arquivo. Inspeção semântica é distinta do hash; estilo/ambiente não representa identidade. Registre preparada/enviada/aceita somente na etapa observada; sem recibo use NÃO VERIFICÁVEL. Siga [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]].

## Entrega de referências v1.6
Para cada arquivo registre `prepared_status`, `attached_status`, `transmitted_status` e `tool_acceptance_status` separadamente, com hashes e evidências quando observados. Antes da chamada, confirme rota suportada para ferramenta/modo/sessão atual. Referência essencial sem rota conhecida bloqueia `OPERATIONAL_READY`. Após chamada transmitida, referência essencial preparada mas não anexada bloqueia a execução registrada. `UNKNOWN` fica desconhecido.

ASL usa referências `STYLE` próprias, sem vínculo de personagem. Não use automaticamente folhas compostas nem sacrifique referência canônica essencial por um gabarito. Um limite de referências só vale para o contexto em que foi comprovado.
