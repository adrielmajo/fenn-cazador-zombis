# 👻 Cazador de zombis: plugin para Fenn

Encuentra las apps que llevan horas sin usarse pero siguen comiéndose tu RAM, y ciérralas con dos clics.

*[Read in English](README.md)*

La interfaz está en español e inglés: sigue el idioma de Windows y se cambia con los botones
**English / Español** al pie de la página del plugin.

Plugin para la notch de [Fenn](https://fenn.click) (Windows). Id del plugin: `vd-zombis`.

## Qué hace

El plugin apunta cada segundo qué app estás usando. Un **zombi** es una app que lleva más de
1 hora (configurable) sin que la pongas delante, pero que sigue gastando **más de 150 MB de RAM** o CPU.
Algunos ejemplos: un Discord en la bandeja, un editor olvidado o un navegador secundario.

- El tile dice cuántos zombis hay y cuánta RAM tienen «atrapada».
- La página los lista con la RAM, el uso de CPU y el tiempo que llevan sin usarse.
- **Clic dos veces** en uno lo cierra. Primero lo intenta con educación (el mismo mensaje que la ✕ de la
  ventana), así que si hay algo sin guardar **la app te lo pregunta**. Solo fuerza el cierre si ya no le
  queda ninguna ventana (las apps de la bandeja del sistema).
- **«Cerrar todos»**, también con confirmación.
- Modo **«Clic: ignorar»** para que una app no vuelva a salir nunca.

## Detalles

- Nunca toca procesos del sistema, del antivirus, de los drivers, de Fenn, terminales ni editores de código
  (lista `PROTECTED` en `main.py`), ni procesos de otros usuarios.
- Cada cierre se apunta en `cerrados.log` dentro de la carpeta de datos del plugin.
- El tiempo sin usar empieza a contar desde que instalas el plugin.

## Requisitos

- Windows 10 u 11 con [Fenn](https://fenn.click) 0.6 o posterior.
- [Python 3.8+](https://www.python.org/downloads/windows/) disponible como `python` en el PATH.
- `psutil` (obligatorio).

## Instalación

**Desde Fenn (recomendado)**

1. En Fenn, abre la sección de **Plugins** y elige instalar desde un enlace de GitHub.
2. Pega la dirección de este repositorio: `https://github.com/adrielmajo/fenn-cazador-zombis`.
3. Acepta el aviso: los plugins se ejecutan con tus permisos, como cualquier programa.
4. Instala la dependencia: `python -m pip install psutil`

**A mano**

1. Descarga el ZIP de la última versión (**Releases**) o pulsa **Code → Download ZIP**.
2. Copia la carpeta en `%APPDATA%\Fenn\plugins\vd-zombis` (el nombre de la carpeta tiene que ser `vd-zombis`).
3. Fenn la detecta sola en unos segundos. Si no, reinícialo.
4. Instala la dependencia: `python -m pip install psutil`

Para desinstalar, borra `%APPDATA%\Fenn\plugins\vd-zombis` y sus datos en `%APPDATA%\Fenn\plugin-data\vd-zombis`.

## Archivos

| Archivo | Para qué |
|---|---|
| `LICENSE` | GNU GPL v3.0 |
| `README.es.md` | Este documento |
| `README.md` | Este documento en inglés |
| `THIRD-PARTY-NOTICES.txt` | Licencia MIT del SDK `fenn.py` |
| `fenn.py` | SDK de plugins de Fenn para Python (MIT) |
| `i18n.py` | Textos de la interfaz en inglés y español |
| `main.py` | El plugin (lógica y vistas de la notch) |
| `plugin.toml` | Manifiesto que lee Fenn (nombre, icono, comando, tamaño) |
| `requirements.txt` | Dependencias de Python |
| `win.py` | Utilidades de Windows con ctypes (ventanas, inactividad, portapapeles, papelera) |

## Privacidad

Todo se queda en tu PC. No hay conexiones de red.

## Licencia

Código bajo **GNU GPL v3.0** (ver [LICENSE](LICENSE)). El archivo `fenn.py` es el SDK de plugins de Fenn,
distribuido bajo licencia MIT (ver [THIRD-PARTY-NOTICES.txt](THIRD-PARTY-NOTICES.txt)).

Plugin no oficial: no está afiliado a Fenn ni a sus autores.
