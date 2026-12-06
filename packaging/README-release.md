# KernelFT 1.6.0 — Windows x64

Para Windows 10 (1809 o posterior)/11 de 64 bits. No requiere instalar Python,
Qt, OpenCV ni ONNX por separado. ARM64 nativo y Windows de 32 bits no están incluidos.

## Descargar e instalar

1. Descarga el setup `.exe` y todos sus archivos `-1.bin`, `-2.bin`, etc. en una misma carpeta.
2. Verifica `SHA256SUMS-1.6.0.txt`; no renombres las partes ni ejecutes un conjunto incompleto.
3. Ejecuta Setup, elige la carpeta y el tipo de instalación y, si quieres, el acceso directo.

Tipos: **Recomendada** (editor + Neural Edge + Neural Reconstruction, por defecto), **Completa**
(añade el planificador Qwen3-8B, ~5 GB), **Solo el editor** (sin modelos de IA) y **Personalizada**.
Sin un modelo, su pantalla abre y explica cómo añadirlo volviendo a ejecutar Setup.

La entrega del instalador autoriza su uso. No se necesita una cuenta, token,
solicitud de acceso ni activación en línea.

## Datos e instalación

- Programa: `%LOCALAPPDATA%\Programs\KernelFT` por defecto, o la carpeta elegida.
- Galería: `%LOCALAPPDATA%\KernelFT\gallery`.
- Base de datos: `%LOCALAPPDATA%\KernelFT\database`.
- Configuración: `%LOCALAPPDATA%\KernelFT\config`.
- Modelos administrados: `%LOCALAPPDATA%\KernelFT\models\neural-edge`.
- Caché/descargas temporales/logs: `%LOCALAPPDATA%\KernelFT\Cache`.

El desinstalador elimina el programa y sus accesos directos y pregunta si borrar la Galería,
los ajustes y los modelos de AppData (por defecto No; en modo silencioso siempre se conservan). La caché de miniaturas en memoria desaparece al cerrar.
No se envían imágenes, configuración ni diagnósticos automáticamente.

## Actualizaciones y changelog

Open **CHANGELOG**, below Neural Edge, to read the bundled release notes. **CHECK
FOR UPDATES** opens the latest GitHub Release in the default browser;
KernelFT never reads or stores credentials. Save your
work, close KernelFT and run the new installer. Setup reuses the previous program
folder and preserves all data in `%LOCALAPPDATA%\\KernelFT`.

## Modelo y dependencias

Neural Edge usa CPU e incluye únicamente un ONNX y su contrato, sin datasets,
checkpoints de entrenamiento, imágenes de evaluación o archivos personales.
Es experimental. Su contrato declara `private-noncommercial-research`; no se
presenta como un modelo clínico ni como una licencia comercial de redistribución.
Los avisos y licencias de terceros están en `_internal/THIRD_PARTY`.

El instalador no tiene firma Authenticode propia. Windows puede mostrar una
advertencia de editor desconocido; verifica el origen privado y el SHA-256.

## Construcción (mantenedor)

El repositorio contiene únicamente fuentes necesarias, recursos y empaquetado.
Las pruebas de producto aprobadas se publican con las fuentes. El laboratorio, sus resultados,
los respaldos y los datos personales no forman parte de esta publicación ni del instalador.

Con Python x64, crea un entorno limpio e instala `packaging/requirements-windows.txt`.
Usa `python -m PyInstaller --noconfirm packaging/kernel.spec` y compila
`packaging/installer.iss` con Inno Setup 6.7.3. Los assets del modelo ya están
preparados en `kernelft/bundled_model`; no hace falta acceder al laboratorio.
Para versiones futuras actualiza versión, changelog y recursos de Windows,
valida el instalador y publica una Release nueva. No publiques antes de terminar
la validación. Los cambios del PC del desarrollador no se sincronizan con usuarios.

## Preparar Qwen y reproducir 1.5

La distribución completa incorpora Qwen3-8B Q4_K_M y llama.cpp CPU, aunque su selección sea
opcional. No se guardan los binarios grandes en Git. Prepara el GGUF y el ZIP oficial
llama.cpp b11216 con `python tools/stage_reconstruction_planner.py --model <archivo.gguf>
--runtime-zip <runtime.zip>` desde el entorno del proyecto; la herramienta rechaza hashes
desconocidos. Conserva las licencias junto al runtime. Un checkout sin esos archivos informa
de que Qwen no está disponible y mantiene el camino InstructIR original.

Regenera `python tools/generate_architecture_reference.py`. Ejecuta las pruebas publicadas,
verifica los artefactos y realiza un smoke real de ambos caminos con imágenes sintéticas.
El diagnóstico empaquetado `KernelFT.exe --self-test <salida.json>` comprueba el runtime con
almacenamiento temporal y no debe apuntar a datos reales. Un resultado funcional no demuestra
calidad de restauración general.

La preparación de fuentes se realiza sobre un clone limpio del repositorio privado ya
publicado, dentro de `build/`, con `python packaging/stage_release.py --target <clone>`.
La herramienta verifica todos los candidatos antes de copiar y genera `RELEASE-INVENTORY.json`.
Usa `--audit-only` para inspeccionar la selección sin modificar el clone. No empujes el
historial privado del laboratorio ni hagas `git add .` desde la raíz de desarrollo.

Construye desde la copia de publicación, incluyendo únicamente pesos/runtime aprobados.
Inno Setup divide los datos en partes de 1.500.000.000 bytes; cada asset debe estar por debajo
del límite de [2 GiB de GitHub](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases).
El [disk spanning de Inno Setup](https://jrsoftware.org/ishelp/topic_setup_diskspanning.htm)
requiere distribuir todas las partes junto al ejecutable. El archivo de hashes enumera cada parte.

Después del self-test y la comprobación del instalador, registra un commit limpio y publícalo
sin force push. `packaging/github_release.py publish --commit <sha> --installer <setup.exe>
--notes docs/RELEASE-1.5.md` crea una Release en borrador, sube setup/partes/documentos/hashes,
verifica digests y la publica. Las credenciales se resuelven en memoria desde Git o entorno;
no se escriben en archivos o notas. Conserva el repositorio privado.
