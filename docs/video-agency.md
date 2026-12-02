# Equipe de vídeo

Os três bots de vídeo usam o mesmo modelo de handoff da agência de sites, com um workspace próprio.

## Workspace

```
%LOCALAPPDATA%\hermes\video-agency\
├── README.md
├── handoff.md            # protocolo de passagem de bastão
├── checklist-qa.md       # checklist usado pelo verificador
├── templates\
│   ├── brief-video.md
│   └── plano-edicao.md
└── projects\<slug>\
    ├── brief.md
    ├── plano.md
    ├── video.json
    ├── renders\v1.mp4
    ├── entrega-v1.md
    ├── qa-v1.md
    └── final.mp4
```

## Fluxo

```
briefing → plano → render → QA → (reprova) → render v2 → QA → entrega
   CE        CE      EV      VQ                  EV        VQ      CE
```

- **CE** = Coordenador de Edição (`coordenador-edicao`)
- **EV** = Editor de Vídeo (`editor-video`)
- **VQ** = Verificador de QA (`verificador-qa`)

## Regras

1. O coordenador não renderiza; o editor não aprova; o verificador não edita.
2. Cada versão gera `renders/vN.mp4` e `entrega-vN.md`. Nunca sobrescreva.
3. O QA cita timestamp e prioridade (P0/P1/P2).
4. O vídeo só é entregue com `MEDIA:<caminho absoluto>` no chat.
5. Nunca peça ao usuário para abrir o Blender ou clicar em Render.

## Skills usadas

- `video-studio-3d2d` — Blender headless, Edge TTS, legendas, montagem.
- `video-editing` — corte, silêncio, reframe, cor, legendas via `video_toolkit.py`.

## Ferramenta

`%LOCALAPPDATA%\hermes\video-studio\studio.py`

```bash
python studio.py init  "C:\videos\meu-projeto"
python studio.py make  video.json
```
