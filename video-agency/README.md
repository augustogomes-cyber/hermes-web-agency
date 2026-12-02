# Video Agency — workspace compartilhado

Pasta de trabalho da equipe de vídeo do Hermes:

| Bot | Perfil | Papel |
|---|---|---|
| Coordenador de Edição | `coordenador-edicao` | Briefing, plano, delegação, aprovação final |
| Editor de Vídeo | `editor-video` | Render, corte, narração, legenda, montagem |
| Verificador de QA | `verificador-qa` | Auditoria técnica e de conteúdo, veredito |

## Onde ficam os projetos

```
%LOCALAPPDATA%\hermes\video-agency\projects\<slug>\
```

No PowerShell:

```
C:\Users\estud\AppData\Local\hermes\video-agency\projects\<slug>\
```

## Estrutura de um projeto

```
brief.md          # o que o cliente pediu (coordenador)
plano.md          # plano de edição aprovado (coordenador)
video.json        # cenas: blend + render + narração (editor)
renders/v1.mp4    # cada versão entregue (editor)
entrega-v1.md     # o que mudou nesta versão (editor)
qa-v1.md          # auditoria da versão (verificador)
final.mp4         # versão aprovada (editor)
```

## Regra de ouro

O vídeo só está pronto quando o **MP4 final aparece no chat**:

```
MEDIA:C:\caminho\absoluto\final.mp4
```

Nunca peça ao usuário para abrir o Blender, salvar `.blend` ou clicar em Render.

## Documentos da equipe

- [`handoff.md`](handoff.md) — protocolo de passagem de bastão entre os bots.
- [`checklist-qa.md`](checklist-qa.md) — checklist usado pelo verificador.
- [`templates/brief-video.md`](templates/brief-video.md) — briefing.
- [`templates/plano-edicao.md`](templates/plano-edicao.md) — plano de edição.

## Ferramentas

- Skill `video-studio-3d2d` — Blender + TTS + ffmpeg (`studio.py`).
- Skill `video-editing` — `video_toolkit.py` para corte, legenda, silêncio, reframe.
- `%LOCALAPPDATA%\hermes\video-studio\studio.py` — CLI do estúdio.
