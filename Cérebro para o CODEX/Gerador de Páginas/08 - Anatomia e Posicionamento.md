---
id: protocolo-08-anatomia-e-posicionamento
tipo: protocolo-producao
agente: gerador-de-paginas
status: ATIVO
versao: 1.6
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, gerador]
---

# Anatomia e Posicionamento

Valide número de membros/dedos, articulações, pose, centro de massa, apoio, contato, escala, perspectiva e sobreposição. Cheque personagem inteira quando enquadrada e membros dentro dos limites do quadro. Registre quando crop foi planejado. Verifique posições relativas, orientação, mãos ocupadas, eixo e profundidade.

Corrija artefato anatômico apenas sem trocar ação, gesto, identidade ou contato. Se correção muda significado, solicite nova direção. Mãos/pés extras, membro fundido, arma atravessando corpo ou personagem flutuando são defeitos relevantes, não detalhe cosmético.

## Versão 1.1 — Lateralidade
Compare direita/esquerda anatômica separadamente do lado da imagem. Registre mão/perna usada, membro de apoio e ocupado, posição do tronco/quadril, trajetória, alvo e ponto de contato. Verifique pose contra coreografia, não apenas anatomia isolada. Não espelhe ação para conveniência de composição.

Se o lado essencial não puder ser visto por ângulo, crop, sobreposição ou baixa resolução, marque NÃO VERIFICÁVEL e proponha reenquadramento. Não declarar lateralidade correta por inferência da posição na tela. Mantenha a arte dinâmica se membro e contato forem legíveis.

## Lateralidade VIL v1.6
No registro, use campos separados `anatomical_side` e `image_side` quando esquerda/direita importar. Compare o lado anatômico com a fonte/estado. Um espelhamento que troca o lado canônico é falha; enquadramento sem visibilidade suficiente é `NOT_VERIFIABLE`, não erro confirmado.
