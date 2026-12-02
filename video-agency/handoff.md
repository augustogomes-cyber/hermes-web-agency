# Protocolo de handoff — equipe de vídeo

Toda passagem de bastão usa `message_agent` e **sempre** aponta para arquivos no projeto, nunca só para texto no chat. Assim qualquer bot consegue retomar sem depender do histórico de outro.

## Formato da mensagem

```
PROJETO: <slug>  (<caminho absoluto>)
TAREFA: <o que você precisa que eu faça>
ENTRADAS: <arquivos que você deve ler primeiro>
SAÍDA ESPERADA: <arquivo(s) que você deve gravar>
PRAZO: <quando>
CRITÉRIOS DE ACEITE: <como sei que está pronto>
```

## Fluxo normal

1. **Coordenador → Editor**
   - Entradas: `brief.md`, `plano.md`.
   - Saída esperada: `video.json`, `renders/v1.mp4`, `entrega-v1.md`.

2. **Coordenador → Verificador**
   - Entradas: `plano.md`, `renders/v1.mp4`, `entrega-v1.md`, `brief.md`.
   - Saída esperada: `qa-v1.md` com veredito **Aprovado** ou **Reprovado**.

3. **Coordenador → Editor (reprovação)**
   - Entradas: `qa-v1.md`.
   - Saída esperada: `renders/v2.mp4`, `entrega-v2.md`.

4. **Coordenador → Usuário (aprovação)**
   - Copia a versão aprovada para `final.mp4`.
   - Responde com resumo e `MEDIA:<caminho absoluto de final.mp4>`.

## Regras

- Uma versão por rodada. Não sobrescreva `v1`; crie `v2`, `v3`.
- O verificador **não** edita. O editor **não** aprova o próprio trabalho.
- Se faltar informação, o coordenador pergunta **uma vez** ao usuário e propõe defaults.
- Se uma ferramenta falhar (Blender/MCP), o editor usa o caminho headless (`studio.py`) e registra a decisão em `entrega-vN.md`.
- Nunca invente tempo de vídeo, cena ou narração: descreva o que foi de fato renderizado.
