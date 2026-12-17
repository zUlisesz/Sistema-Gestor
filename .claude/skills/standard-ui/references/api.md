# API de `Standard` (`import Standard as stx`) — 0.1.0b1

Firmas reales del paquete (`standard/Standard/`). Si algo no está aquí, lee `visual.py`, `functional.py` y `tokens.py`: no inventes parámetros. `Kind = "accent" | "ok" | "warn" | "error" | "neutral"`. `Handler` = `Callable[[ft.Event], Any] | None`.

## Tokens y helpers (`tokens.py`, reexportados con `from .tokens import *`)

| Nombre | Qué es |
| --- | --- |
| `setup_page(page, title="Estándar UI", dark=False)` | Registra fuentes, `page.theme`, `page.dark_theme`, fondo. **Antes de `page.render`.** |
| `set_dark(page, dark)` | Cambia `page.theme_mode` y hace `page.update()`. |
| `build_theme(palette) -> ft.Theme`, `color_scheme(palette)` | Tema completo de un modo. |
| `LIGHT`, `DARK`, `Palette` | Paletas (hex). Solo para `build_theme` y para esperar el fondo en capturas. |
| Roles | `BG`, `SURFACE`, `SURFACE_2`, `LINE`, `INK`, `INK_2`, `MUTED`, `ACCENT`, `ON_ACCENT`, `ACCENT_SOFT`, `ACCENT_INK`, `HERO`, `ON_HERO`, `ERROR`, `ON_ERROR`, `ERROR_SOFT`, `INVERSE`, `ON_INVERSE`, `INVERSE_ACCENT`, `OK`, `OK_SOFT`, `WARN`, `WARN_SOFT`, `CATEGORY` (5), `ON_CATEGORY`, `ON_CATEGORY_1`. Son nombres de color del tema (`ft.Colors.PRIMARY`…), no hex. |
| `category(i) -> (fondo, texto)` | Color de categoría cíclico (avatares, departamentos). |
| `tint(color, opacidad)` | Rol u hex con opacidad. |
| `shadow(level=2)`, `glow(color=ACCENT)`, `ring(color=ACCENT)` | Listas de `ft.BoxShadow`: elevación 1 control / 2 tarjeta / 3 diálogo; halo de color; anillo de foco. |
| Forma | `R_CARD=28`, `R_BLOCK=22`, `R_TILE=20`, `R_BUTTON=18`, `R_FIELD=16`, `R_ICON=16`, `R_CHECK=8`, `PILL=999`, `H_CONTROL=48` |
| Tipografía | `SANS="Inter"`, `MONO="JetBrains Mono"`, `FONTS`, `W = ft.FontWeight` |
| `Text(value, size=15, color=INK, weight=W_400, **kw)` | Cuerpo en Inter. |
| `Display(value, size=19, color=INK, **kw)` | Títulos y cifras: Inter 600, tracking negativo. |
| `Mono(value, size=13, color=MUTED, **kw)` | Importes, fechas, códigos. |
| `Label(value, color=INK_2)` | Etiqueta de campo 13/500. |
| `CodeTag(value, **kw)` | Rótulo mono 11 («ft.TextField»). |
| `Span(value, kind="plain"\|"strong"\|"code")` | `ft.TextSpan` para `ft.Text(spans=[...])`. |
| `Surface(content, *, level=2, bgcolor=SURFACE, radius=R_CARD, padding=24, **kw)` | `ft.Container` con la elevación del estándar. |

## Visuales (`visual.py`)

```python
Card(content=None, heading=None, tag=None, *, padding=24, spacing=16, level=2, col=None, expand=None)
StatCard(label_text, value, kind="neutral", caption=None, *, col=None, expand=None)   # kind: hero|neutral|accent|ok|warn|error
IconBadge(icon, kind="accent", size=44)
Avatar(initials, index=0, size=44, ring=False)
AvatarGroup(people, caption=None, size=44, overlap=10)
Badge(label_text, kind="ok", dot=True)
CategoryDot(label_text, index=0)
InfoStrip(items)
Swatch(color, size=40)
Button(label_text, variant="primary", on_click=None, icon=None, disabled=False, expand=None, height=48)
    # variant: primary | tonal | elevated | secondary | ghost | danger
IconButton(icon, variant="filled", on_click=None, tooltip=None, size=48)   # filled | tonal | plain
Chip(label_text, selected=False, on_click=None, on_delete=None)
ProgressBar(value, label_text=None, detail=None, expand=None)              # value None = indeterminada
ProgressRing(value, size=64, stroke=7, show_label=True)
Skeleton(widths=(0.6, 0.9, 0.75), height=14)
ListItem(title, subtitle=None, initial=None, index=0, selected=False, on_click=None, key=None)
TableColumn(key, label="", numeric=False, mono=False)
DataTable(columns, rows, selected=None, on_select=None, expand=None)      # rows: dicts {key: str|número|control}
ToastBody(message, action=None, on_action=None, icon=CHECK_ROUNDED)        # aviso en línea
show_toast(page, message, action=None, on_action=None, icon=CHECK_ROUNDED, duration=4000)   # ft.SnackBar flotante
ModalBody(heading, message, icon=None, kind="error", actions=(), tag=None)
Modal(heading, message, actions=(), icon=None, kind="error", on_dismiss=None, width=380)   # ft.AlertDialog
NavItem(key, label, icon, selected_icon=None)
Brand(letter="o", size=44)
AppBar(title, actions=(), leading=None)
NavRail(items, value, on_change=None, leading=None)     # on_change(key)
NavBar(items, value, on_change=None)                    # barra inferior móvil; on_change(key)
```

Funciones normales (aceptan `col` en un `ResponsiveRow` o son planas): todas las de esta sección; ninguna es `@ft.component`, así que **también sirven dentro de un handler**.

## Con estado (`functional.py`) — son `@ft.component`

```python
Option(key, label="")                                   # o simples strings
Input(label_text, value="", hint=None, prefix=None, helper=None, validate=None, on_change=None,
      monospace=False, password=False, expand=None)     # validate(valor) -> mensaje de error | None
Select(label_text, options, value=None, on_change=None, hint=None)
Switch(label_text, value=False, on_change=None)         # on_change(bool)
Checkbox(label_text, value=False, on_change=None)       # on_change(bool)
Radio(options, value=None, on_change=None)              # on_change(key)
Slider(label_text, value=0, min=0, max=100, divisions=None, on_change=None, fmt=lambda v: f"{v:.0f}")
Segmented(options, value=None, on_change=None)          # on_change(key)
ChipGroup(options, value=(), on_change=None, multi=True)   # on_change(lista de keys)
DarkModeSwitch(label_text="Modo oscuro", on_change=None)   # lee ft.context.page
```

Guardan su valor con `use_state` (parten del `value` inicial; no se «controlan» desde fuera después). Para fijar un valor desde fuera, cambia su `key=` o léelo por `on_change` y guarda tu propio estado.
