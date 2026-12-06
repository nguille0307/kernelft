# KernelFT 1.5.0 — Neural Reconstruction

Publicación privada para Windows 10 (1809 o posterior)/11 x64, 19 de octubre de 2026.

## Novedades

- Neural Reconstruction con InstructIR-7D y BGE-micro-v2 incluidos y verificados por SHA-256.
- Modelo opcional Qwen3-8B local para proponer restauraciones ordenadas, con revisión de
  esquema, intención, negaciones, alcance y escala antes de cambiar píxeles.
- Preview con Original/Preview/Difference, contador real de tokens, Stop Inference,
  Application History y Apply reversible que reutiliza un preview coincidente.
- Ampliación explícita 2× con dimensiones reales para Preview/Export.
- Corrección de importación de galería heredada, reintentos temporales y limpieza de copias fallidas.
- Exportación neural protegida frente al origen y la carpeta de galería administrada.
- Documentación técnica de servicios, patrones, carpetas, flujos y todas las funciones publicadas.

## Instalar o actualizar

Descarga **el `.exe` y todos los `.bin`** cuyos nombres comiencen por
`KernelFT-1.5.0-windows-x64-setup` y colócalos juntos, sin renombrarlos. Comprueba
`SHA256SUMS-1.5.0.txt` y ejecuta `KernelFT-1.5.0-windows-x64-setup.exe`.
Las partes contienen los datos del instalador, incluido el modelo textual de aproximadamente
5,03 GB. No se instala cada `.bin` por separado. El programa incluye sus dependencias.

Cierra KernelFT antes de actualizar. El instalador conserva la identidad del programa,
la carpeta elegida y los datos de AppData. No se necesita activación en línea ni subir imágenes.
La inferencia es local; comprobar actualizaciones abre el navegador para que GitHub gestione
el acceso privado. El instalador no tiene firma Authenticode propia.

## Límites de la versión

Neural Edge y Reconstruction son experimentales. InstructIR admite mínimo 16×16 y máximo
2.073.600 píxeles por imagen de inferencia; la salida 2× también debe caber en ese presupuesto.
Apply mantiene dimensiones del documento; 2× solo se exporta. El límite de texto es
100/200/300/400 tokens, con 200 por defecto e incluidos los tokens especiales.

No hay restauración regional con máscara en Reconstruction, edición generativa de objetos,
entrenamiento, MIRAGE ni ejecución NPU. Qwen consume bastante RAM/CPU, puede abstenerse o
interpretar mal una orden nueva; no se promete precisión general en español ni calidad
superior al modelo original. Inspecciona siempre el preview antes de aplicar.

El contrato de Neural Edge mantiene su alcance `private-noncommercial-research`. Esta Release
no amplía permisos de modelos ni sustituye los avisos de terceros incluidos.

## Documentación y verificación

Consulta `docs/ARQUITECTURA-1.5.md`, `docs/REFERENCIA-FUNCIONES-1.5.md` y
`packaging/README-release.md` en el código de esta etiqueta. Las pruebas de servicios/Qt,
los smokes sintéticos y la verificación de hashes validan contratos funcionales; no son
una evaluación independiente de calidad perceptual o lenguaje libre.

El snapshot de publicación excluye respaldos, carpetas personales, registros de pruebas,
credenciales, datasets y experimentos locales. `RELEASE-INVENTORY.json` enumera las fuentes
y recursos aprobados con hashes. Los assets descargables tienen hashes propios en SHA256SUMS.

### Comprobaciones de esta distribución

- 352 pruebas de producto aprobadas en 43 módulos, sin fallos ni omisiones; la copia de
  publicación recoge esas mismas 352 pruebas. Las pruebas se ejecutaron en procesos separados
  por módulo para aislar el ciclo de vida Qt.
- El ejecutable empaquetado pasó el self-test con 16 filtros, persistencia de galería y seis
  pantallas; InstructIR produjo un raster 32×32 y el plan Qwen `denoise → brighten` se ejecutó.
  La solicitud 2× produjo un raster 64×64 desde entrada 32×32.
- Se verificaron los hashes de los modelos y del runtime textual antes/después del empaquetado.
  Se inspeccionaron 2.047 objetos de bytecode sin rutas personales y 25.199 cadenas de
  metadatos ONNX sin coincidencias sensibles en los patrones de revisión.
- El instalador compiló con cuatro partes de datos, cada una por debajo de 2 GiB. Se conserva
  AppId y el contrato de no eliminar AppData. El proceso de publicación comprueba el digest
  devuelto por GitHub para cada asset antes de hacer visible la Release.

Estas comprobaciones no incluyen un ensayo de instalación sobre los datos reales del usuario
ni una evaluación perceptual independiente de fotografías. La reconstrucción sigue siendo experimental.
