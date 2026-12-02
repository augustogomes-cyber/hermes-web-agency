# Checklist de QA — vídeo

Use este checklist em `qa-vN.md`. Marque **OK**, **FALHA** ou **N/A** e cite o timestamp exato quando houver falha (ex.: `01:23 áudio 0,5 s atrasado`).

## 1. Entrega

- [ ] O arquivo existe, abre e tem duração > 0.
- [ ] `ffprobe` confirma container, codec, resolução, fps e duração.
- [ ] O caminho entregue é o `renders/vN.mp4` correto (não uma versão antiga).
- [ ] Existe `entrega-vN.md` dizendo o que mudou.

## 2. Imagem

- [ ] Resolução e proporção batem com o plano (16:9, 9:16, 1:1).
- [ ] Sem barras pretas, cortes ou elementos fora de quadro.
- [ ] Sem flicker, frame congelado ou artefato de compressão visível.
- [ ] Texto legível em tela pequena (testar mentalmente em 360 px de largura).
- [ ] Paleta e tipografia consistentes com o plano.

## 3. Áudio

- [ ] Narração audível, sem clipping (picos abaixo de 0 dBFS).
- [ ] Sincronia narração/imagem dentro de ±0,2 s.
- [ ] Trilha abaixo da voz (ducking), sem competir com a narração.
- [ ] Sem silêncio morto no início/fim além de 0,5 s.
- [ ] Sem ruído, estalo ou corte seco de áudio.

## 4. Conteúdo

- [ ] O vídeo cumpre o objetivo do `brief.md`.
- [ ] Toda cena do `plano.md` está presente ou a ausência foi justificada.
- [ ] Nenhuma informação inventada (número, nome, prova, depoimento).
- [ ] Ortografia e gramática do texto em tela corretas (PT-BR).
- [ ] Chamada para ação (se prevista) aparece e fica legível.

## 5. Técnica

- [ ] Codec adequado ao destino (H.264/AAC para web e redes).
- [ ] Tamanho de arquivo razoável para o destino.
- [ ] Legendas queimadas ou `.srt` presentes quando pedido.
- [ ] Primeiro frame não é preto (a menos que o plano peça).
- [ ] Último frame fecha limpo, sem corte abrupto.

## Veredito

- **Aprovado** — todos os itens P0/P1 OK.
- **Aprovado com ressalvas** — só itens P2 pendentes, listados.
- **Reprovado** — qualquer P0/P1 falhou; listar o que corrigir e onde.

### Prioridade

- **P0** — impede a entrega (arquivo quebrado, sem áudio, conteúdo errado).
- **P1** — quebra a experiência (sincronia, texto ilegível, corte abrupto).
- **P2** — polimento (cor, transição, ritmo).
