---
name: standard-ui
description: Implementa y migra interfaces de los proyectos Flet 1.0.3 de este repo con el Estándar UI (`import Standard as stx`, carpeta `standard/`): tema claro y oscuro, Inter + JetBrains Mono, sin bordes, esquinas redondas, índigo/turquesa, componentes Card, StatCard, Button, Chip, Input, Select, Switch, Slider, Segmented, DataTable, ListItem, NavRail, Modal, show_toast, etc. Úsala siempre que se cree o modifique una pantalla en cualquier proyecto del repo (cajero, finanzas, recetario, newton, sudoku…), cuando el usuario pida «usar standard», «el estándar», «el sistema de diseño», «tema oscuro/claro», estilizar controles nativos de Flet, o al ver `import Standard as stx`. Explica cómo instalarlo en un proyecto, las reglas, la API, las trampas y cómo verificar con Flet real.
---

# Estándar UI (`import Standard as stx`)

Un solo estilo para los controles nativos de **Flet 1.0.3** de este repositorio: **sin bordes, esquinas redondas, elevación marcada**; Inter (600 títulos, cifras y botones; 400–500 texto) y JetBrains Mono solo para importes, fechas y códigos; modo claro (índigo `#3E3AEC`) y oscuro (turquesa `#78DDD8`). Vive en `standard/` (paquete `Standard/`, galería `StandardGallery/`, README y pruebas). Versión `0.1.0b1`, **beta**: su API puede cambiar.

Es **declarativo**. No lo uses en `cajero`, `organizador`, `sudoku` ni `tabla-periodica` (imperativos a propósito): `AGENTS.md` prohíbe mezclar estilos en un proyecto, y convertirlo es un refactor aparte que debe pedir el usuario.

## Qué hacer antes de escribir código

1. Lee `standard/README.md` y, para firmas, [`references/api.md`](references/api.md). **No inventes parámetros**: si algo no está, lee `standard/Standard/{visual,functional,tokens}.py`.
2. Mira la galería (`standard/StandardGallery/standard_components.py`): cada control del estándar aparece ahí en uso real. Cópiale la composición en vez de improvisar.
3. Si el proyecto ya existe, lee su `README.md` y su `main.py`; respeta su estructura (lógica sin Flet aparte, UI en `main.py`/`ui.py`).

## Instalarlo en un proyecto

Los proyectos son independientes y con imports planos: **copia la carpeta** `Standard/` junto al `main.py` del proyecto (no hay paquete instalable).

```bash
rsync -a --exclude __pycache__ standard/Standard/ <proyecto>/Standard/
```

- Si `<proyecto>/Standard/` ya existe, **no la sobrescribas** sin preguntar: puede tener cambios locales. Si difiere de `standard/Standard/`, muestra el diff y pregunta.
- Proyectos que son paquetes (`finanzas`, `newton`, `organizador`): copia dentro del paquete e impórtala relativa (`from . import Standard as stx`).
- Dependencias: solo `flet==1.0.3`. Las fuentes (Inter, JetBrains Mono) se descargan de GitHub al abrir la app: hace falta red la primera vez.
- Anota en el `README.md` del proyecto que usa el Estándar UI y la versión copiada.

## Esqueleto de una app

```python
import flet as ft
import Standard as stx


@ft.component
def App():
    nombre, set_nombre = ft.use_state("")
    page = ft.context.page
    return ft.Container(
        stx.Card(
            [
                stx.Input("Nombre", nombre, on_change=set_nombre),
                stx.Button(
                    "Guardar",
                    icon=ft.Icons.SAVE,
                    on_click=lambda _: stx.show_toast(page, "Guardado"),
                ),
            ],
            heading="Perfil",
        ),
        padding=32,
    )


def main(page: ft.Page):
    stx.setup_page(page, "Mi app")      # SIEMPRE antes de render; dark=True para empezar en oscuro
    page.render(App)


if __name__ == "__main__":
    ft.run(main)
```

`setup_page` instala `page.theme` y `page.dark_theme`, deja `padding=0`, `scroll=AUTO` y el fondo del tema. Para cambiar de modo: `stx.set_dark(page, True)` o el componente `stx.DarkModeSwitch()`.

## Reglas

1. **Colores: roles, no hex.** Usa `stx.ACCENT`, `stx.SURFACE`, `stx.SURFACE_2`, `stx.INK`, `stx.INK_2`, `stx.MUTED`, `stx.OK`, `stx.WARN`, `stx.ERROR`… (son nombres de color del tema) y `stx.tint(rol, 0.2)` para opacidad. Un hex en la UI no cambia con el modo oscuro. `LIGHT`/`DARK` solo existen para construir el tema.
2. **Los controles nativos de Flet se pueden usar sueltos**: el tema ya los estiliza (`ft.FilledButton`, `ft.Switch`, `ft.Checkbox`, `ft.Slider`, `ft.DataTable`, `ft.NavigationRail`, `ft.AlertDialog`…). Pero lo que un tema no da (sombra, halo, anillo de foco, estado de error, etiqueta) lo ponen los componentes `stx.*`: ante la duda, prefiere `stx.Button` a `ft.FilledButton`.
3. **Texto con los helpers**: `stx.Text`, `stx.Display` (títulos y cifras), `stx.Mono` (importes, fechas, códigos), `stx.Label`, `stx.CodeTag`, `stx.Span`. Un `ft.Text` suelto sale con la fuente por defecto.
4. **Nombres en CamelCase** para todo lo que devuelve un control (`Text`, `Surface`, `Card`…). `shadow`, `glow`, `ring`, `tint` y `category` devuelven valores y van en minúscula.
5. **Hooks y handlers.** Los componentes con estado (`Input`, `Select`, `Switch`, `Checkbox`, `Radio`, `Slider`, `Segmented`, `ChipGroup`, `DarkModeSwitch`) son `@ft.component`: solo pueden *crearse durante el render* y guardan su valor con `use_state` (parten del `value` inicial). Todo lo de `visual.py` son funciones normales y **sí sirve dentro de un handler** (`show_toast`, `Modal`).
6. **Diálogos en declarativo:** `ft.use_dialog(stx.Modal(...) if abierto else None)` dentro de un componente; abre y cierra con estado. `Modal` solo construye el `ft.AlertDialog`; los botones los pasas tú (`stx.Button("Cancelar", "secondary")`, `stx.Button("Eliminar", "danger")`).
7. **`ResponsiveRow`:** `Card` y `StatCard` aceptan `col={"xs": 12, "md": 6}` porque son funciones normales. Un componente con estado no la admite: envuélvelo en `ft.Container(..., col=...)`.
8. **Listas dinámicas con `key=`** (`stx.ListItem(..., key=id)`). Hooks incondicionales y en orden fijo.
9. **Handlers `async def` se pasan directo**, nunca dentro de un `lambda` (la corrutina queda sin esperar).
10. **No mezcles estilos** (otra familia o colores propios) en una misma pantalla, ni este estándar con el estilo imperativo en un mismo proyecto.
11. **Errores de formulario:** `Input` ya los muestra (`validate(valor) -> mensaje | None`). No uses `TextField.error_text` (en 1.0 el campo es `error`; asignar un atributo inexistente **no hace nada y no avisa**). Cubre los errores con una prueba.

## Migrar una pantalla existente

| Antes | Con el estándar |
| --- | --- |
| `ft.Button/FilledButton/ElevatedButton("x")` | `stx.Button("x")` (`primary`, `tonal`, `elevated`, `secondary`, `ghost`, `danger`) |
| `ft.TextButton` / `ft.OutlinedButton` | `stx.Button(..., "ghost")` / `"secondary"` |
| `ft.IconButton` | `stx.IconButton(icono, "filled"\|"tonal"\|"plain")` |
| `ft.TextField(label=…)` | `stx.Input(label_text, value, validate=…, on_change=lambda v: …)` (recibe el **valor**, no el evento) |
| `ft.Dropdown` | `stx.Select(label_text, [stx.Option(k, l)], value, on_change)` |
| `ft.Switch`/`Checkbox`/`RadioGroup` | `stx.Switch` / `stx.Checkbox` / `stx.Radio` (`on_change` recibe bool o la key) |
| `ft.Slider` | `stx.Slider(label_text, value, min, max, on_change)` |
| `ft.SegmentedButton` | `stx.Segmented(options, value, on_change)` |
| `ft.Chip` | `stx.Chip` / `stx.ChipGroup` |
| `ft.Card` / `ft.Container(bgcolor=…, border=…)` | `stx.Card(contenido, heading=…)` o `stx.Surface(...)`; quita los bordes |
| `ft.ProgressBar` / `ProgressRing` | `stx.ProgressBar(value, label, detail)` / `stx.ProgressRing(value)` |
| `ft.ListTile` | `stx.ListItem(title, subtitle, initial, index, selected, on_click, key)` |
| `ft.DataTable` | `stx.DataTable([stx.TableColumn(...)], [dict, …])` |
| `ft.AlertDialog` + `page.show_dialog` | `ft.use_dialog(stx.Modal(...))` |
| `ft.SnackBar` | `stx.show_toast(page, "mensaje", "Deshacer", on_action)` |
| `ft.AppBar/NavigationRail/NavigationBar` | `stx.AppBar`, `stx.NavRail(items, value, on_change)`, `stx.NavBar` |
| `ft.Text(...)` | `stx.Text` / `stx.Display` / `stx.Mono` |
| `ft.Colors.BLUE`, `"#123456"` | un rol (`stx.ACCENT`, `stx.SURFACE_2`, `stx.ERROR`…) |
| `ft.Theme(color_scheme_seed=…)` en la página | `stx.setup_page(page, título)` |

Conserva intacta la lógica (módulos sin Flet) y las pruebas existentes; cambia solo la capa de UI.

## Trampas ya encontradas (Flet 1.0.3)

- **`ft.Chip` sin handler se ve deshabilitado.** `stx.Chip` ya pasa uno vacío; si usas `ft.Chip` suelto, dale `on_click`/`on_select`.
- **`ft.Dropdown` no llena el ancho solo.** Va dentro de una `ft.Row` con `expand=True` (así lo hace `stx.Select`); `expanded_insets` no basta.
- **`ft.DataTable` ya llena el ancho:** no lo metas en un `ft.Row(scroll=…)` o se encoge y parte las celdas en dos líneas. Las celdas llevan `no_wrap=True`. La fila elegida es rectangular (no admite esquinas redondas).
- **Una `ft.Column` dentro de un `Container` se encoge** y no estira a sus hijos: `horizontal_alignment=STRETCH` (lo hace `stx.Card`). Dentro de una `Row`, una `Column` ocupa todo el alto: `tight=True`.
- **Barra de progreso con punto al final:** el tema ya quita `stop_indicator`; no lo reactives.
- **Un tema no admite sombras:** por eso `stx.Button`, `Chip` e `IconButton` envuelven el nativo en un `Container` con `shadow`/`glow`.
- **`ft.InputBorder.OUTLINE` está deprecado** (se retira en 1.3) y emite `DeprecationWarning` en `Input`/`Select`: ya estaba así; no lo copies a código nuevo.
- **`ft.Container` no acepta `mouse_cursor`** (lanza `TypeError`). Con `on_click` ya muestra la mano.
- **Lo que desborda su contenedor de alto fijo se pinta pero no recibe clics**, sin error. Si «no responde», revisa alturas.
- **Una instancia de `@ft.component` no es un `ft.Control`:** `isinstance(x, ft.Control)` da `False`. Para aceptar «texto o control» comprueba `isinstance(x, str)`.
- **`ft.context.page` solo existe durante el render:** sácalo al inicio del componente y úsalo desde el handler (cierre), no lo pidas dentro del handler.
- **Roles `*_fixed` prestados:** `stx.OK`, `stx.WARN` y `stx.CATEGORY` salen de `primary_fixed`, `secondary_fixed`, `tertiary_fixed`…; no los uses esperando el significado de Material ni los pases a un control nativo que los lea con otro fin.

## Verificar

1. **Pruebas** (sin ventana). Copia `standard/tests/render.py` a `tests/` del proyecto y expande los componentes; si el componente usa `ft.context.page` o `use_dialog`, parchéalos:
   ```python
   with patch("flet.context", SimpleNamespace(page=page)), patch("flet.use_dialog", side_effect=dialogs.append):
       controls = render(MiComponente)
   ```
   `render` puede visitar un control dos veces: deduplica por `id` al contar. Ejecuta con `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -t .` (para `standard/`: `cd standard && …`). `.gitignore` tiene `**/tests`: los archivos nuevos entran con `git add -f`.
2. **Captura con Flet real** (que importe no basta: un control mal configurado sale como bloque gris sin error en el servidor):
   ```bash
   python3 .claude/skills/standard-ui/scripts/snap.py <app.py> --package Standard \
       --width 1440 --height 2300 --out <scratchpad>/app.png        # --dark si arranca en oscuro; --click x,y (repetible)
   ```
   Ejecútalo **fuera del sandbox** (`dangerouslyDisableSandbox: true`): Chrome no carga Flutter dentro. Necesita Google Chrome y un Python con `flet[web]==1.0.3`, `fastapi==0.135.0`, `websockets` y `pillow` (`SNAP_PY=<ese python>`): con FastAPI más nuevo el servidor web de Flet 1.0.3 falla con `unexpected keyword argument 'openapi_prefix'`. Abre el PNG con Read y prueba claro **y** oscuro (`--click` sobre «Modo oscuro») y ~760 px de ancho. El script de la app debe definir `main(page)` y poner `ft.run` bajo `if __name__ == "__main__"`.
3. **Abre la app una vez** (`python3 main.py`): ni las pruebas ni las capturas sustituyen a lanzarla tras un cambio de UI.

## Cierre

- Actualiza el `README.md` del proyecto (estilo, Flet, ejecución, pruebas, estructura) en el mismo cambio.
- Commits en Conventional Commits, uno por cambio lógico de proyecto (`feat(recetario): adoptar Estándar UI`). No incluyas cachés, `.DS_Store` ni `.env`.
- Si necesitas un control que el estándar no tiene, **no lo improvises con hex**: propón añadirlo a `standard/Standard/` (con su prueba y su entrada en `references/api.md`) y úsalo desde ahí.
