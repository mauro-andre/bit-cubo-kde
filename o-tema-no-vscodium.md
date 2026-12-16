# O tema no VSCodium — a paleta da casa e o mapeamento

Sim, é possível — e são dois temas, no mesmo formato que o VSCodium (o VS Code aberto) já entende: um JSON com `colors` (as chaves de cor da workbench: `editor.background`, `sideBar.background`, `statusBar.background`…) e `tokenColors` (as cores de sintaxe por escopo TextMate). O tema virou extensão de tema (o `contributes.themes` do `package.json`), é escolhido em `Ctrl+K Ctrl+T` e pode seguir o tema do sistema operacional. A paleta da sala mapeia direto nas chaves — este capítulo é a paleta cravada nos dois temas e o mapeamento pronto.

Este arquivo é referência de marca (serve ao Bit Cubo OS e ao VSCodium); os valores são os mesmos do `app/tema.css` e do `ui/tema.css` da sala — a fonte de verdade é o tema da casa, não este texto.

## As duas paletas

### O escuro — a escala `navy` (o tema de sempre, inalterado)

| Papel | Hex | No VS Code (chave principal) |
|---|---|---|
| bg | `#060c11` | `editor.background`, `tab.activeBackground` |
| fundo-terminal | `#04070b` | `terminal.background` |
| barra-de-icones | `#04070b` | `activityBar.background` |
| surface | `#0d1620` | `sideBar.background`, `panel.background`, `editorWidget.background` |
| surface2 | `#0d1620` | `editor.lineHighlightBackground`, `input.background` |
| border | `#1e3242` | `editorGroup.border`, `panel.border`, `tab.border`, `sideBar.border` |
| border-forte | `#2a4054` | `scrollbarSlider.background`, bordas fortes |
| texto | `#d7e3ec` | `editor.foreground`, `foreground` |
| texto-suave | `#8fa6b8` | `descriptionForeground`, `tab.inactiveForeground`, `editorLineNumber` fraco |
| acento (teal) | `#1ecdbc` | `focusBorder`, `editorCursor.foreground`, `textLink.foreground`, `tab.activeBorderTop` |
| selecao | `#24394b` | `editor.selectionBackground`, `list.activeSelectionBackground` |
| positivo (verde) | `#21db97` | `gitDecoration.addedResourceForeground`, `editorGutter.addedBackground` |
| erro (vermelho) | `#ff6b6b` | `errorForeground`, `editorError.foreground`, `gitDecoration.deletedResourceForeground` |
| aviso (ambar) | `#d7a94f` | `editorWarning.foreground`, `gitDecoration.modifiedResourceForeground` |
| azul | `#044e7f` | `statusBar.background` (a âncora da marca) |
| sobre-acento | `#060c11` | `button.foreground`, `badge.foreground`, texto sobre o teal |
| overlay | `#00000099` | `widget.shadow` |
| alpha 1–5 | `#ffffff0a` `14` `1f` `29` `33` | véus de hover/realce |

### O claro — a escala `paper` (a cravada no `:root[data-bc-tema="claro"]`)

| Papel | Hex | No VS Code (chave principal) |
|---|---|---|
| surface | `#ffffff` | `editor.background`, `editorWidget.background`, `sideBar.background` (na sala o `surface` é o branco) |
| bg | `#eef3f7` | fundo da página; no VS Code, `tab.inactiveBackground`, `editorGroupHeader.tabsBackground` |
| surface2 | `#f5f8fa` | `editor.lineHighlightBackground`, `panel.background`, `terminal.background` |
| barra-de-icones | `#ffffff` | `activityBar.background` |
| border | `#d8e2ea` | `editorGroup.border`, `panel.border`, `tab.border`, `sideBar.border` |
| border-forte | `#c9d6e0` | `scrollbarSlider.background` |
| texto | `#1b3a57` | `editor.foreground`, `foreground` |
| texto-suave | `#587083` | `descriptionForeground`, `tab.inactiveForeground` |
| acento (teal) | `#23bdbc` | `activityBarBadge.background`, `badge.background`, `tab.activeBorderTop`, `terminal.ansiCyan` |
| acento-texto | `#0e7c77` | `focusBorder`, `editorCursor.foreground`, `textLink.foreground` (o teal legível sobre claro) |
| selecao | `#daf4f4` | `editor.selectionBackground`, `list.activeSelectionBackground` (16% de teal sobre o branco) |
| positivo (verde) | `#14764e` | `gitDecoration.addedResourceForeground`, `editorGutter.addedBackground` |
| erro (vermelho) | `#b91c1c` | `errorForeground`, `editorError.foreground` |
| aviso (ambar) | `#7a611b` | `editorWarning.foreground` |
| azul | `#2b5884` | `statusBar.background` (a âncora da marca no claro) |
| sobre-acento | `#060c11` | `button.foreground`, `badge.foreground` |
| sobre-azul | `#f5f8fa` | `statusBar.foreground` |
| alpha 1–5 | `#1b3a5708` `0d` `14` `1f` `29` | véus (tinta #1b3a57 em vez de branco) |
| sombra | `#1b3a5733` | `widget.shadow` |

A paleta `paper` inteira (o apoio dos semânticos claros): `paper-0` `#ffffff`, `paper-1` `#f7fafc`, `paper-2` `#f5f8fa`, `paper-3` `#eef3f7`, `paper-4` `#e4ebf1`, `paper-5` `#d8e2ea`, `paper-6` `#c9d6e0`, `paper-7` `#b8c7d4`, `paper-8` `#a9bccb`, `paper-9` `#8fa6b8`, `paper-10` `#6b8295`, `paper-11` `#587083`, `paper-12` `#1b3a57`.

### As 16 ANSI do terminal (o claro as crava; o escuro segue os defaults do xterm)

| ANSI | Claro | | ANSI | Claro |
|---|---|---|---|---|
| black | `#1b3a57` | | bright-black | `#5b7285` |
| red | `#b91c1c` | | bright-red | `#d64545` |
| green | `#178055` | | bright-green | `#21db97` |
| yellow | `#8a6d1f` | | bright-yellow | `#e0a82e` |
| blue | `#2b5884` | | bright-blue | `#3d7fb8` |
| magenta | `#7a537e` | | bright-magenta | `#a078aa` |
| cyan | `#23bdbc` | | bright-cyan | `#5ce0d0` |
| white | `#1b3a57` | | bright-white | `#060c11` |

## A sintaxe (o `tokenColors`)

No escuro a sala usa o **Dracula** (`ui/temas/dracula.json`) como tema do editor; no claro, o **bc-light** (base `vs` — a sintaxe herda do Light+ do VS Code e só as cores da workbench são sobrescritas). Abaixo, os dois convertidos para o formato de `tokenColors` do VS Code (a chave `scope` com a lista de escopos e `settings` com `foreground`/`fontStyle`), mais as regras do claro que fixam uma paleta de sintaxe coerente com a marca.

## Os temas prontos

Salve cada bloco como um `.json` (ex.: `bit-cubo-dark.json` e `bit-cubo-light.json`). As chaves que não estão aqui caem nos padrões do VS Code.

### `bit-cubo-dark.json`

```json
{
  "name": "Bit Cubo Dark",
  "type": "dark",
  "colors": {
    "editor.background": "#060c11",
    "editor.foreground": "#d7e3ec",
    "editor.lineHighlightBackground": "#0d1620",
    "editor.selectionBackground": "#24394b",
    "editor.selectionHighlightBackground": "#1ecdbc24",
    "editor.inactiveSelectionBackground": "#192a39",
    "editor.findMatchBackground": "#1ecdbc40",
    "editor.findMatchHighlightBackground": "#1ecdbc24",
    "editorCursor.foreground": "#1ecdbc",
    "editorLineNumber.foreground": "#4a6074",
    "editorLineNumber.activeForeground": "#d7e3ec",
    "editorIndentGuide.background": "#1e3242",
    "editorIndentGuide.activeBackground": "#2a4054",
    "editorWhitespace.foreground": "#1e3242",
    "editorBracketMatch.background": "#1ecdbc24",
    "editorBracketMatch.border": "#1ecdbc",
    "editorWidget.background": "#0d1620",
    "editorWidget.border": "#1e3242",
    "editorGroup.border": "#1e3242",
    "editorGroupHeader.tabsBackground": "#0d1620",
    "editorGroupHeader.tabsBorder": "#1e3242",
    "editorError.foreground": "#ff6b6b",
    "editorWarning.foreground": "#d7a94f",
    "editorInfo.foreground": "#1ecdbc",
    "editorHint.foreground": "#8fa6b8",
    "focusBorder": "#1ecdbc",
    "foreground": "#d7e3ec",
    "descriptionForeground": "#8fa6b8",
    "errorForeground": "#ff6b6b",
    "widget.border": "#1e3242",
    "widget.shadow": "#00000099",
    "activityBar.background": "#04070b",
    "activityBar.foreground": "#d7e3ec",
    "activityBar.inactiveForeground": "#6b8295",
    "activityBar.border": "#1e3242",
    "activityBar.activeBorder": "#1ecdbc",
    "activityBarBadge.background": "#1ecdbc",
    "activityBarBadge.foreground": "#060c11",
    "sideBar.background": "#0d1620",
    "sideBar.foreground": "#d7e3ec",
    "sideBar.border": "#1e3242",
    "sideBarTitle.foreground": "#8fa6b8",
    "sideBarSectionHeader.background": "#0d1620",
    "sideBarSectionHeader.foreground": "#d7e3ec",
    "sideBarSectionHeader.border": "#1e3242",
    "list.activeSelectionBackground": "#24394b",
    "list.activeSelectionForeground": "#d7e3ec",
    "list.inactiveSelectionBackground": "#192a39",
    "list.inactiveSelectionForeground": "#d7e3ec",
    "list.hoverBackground": "#152330",
    "list.hoverForeground": "#d7e3ec",
    "list.focusBackground": "#24394b",
    "list.focusForeground": "#d7e3ec",
    "list.focusOutline": "#1ecdbc",
    "list.highlightForeground": "#1ecdbc",
    "list.errorForeground": "#ff6b6b",
    "list.warningForeground": "#d7a94f",
    "statusBar.background": "#044e7f",
    "statusBar.foreground": "#d7e3ec",
    "statusBar.border": "#1e3242",
    "statusBar.noFolderBackground": "#044e7f",
    "statusBar.debuggingBackground": "#d7a94f",
    "statusBar.debuggingForeground": "#060c11",
    "statusBarItem.hoverBackground": "#ffffff14",
    "statusBarItem.remoteBackground": "#1ecdbc",
    "statusBarItem.remoteForeground": "#060c11",
    "titleBar.activeBackground": "#0d1620",
    "titleBar.activeForeground": "#d7e3ec",
    "titleBar.inactiveBackground": "#060c11",
    "titleBar.inactiveForeground": "#8fa6b8",
    "titleBar.border": "#1e3242",
    "tab.activeBackground": "#060c11",
    "tab.activeForeground": "#d7e3ec",
    "tab.activeBorderTop": "#1ecdbc",
    "tab.inactiveBackground": "#0d1620",
    "tab.inactiveForeground": "#8fa6b8",
    "tab.hoverBackground": "#152330",
    "tab.border": "#1e3242",
    "panel.background": "#0d1620",
    "panel.border": "#1e3242",
    "panelTitle.activeForeground": "#d7e3ec",
    "panelTitle.inactiveForeground": "#8fa6b8",
    "panelTitle.activeBorder": "#1ecdbc",
    "terminal.background": "#04070b",
    "terminal.foreground": "#d7e3ec",
    "terminalCursor.foreground": "#1ecdbc",
    "terminal.selectionBackground": "#24394b",
    "button.background": "#1ecdbc",
    "button.foreground": "#060c11",
    "button.hoverBackground": "#1ecdbce6",
    "button.secondaryBackground": "#0d1620",
    "button.secondaryForeground": "#d7e3ec",
    "input.background": "#0d1620",
    "input.border": "#1e3242",
    "input.foreground": "#d7e3ec",
    "input.placeholderForeground": "#8fa6b8",
    "dropdown.background": "#0d1620",
    "dropdown.border": "#1e3242",
    "dropdown.foreground": "#d7e3ec",
    "badge.background": "#1ecdbc",
    "badge.foreground": "#060c11",
    "textLink.foreground": "#1ecdbc",
    "textLink.activeForeground": "#1ecdbc",
    "textBlockQuote.background": "#0d1620",
    "textCodeBlock.background": "#0d1620",
    "notifications.background": "#0d1620",
    "notifications.foreground": "#d7e3ec",
    "notifications.border": "#1e3242",
    "scrollbarSlider.background": "#2a4054",
    "scrollbarSlider.hoverBackground": "#4a6074",
    "scrollbarSlider.activeBackground": "#6b8295",
    "gitDecoration.addedResourceForeground": "#21db97",
    "gitDecoration.modifiedResourceForeground": "#d7a94f",
    "gitDecoration.deletedResourceForeground": "#ff6b6b",
    "gitDecoration.untrackedResourceForeground": "#8fa6b8",
    "gitDecoration.ignoredResourceForeground": "#4a6074",
    "gitDecoration.conflictingResourceForeground": "#d7a94f",
    "diffEditor.insertedTextBackground": "#0f2a2c",
    "diffEditor.removedTextBackground": "#251e27",
    "editorGutter.addedBackground": "#21db97",
    "editorGutter.modifiedBackground": "#d7a94f",
    "editorGutter.deletedBackground": "#ff6b6b",
    "minimap.background": "#060c11",
    "breadcrumb.foreground": "#8fa6b8",
    "breadcrumb.focusForeground": "#d7e3ec",
    "peekView.border": "#1ecdbc",
    "peekViewEditor.background": "#0d1620",
    "peekViewResult.background": "#0d1620",
    "peekViewTitle.background": "#0d1620"
  },
  "tokenColors": [
    { "scope": ["comment", "punctuation.definition.comment"], "settings": { "foreground": "#6272a4" } },
    { "scope": ["string"], "settings": { "foreground": "#f1fa8c" } },
    { "scope": ["constant.numeric", "constant.language", "constant.character", "constant.other"], "settings": { "foreground": "#bd93f9" } },
    { "scope": ["constant.character.escaped", "constant.character.escape"], "settings": { "foreground": "#ff79c6" } },
    { "scope": ["variable.other.readwrite.instance"], "settings": { "foreground": "#ffb86c" } },
    { "scope": ["variable.parameter"], "settings": { "foreground": "#ffb86c", "fontStyle": "italic" } },
    { "scope": ["keyword", "storage"], "settings": { "foreground": "#ff79c6" } },
    { "scope": ["storage.type"], "settings": { "foreground": "#8be9fd", "fontStyle": "italic" } },
    { "scope": ["entity.name.class"], "settings": { "foreground": "#50fa7b", "fontStyle": "underline" } },
    { "scope": ["entity.other.inherited-class"], "settings": { "foreground": "#50fa7b", "fontStyle": "italic underline" } },
    { "scope": ["entity.name.function"], "settings": { "foreground": "#50fa7b" } },
    { "scope": ["entity.name.tag"], "settings": { "foreground": "#ff79c6" } },
    { "scope": ["entity.other.attribute-name"], "settings": { "foreground": "#50fa7b" } },
    { "scope": ["support.function"], "settings": { "foreground": "#8be9fd" } },
    { "scope": ["support.constant"], "settings": { "foreground": "#6be5fd" } },
    { "scope": ["support.type", "support.class"], "settings": { "foreground": "#66d9ef", "fontStyle": "italic" } },
    { "scope": ["invalid"], "settings": { "foreground": "#f8f8f0", "background": "#ff79c6" } },
    { "scope": ["invalid.deprecated"], "settings": { "foreground": "#f8f8f0", "background": "#bd93f9" } },
    { "scope": ["markup.deleted"], "settings": { "foreground": "#ff79c6" } },
    { "scope": ["markup.inserted"], "settings": { "foreground": "#50fa7b" } },
    { "scope": ["markup.changed"], "settings": { "foreground": "#e6db74" } },
    { "scope": ["message.error"], "settings": { "foreground": "#f83333" } }
  ]
}
```

### `bit-cubo-light.json`

```json
{
  "name": "Bit Cubo Light",
  "type": "light",
  "colors": {
    "editor.background": "#ffffff",
    "editor.foreground": "#1b3a57",
    "editor.lineHighlightBackground": "#f5f8fa",
    "editor.selectionBackground": "#daf4f4",
    "editor.selectionHighlightBackground": "#23bdbc24",
    "editor.inactiveSelectionBackground": "#e4ebf1",
    "editor.findMatchBackground": "#23bdbc40",
    "editor.findMatchHighlightBackground": "#23bdbc24",
    "editorCursor.foreground": "#0e7c77",
    "editorLineNumber.foreground": "#8fa6b8",
    "editorLineNumber.activeForeground": "#587083",
    "editorIndentGuide.background": "#e4ebf1",
    "editorIndentGuide.activeBackground": "#c9d6e0",
    "editorWhitespace.foreground": "#d8e2ea",
    "editorBracketMatch.background": "#23bdbc24",
    "editorBracketMatch.border": "#0e7c77",
    "editorWidget.background": "#ffffff",
    "editorWidget.border": "#d8e2ea",
    "editorGroup.border": "#d8e2ea",
    "editorGroupHeader.tabsBackground": "#eef3f7",
    "editorGroupHeader.tabsBorder": "#d8e2ea",
    "editorError.foreground": "#b91c1c",
    "editorWarning.foreground": "#7a611b",
    "editorInfo.foreground": "#0e7c77",
    "editorHint.foreground": "#587083",
    "focusBorder": "#0e7c77",
    "foreground": "#1b3a57",
    "descriptionForeground": "#587083",
    "errorForeground": "#b91c1c",
    "widget.border": "#d8e2ea",
    "widget.shadow": "#1b3a5733",
    "activityBar.background": "#ffffff",
    "activityBar.foreground": "#1b3a57",
    "activityBar.inactiveForeground": "#6b8295",
    "activityBar.border": "#d8e2ea",
    "activityBar.activeBorder": "#23bdbc",
    "activityBarBadge.background": "#23bdbc",
    "activityBarBadge.foreground": "#060c11",
    "sideBar.background": "#f5f8fa",
    "sideBar.foreground": "#1b3a57",
    "sideBar.border": "#d8e2ea",
    "sideBarTitle.foreground": "#587083",
    "sideBarSectionHeader.background": "#f5f8fa",
    "sideBarSectionHeader.foreground": "#1b3a57",
    "sideBarSectionHeader.border": "#d8e2ea",
    "list.activeSelectionBackground": "#daf4f4",
    "list.activeSelectionForeground": "#1b3a57",
    "list.inactiveSelectionBackground": "#e4ebf1",
    "list.inactiveSelectionForeground": "#1b3a57",
    "list.hoverBackground": "#e4ebf1",
    "list.hoverForeground": "#1b3a57",
    "list.focusBackground": "#daf4f4",
    "list.focusForeground": "#1b3a57",
    "list.focusOutline": "#0e7c77",
    "list.highlightForeground": "#0e7c77",
    "list.errorForeground": "#b91c1c",
    "list.warningForeground": "#7a611b",
    "statusBar.background": "#2b5884",
    "statusBar.foreground": "#f5f8fa",
    "statusBar.border": "#2b5884",
    "statusBar.noFolderBackground": "#2b5884",
    "statusBar.debuggingBackground": "#7a611b",
    "statusBar.debuggingForeground": "#ffffff",
    "statusBarItem.hoverBackground": "#1b3a5714",
    "statusBarItem.remoteBackground": "#23bdbc",
    "statusBarItem.remoteForeground": "#060c11",
    "titleBar.activeBackground": "#ffffff",
    "titleBar.activeForeground": "#1b3a57",
    "titleBar.inactiveBackground": "#eef3f7",
    "titleBar.inactiveForeground": "#587083",
    "titleBar.border": "#d8e2ea",
    "tab.activeBackground": "#ffffff",
    "tab.activeForeground": "#1b3a57",
    "tab.activeBorderTop": "#23bdbc",
    "tab.inactiveBackground": "#eef3f7",
    "tab.inactiveForeground": "#587083",
    "tab.hoverBackground": "#e4ebf1",
    "tab.border": "#d8e2ea",
    "panel.background": "#f5f8fa",
    "panel.border": "#d8e2ea",
    "panelTitle.activeForeground": "#1b3a57",
    "panelTitle.inactiveForeground": "#587083",
    "panelTitle.activeBorder": "#23bdbc",
    "terminal.background": "#f5f8fa",
    "terminal.foreground": "#1b3a57",
    "terminalCursor.foreground": "#0e7c77",
    "terminal.selectionBackground": "#daf4f4",
    "terminal.ansiBlack": "#1b3a57",
    "terminal.ansiRed": "#b91c1c",
    "terminal.ansiGreen": "#178055",
    "terminal.ansiYellow": "#8a6d1f",
    "terminal.ansiBlue": "#2b5884",
    "terminal.ansiMagenta": "#7a537e",
    "terminal.ansiCyan": "#23bdbc",
    "terminal.ansiWhite": "#1b3a57",
    "terminal.ansiBrightBlack": "#5b7285",
    "terminal.ansiBrightRed": "#d64545",
    "terminal.ansiBrightGreen": "#21db97",
    "terminal.ansiBrightYellow": "#e0a82e",
    "terminal.ansiBrightBlue": "#3d7fb8",
    "terminal.ansiBrightMagenta": "#a078aa",
    "terminal.ansiBrightCyan": "#5ce0d0",
    "terminal.ansiBrightWhite": "#060c11",
    "button.background": "#23bdbc",
    "button.foreground": "#060c11",
    "button.hoverBackground": "#23bdbce6",
    "button.secondaryBackground": "#eef3f7",
    "button.secondaryForeground": "#1b3a57",
    "input.background": "#ffffff",
    "input.border": "#d8e2ea",
    "input.foreground": "#1b3a57",
    "input.placeholderForeground": "#587083",
    "dropdown.background": "#ffffff",
    "dropdown.border": "#d8e2ea",
    "dropdown.foreground": "#1b3a57",
    "badge.background": "#23bdbc",
    "badge.foreground": "#060c11",
    "textLink.foreground": "#0e7c77",
    "textLink.activeForeground": "#0e7c77",
    "textBlockQuote.background": "#f5f8fa",
    "textCodeBlock.background": "#f5f8fa",
    "notifications.background": "#ffffff",
    "notifications.foreground": "#1b3a57",
    "notifications.border": "#d8e2ea",
    "scrollbarSlider.background": "#c9d6e0",
    "scrollbarSlider.hoverBackground": "#b8c7d4",
    "scrollbarSlider.activeBackground": "#8fa6b8",
    "gitDecoration.addedResourceForeground": "#14764e",
    "gitDecoration.modifiedResourceForeground": "#7a611b",
    "gitDecoration.deletedResourceForeground": "#b91c1c",
    "gitDecoration.untrackedResourceForeground": "#587083",
    "gitDecoration.ignoredResourceForeground": "#8fa6b8",
    "gitDecoration.conflictingResourceForeground": "#7a611b",
    "diffEditor.insertedTextBackground": "#e8f1ed",
    "diffEditor.removedTextBackground": "#f8e8e8",
    "editorGutter.addedBackground": "#14764e",
    "editorGutter.modifiedBackground": "#7a611b",
    "editorGutter.deletedBackground": "#b91c1c",
    "minimap.background": "#ffffff",
    "breadcrumb.foreground": "#587083",
    "breadcrumb.focusForeground": "#1b3a57",
    "peekView.border": "#0e7c77",
    "peekViewEditor.background": "#f5f8fa",
    "peekViewResult.background": "#f5f8fa",
    "peekViewTitle.background": "#f5f8fa"
  },
  "tokenColors": [
    { "scope": ["comment", "punctuation.definition.comment"], "settings": { "foreground": "#587083", "fontStyle": "italic" } },
    { "scope": ["string"], "settings": { "foreground": "#14764e" } },
    { "scope": ["constant.numeric", "constant.language", "constant.character", "constant.other"], "settings": { "foreground": "#7a537e" } },
    { "scope": ["variable.other.readwrite.instance"], "settings": { "foreground": "#7a611b" } },
    { "scope": ["variable.parameter"], "settings": { "foreground": "#7a537e", "fontStyle": "italic" } },
    { "scope": ["keyword", "storage"], "settings": { "foreground": "#2b5884" } },
    { "scope": ["storage.type"], "settings": { "foreground": "#2b5884", "fontStyle": "italic" } },
    { "scope": ["entity.name.class", "entity.other.inherited-class"], "settings": { "foreground": "#2b5884" } },
    { "scope": ["entity.name.function"], "settings": { "foreground": "#0e7c77" } },
    { "scope": ["entity.name.tag"], "settings": { "foreground": "#2b5884" } },
    { "scope": ["entity.other.attribute-name"], "settings": { "foreground": "#0e7c77" } },
    { "scope": ["support.function"], "settings": { "foreground": "#0e7c77" } },
    { "scope": ["support.constant"], "settings": { "foreground": "#2b5884" } },
    { "scope": ["support.type", "support.class"], "settings": { "foreground": "#2b5884" } },
    { "scope": ["invalid"], "settings": { "foreground": "#ffffff", "background": "#b91c1c" } },
    { "scope": ["markup.deleted"], "settings": { "foreground": "#b91c1c" } },
    { "scope": ["markup.inserted"], "settings": { "foreground": "#14764e" } },
    { "scope": ["markup.changed"], "settings": { "foreground": "#7a611b" } }
  ]
}
```

## Como aplicar

### A extensão de tema (o caminho do OS)

Uma pasta com o `package.json` e os dois JSONs — o `contributes.themes` registra os dois temas, e o VSCodium passa a oferecê-los em `Ctrl+K Ctrl+T`:

```text
bit-cubo-theme/
  package.json
  themes/bit-cubo-dark.json
  themes/bit-cubo-light.json
```

```json
{
  "name": "bit-cubo-theme",
  "displayName": "Bit Cubo",
  "version": "1.0.0",
  "engines": { "vscode": "^1.80.0" },
  "contributes": {
    "themes": [
      { "label": "Bit Cubo Dark", "uiTheme": "vs-dark", "path": "./themes/bit-cubo-dark.json" },
      { "label": "Bit Cubo Light", "uiTheme": "vs", "path": "./themes/bit-cubo-light.json" }
    ]
  }
}
```

No VSCodium as extensões moram em `~/.vscode-oss/extensions/` — copiar a pasta para lá (ou `codium --install-extension`) basta; a extensão de tema não precisa de build nem de Marketplace.

### O teste rápido, sem extensão

Para ver antes de empacotar, cole o objeto `colors` de um tema em `workbench.colorCustomizations` no `settings.json` (o tema base precisa estar ativo; as chaves de `tokenColors` exigem a extensão).

### O seletor que segue o SO

É o que dá o «padrão light e dark» do OS: o VSCodium acompanha o tema do sistema quando `window.autoDetectColorScheme` está ligado, alternando entre os dois temas nomeados:

```json
{
  "window.autoDetectColorScheme": true,
  "workbench.preferredDarkColorTheme": "Bit Cubo Dark",
  "workbench.preferredLightColorTheme": "Bit Cubo Light"
}
```

## De onde cada valor saiu

A paleta e o mapeamento são derivados do tema da sala (`app/tema.css` e `ui/tema.css`), com a paridade entre as duas aplicações mordida por teste; a sintaxe do escuro é o Dracula da casa (`ui/temas/dracula.json`) e a do claro herda do `bc-light` (`ui/temas/bc-light.json`, base `vs`) com a paleta da marca. As chaves `terminal.ansi*` do claro são as 16 cravadas no `:root[data-bc-tema="claro"]`; no escuro, a sala não as crava (os defaults do xterm valem). As cores derivadas por `color-mix` foram convertidas para hex aproximado: a seleção do claro (16% de teal sobre branco) rende `#daf4f4`, e os fundos de diff (`estado-adicionado`/`estado-removido`, 10% sobre a superfície) rendem `#0f2a2c`/`#251e27` no escuro e `#e8f1ed`/`#f8e8e8` no claro.
