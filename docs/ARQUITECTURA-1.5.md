# KernelFT 1.7.0: arquitectura, servicios y relaciones

Versión del 19 de octubre de 2026. Este documento explica el producto publicado y sus
decisiones. La [referencia completa de funciones](REFERENCIA-FUNCIONES-1.5.md) complementa
este mapa con cada clase, función, método y callback nombrado, su firma, documentación,
efectos observables y llamadas presentes en el código. Los experimentos locales excluidos
de la publicación no se presentan como funciones de 1.5.

## Objetivos y límites

KernelFT permite abrir una imagen, explorar transformaciones, comparar una vista previa,
aceptar cambios reversibles y guardar/exportar un resultado. Editor, Neural Edge y Neural
Reconstruction comparten documento e historial. Los objetivos son conservar los originales,
separar Preview de Apply, mantener utilizable la interfaz durante cálculos costosos, persistir
la galería fuera del programa y actualizar sin borrar los datos personales. Una vez instalado,
el procesamiento funciona sin Internet.

La 1.5 no pretende generar escenas u objetos, proporcionar un servicio en la nube, realizar
diagnóstico clínico, entrenar modelos ni restaurar cualquier imagen con calidad garantizada.
No incluye NPU, MIRAGE ni segmentación automática para Reconstruction. El historial mantiene
forma/tipo estables: una salida 2× se previsualiza y exporta, pero no se aplica al documento.
Las guardas de texto son conservadoras; no prueban comprensión general de lenguaje o español.

## Capas y dependencias

```mermaid
flowchart TD
    Entry[app.py / python -m kernelft.ui.qt] --> Bootstrap[ui/qt/app.py]
    Bootstrap --> Window[MainWindow]
    Window --> Views[Vistas y widgets Qt]
    Window --> Controllers[Controlador y coordinadores]
    Controllers --> Application[Servicios de aplicación]
    Application --> Domain[Modelos, operaciones y protocolos]
    Controllers --> Infrastructure[Adaptadores de infraestructura]
    Infrastructure --> Domain
    Infrastructure --> Native[OpenCV / ONNX / SQLite / disco]
    Infrastructure --> Planner[llama.cpp + Qwen local]
```

`domain` expresa contratos y operaciones sin construir ventanas, DB o procesos. `application`
coordina estado y casos de uso. `infrastructure` implementa acceso a motores y almacenamiento.
`ui/qt` convierte eventos en solicitudes, ejecuta tareas y representa resultados. `ui/qt/app.py`
es la raíz de composición. Esta separación por capas usa puertos/adaptadores, aunque no es
purista: galería/exportación utilizan OpenCV para codificar y el pipeline de reconstrucción
conoce el contrato concreto InstructIR. No se presupone intercambiabilidad donde no existe.

## Patrones de diseño

- **Command:** las clases de `domain/operations.py` representan ediciones reproducibles.
  `CompositeOperation` combina pasos; `ImageDocument` mantiene secuencia, cursor y checkpoints.
- **Repository:** los protocolos de galería/settings separan el caso de uso de SQL/JSON.
- **Service Layer:** `GalleryService`, `SettingsService` e `ImageExportService` concentran
  validaciones y operaciones compartidas por pantallas.
- **Adapter e inyección explícita:** el procesador OpenCV implementa un puerto; el arranque
  recibe servicios/runtimes, facilitando sustitutos controlados en pruebas.
- **Observer:** señales Qt entregan progreso, errores y resultados. Un slot del hilo de UI
  acepta o descarta la respuesta; un worker no debe modificar widgets.
- **Coordinador de tareas:** cada tipo de trabajo define admisión, pool, cancelación y revisión
  de generación/documento. No se acumula indefinidamente trabajo interactivo obsoleto.
- **Cache Aside/LRU:** imágenes, probabilidades y checkpoints se reutilizan con presupuestos
  explícitos; una caché no sustituye a verificar la revisión de un documento.
- **Value Object/DTO:** dataclasses tipan parámetros, ajustes, consultas, páginas y resultados.
  `PackedMask` guarda de forma compacta una selección booleana.
- **Pipeline validado:** texto → preflight → plan opcional → guardas → pasos visuales → preview → commit.
- **Escritura atómica:** temporal y reemplazo final protegen el archivo de destino. Esto no
  constituye una transacción global de disco+SQLite; las rutas de error requieren compensación.

No se usa un servidor remoto de negocio, SQL dentro de widgets ni un contenedor automático
de dependencias. La composición y las relaciones se mantienen inspeccionables.

## Mapa de la raíz y recursos

- `app.py`: fachada de arranque. `kernelft/__init__.py`: versión consumida por UI/empaquetado.
- `pyproject.toml`: versión, requisitos, extras, entry point y datos incluidos en el paquete.
- `requirements-dev.txt`: dependencias de desarrollo; `run_windows.bat`: arranque desde fuentes.
- `.gitattributes` y `.gitignore`: tratamiento de archivos y exclusión de entornos/datos/resultados.
- `kernelft/release.json`: URL de actualizaciones y nombre de assets, sin credenciales.
- `kernelft/CHANGELOG.md`: versiones visibles sin red. `docs/`: documentación mantenida/publicada.
- `tests/`: contratos y regresiones con datos sintéticos y carpetas temporales.
- `tools/`: generadores y preparación/validación publicados; no son una dependencia del arranque.
- `packaging/`: congelado, instalador, validación, inventario y publicación.
- `ui/assets/`: iconos/logotipo; `ui/assets/docs/`: ejemplos aprobados y manifiesto de ayuda.
- Los `__init__.py` establecen paquetes y reexportaciones. `__main__.py` habilita `python -m`.
  `ui/qt/ascii_frame.py` es una fachada de compatibilidad; el sistema visual vive en `visual_system.py`.

## Dominio: `kernelft/domain`

- `models.py`: formatos, elementos de galería, consultas/páginas, solicitudes de guardado y
  categorías tipadas General/Appearance/Zones/Performance/AI/Warnings/Filters. Una consulta
  es entrada del repositorio y una página su respuesta; un nombre visible no es una ruta.
- `protocols.py`: contratos del procesador, galería y settings para sustituir adaptadores.
- `filters.py`: catálogo, parámetros, límites, valores por defecto y normalización compartidos
  por controlador, UI y procesador. `filter_catalog.py`: agrupación/visibilidad por modo;
  ocultar un filtro no modifica operaciones ya comprometidas.
- `adjustments.py`: especificaciones de intensidad, RGB, brillo y contraste.
- `kernels.py`: matrices y presets constantes; los borradores editables viven en otra capa.
- `operations.py`: comandos de filtro global, zona, máscara, tono, kernel, composición y reset.
  Reciben imagen actual, fuente y procesador, sin depender de una ventana.
- `selections.py`: `PackedMask` comprime/reconstruye la selección para conservarla en comandos.
- `neural_edge.py`: parámetros/presets, protocolo neural y operación con identidad de modelo/configuración.
- `instructir.py`: `InstructIROperation` conserva raster y prompt; reproducir el historial no
  requiere retener ONNX ni repetir una inferencia costosa.

## Aplicación: `kernelft/application`

- `document.py`: dueño de fuente, imagen actual, operaciones, cursor, revisión, preview y
  checkpoints. `HistoryRenderPlan` captura referencias estables y comandos para otro hilo;
  `HistoryRenderResult` transporta sus buffers. Solo un resultado vigente avanza el historial.
- `gallery_service.py`: nombres, codificación, escritura atómica, checksum, guardado, metadatos,
  conversión, papelera, borrado e importación antigua. Combina repositorio y carpeta administrada;
  verifica las rutas antes de borrar/convertir. La importación conserva siempre sus originales.
- `image_export.py`: `ExportRequest` describe ruta/formato/reemplazo. `ImageExportService`
  exporta sin crear registro de galería. `validate_export_destination` protege origen y galería
  cuando se le proporcionan sus rutas; las vistas neurales comparten esa validación.
- `preview_queue.py`: `LatestRequestSlot` conserva solo la petición reciente aún pendiente.
- `settings_service.py`: aplica un borrador/categoría con una escritura; un fallo conserva
  el estado vigente. `MemorySettingsRepository` soporta composiciones aisladas y pruebas.
- `reconstruction_request_policy.py`: normaliza el error concreto `enhace`, limita entradas
  y clasifica continuar/aclarar/rechazar/noop. No resuelve por sí sola toda intención libre.
- `reconstruction_plan_guard.py`: valida esquema, acciones, evidencia textual, negaciones,
  alcance y escala. Devuelve aceptación o motivo; no cambia a escondidas la intención.
- `reconstruction_pipeline.py`: convierte acciones aceptadas a prompts canónicos y ejecuta
  cada paso sobre el anterior. La salida 2× añade bicúbica y la tarea visual de superresolución,
  comprueba el presupuesto de píxeles y observa cancelación entre pasos.

## Infraestructura: `kernelft/infrastructure`

- `image_processor.py`: implementación OpenCV/NumPy de lectura, filtros, tono y kernels;
  motor determinista utilizado por las operaciones y las selecciones.
- `gallery_repository.py`: tablas SQLAlchemy `GalleryRecord`, `GalleryTrash`, `SchemaVersion`;
  sesiones cortas, paginación, metadatos, hashes únicos y transacciones de registros. Papelera
  es una marca separada: enviar allí no elimina el archivo.
- `settings.py`: carga JSON antiguo/actual, valida valores y conserva campos desconocidos;
  guarda con temporal y reemplazo atómico.
- `paths.py`: carpetas de usuario con `platformdirs`; instalar no autoriza borrar sus datos.
- `files.py` (1.6): una sola implementación de hash SHA-256, escritura atómica y lectura de imágenes. La lectura admite rutas con acentos o no latinas (antes fallaba con `cv2.imread`) y, junto con `kernelft/__init__.py`, limita la decodificación a 120 MP para que un PNG diminuto no reserve gigas.
- `preview_cache.py`: caché acotada de imágenes de galería con invalidación y cierre.
- `resource_budget.py`: presupuesto de hilos nativos/inferencia para evitar paralelismo excesivo.
- `inference_stop.py`: evento de cancelación y opciones ONNX para solicitar terminación.
- `bundled_model.py`: siembra el modelo Neural Edge incluido/verificado y configura el primer arranque.
- `neural_edge.py` (1.7): admite tres contratos de preprocesado — `pidi-edge-rgb-v1` (modelo incluido, PiDi-Edge: solo RGB, sin guías), `specialists-guidance-v2` (Unión 512 de 1.6) y `rgb-guidance-v1` (1.4-1.5); los dos últimos se conservan para reproducir historiales antiguos. `INPUT_CHANNELS` fija los canales de cada uno — y tablas de interpretación por modelo. El runtime recuerda el contrato resuelto en el worker para que la UI no calcule hashes. Contratos, grafo ONNX, instalación direccionada por hash, preparación de
  sesiones, inferencia por mosaicos y composición RGB. Reutiliza probabilidades cuando cambian
  Structural/Balanced/Texture; la composición final depende de los parámetros.
- `instructir_wordpiece.py`: tokenización BERT WordPiece local, con tokens especiales incluidos
  en el límite real que muestra la UI.
- `instructir.py`: verifica cuatro artefactos, crea sesiones CPU FP32, representa texto con
  BGE, aplica la proyección entrenada y ejecuta la red visual. Valida BGR uint8, mínimo 16×16,
  máximo 2.073.600 píxeles, forma de salida y ausencia de valores no finitos.
- `reconstruction_planner.py`: verifica GGUF/runtime/manifiesto/DLL, inicia llama.cpp en loopback
  con clave efímera, solicita JSON acotado y revisa su concordancia. Un candidato rechazado
  dispone de un reintento; un segundo rechazo deja los píxeles intactos. Cierra el proceso al salir.
- `release_diagnostics.py`: self-test optativo con imágenes sintéticas y almacenamiento temporal;
  comprueba filtros, galería, modelo, pantallas y changelog. No mide calidad perceptual general.

## Presentación compartida: `kernelft/ui`

- `documentation.py`: temas/bloques/ejemplos de ayuda que representa `DocsView`.
- `editor_logic.py`: borradores de matrices y selecciones para cambiar de modo/tamaño sin perderlos.
- `messages.py`: mensajes, etiquetas y texto de una línea para estados consistentes.
- `themes.py`: colores semánticos y selección/persistencia de apariencia.

## Composición Qt: `kernelft/ui/qt`

- `app.py`: QApplication, tipografía/QSS, servicios, migración de galería, modelo y ventana principal.
- `main_window.py`: raíz de composición. Crea servicios, coordinadores y las partes de `shell/`,
  construye la ventana y expone delegadores estables para tests y herramientas.

### `shell`: responsabilidades de la ventana principal

Cada parte recibe la ventana y posee el estado y los manejadores de una sola responsabilidad.

- `navigation.py`: cambio de página, botones de navegación y hooks de entrada por página.
- `documents.py`: diálogo de apertura, carga asíncrona y reparto del documento a todas las páginas.
- `editor.py`: borradores de filtro/tono/kernel, previews, commits, historial y errores del editor.
- `zone.py`: gestos de selección, acciones limpiar/todo/invertir, overlay y política de rejilla.
- `neural.py`: páginas Neural Edge y Neural Reconstruction, con exclusión entre trabajos pesados.
- `export.py`: exportación a disco y guardado en galería.
- `settings.py`: aplicar preferencias en caliente, vista previa de temas y temas recientes.
- `shortcuts.py`: comandos de teclado globales y línea de atajos del pie.
- `layout.py`: construcción de widgets y orden de foco; sin comportamiento propio.
- `status.py`: texto del pie como funciones puras (probadas sin ventana) y su escritor.
- `visual_system.py`: panel, cabecera, navegación, selectores, reglas y barra de estado coherentes.
- `styles/shell.qss`: estilos parametrizados por tokens semánticos sustituidos/cacheados en `app.py`.

### `controllers`: estado y trabajos

- `document_controller.py`: documento, filtros por modo, parámetros, tono, borradores de zona/kernel
  y selección. Construye comandos y acepta resultados contra identidad y revisión.
- `load_coordinator.py`: decodificación fuera de UI, dos slots, cola acotada y resultado más reciente.
- `edit_coordinator.py`: debounce, preview, Apply y Undo/Redo fuera de UI; generación descarta
  trabajo viejo y el historial pendiente tiene prioridad sobre previews en cola.
- `gallery_coordinator.py`: consultas/previews y mutaciones. Serializa escrituras por elemento,
  permite progreso independiente entre elementos e ignora respuestas de consultas anteriores.
- `gallery_save_coordinator.py`: un guardado a la vez, copia del raster y señales de éxito/error.
- `export_coordinator.py`: una exportación a la vez; codificación y disco en worker.
- `model_install_coordinator.py`: instalación/preparación en segundo plano; una generación
  evita que una selección devuelta sobrescriba un borrador que ya cambió.
- `neural_edge_coordinator.py`: preparación serializada, configuración reciente pendiente,
  cancelación, progreso por mosaicos y aceptación contra revisión/modelo.
- `reconstruction_coordinator.py`: vida de InstructIR/Qwen, preflight/tokens, preview cacheado,
  commit reversible y Stop. La clave de preview incluye documento, revisión, prompt y tokens;
  cambiar de modelo invalida el resultado.

Las clases internas `*Task` son `QRunnable`; `*Signals` son canales de retorno. Los workers
calculan datos; sus slots verifican vigencia antes de adoptar buffers o actualizar widgets.
Cancelar un cálculo no equivale a revertir una escritura ya finalizada.

### `views`: responsabilidades de cada pantalla

- `editor_preview.py`: raster, abrir/exportar y eventos de selección; no calcula filtros.
- `editor_inspector.py`: controles/modos y disponibilidad sincronizados con el controlador.
- `zone_editor.py`: cuadrícula/píxel, tamaños, selección y controles regionales; conserva dimensiones.
- `kernel_editor.py`: matriz, celda activa, teclado, presets e intensidad/RGB/tono; valida números finitos.
- `gallery_view.py`: tabla, búsqueda, fechas/formato, páginas, preview, metadatos, selección múltiple,
  apertura en otras pantallas y papelera. Temporizadores agrupan cambios; workers hacen I/O.
- `neural_edge_view.py`: parámetros/presets, comparación, zoom, progreso y PNG con configuración.
- `reconstruction_view.py`: prompt/tokens, modelo, comparación/diferencia, última aplicación,
  Stop y PNG con metadatos. Bloquea Apply si las dimensiones difieren.
- `settings_view.py`: borradores por categoría, aplicar/cancelar/restaurar, apariencia, visibilidad
  y modelo. `SettingsDecisionDialog` recoge decisiones; `SquareDimensionSpinBox` presenta tamaño cuadrado.
- `save_dialog.py`: recoge nombre/formato/fecha y produce una solicitud; no guarda por su cuenta.
- `docs_view.py` (1.6): índice por capítulos, un tema por página construido al abrirlo (antes se construían los 22 a la vez: ~560 ms y 20 imágenes al arrancar; ahora ~14 ms), Anterior/Siguiente, abrir en ventana y referencia de controles plegada.
- `updates_dialog.py`: analiza versiones del changelog, selecciona la instalada y abre el navegador
  para actualizaciones. Consultar notas locales no hace peticiones de red.

### `widgets`: piezas reutilizables

- `ascii_controls.py`: botón, checkbox y etiqueta con elisión y tooltip completo.
- `ascii_parameter_controls.py`: controles numéricos, listas, booleanos, filtros y tono derivados
  del catálogo; emiten eventos y no ejecutan procesamiento.
- `raster_image_view.py`: BGR→QImage con propiedad de memoria, pixmap, zoom/pan, coordenadas y
  overlay. `ZoneOverlayItem` dibuja selecciones sin modificar los píxeles del documento.
- `wrapping_layout.py`: posición/altura de controles según ancho y envoltura para ventanas pequeñas.

## Modelos y archivos binarios

`bundled_model/` contiene Neural Edge, contrato y procedencia. `bundled_instructir/` contiene
ONNX visual, ONNX BGE, tokenizador y proyección NPZ: los cuatro son una unidad; cambiar solo
el tokenizador no conserva el modelo. `bundled_planner/` contiene metadatos/licencias y un
manifiesto; un build preparado añade Qwen3-8B Q4_K_M y llama.cpp CPU verificados. Los binarios
grandes no se incorporan a commits ordinarios. El instalador completo los distribuye en partes.

## Empaquetado: `packaging`

- `kernel.spec`: análisis PyInstaller, recursos/modelos, DLL ONNX, exclusiones de entrenamiento
  y origen permitido de dependencias nativas.
- `launcher.py`: entrada del ejecutable y `--self-test`, con diagnóstico local de errores.
- `windows-version.txt`: versión de recursos Windows sincronizada con el paquete.
- `installer.iss`: AppId estable, instalación por usuario, partes `.bin`, atajos y actualización;
  no ordena borrar AppData. El usuario necesita todas las partes junto al setup.
- `requirements-windows.txt`: versiones exactas de runtime/build.
- `build.ps1`: build, self-test, instalador y hashes; falla si un paso falla.
- `prepare.py`: valida Neural Edge y recopila avisos de dependencias.
- `stage_release.py`: selecciona archivos permitidos, inspecciona datos privados, copia a un
  checkout limpio e inventaría hashes. No publica el historial completo de desarrollo.
- `github_release.py`: credenciales del entorno/Git, repo privado, commit exacto, borrador,
  assets/digests y publicación final tras verificar cargas.
- `THIRD_PARTY/`: avisos originales y versiones; no es una licencia universal para los pesos.

## Herramientas publicadas y relación con las pruebas

- `tools/generate_architecture_reference.py` analiza AST del producto, pruebas y herramientas
  aprobadas; genera la referencia sin importar ni ejecutar la aplicación.
- `tools/generate_doc_examples.py` crea ejemplos sintéticos para la ayuda; las pruebas de
  documentación verifican manifiesto, tamaños y resultados de filtros.
- `tools/stage_reconstruction_planner.py` verifica GGUF/ZIP oficiales y prepara los binarios
  locales. No se ejecuta desde una respuesta textual del usuario de Reconstruction.
- `tools/reconstruction_qwen_smoke.py` valida planificación y pipeline reales con raster sintético,
  incluida salida 2×. `reconstruction_qwen_qt_smoke.py` añade selector, preview, Stop y Undo/Redo.
- `tools/reconstruction_candidate_guard.py` reexporta la guarda del producto para conservar
  imports de pruebas. `reconstruction_phase0_planner.py`, `reconstruction_phase0_execute.py` y
  `reconstruction_phase0_eval_cases.py` conservan contratos/casos sintéticos históricos usados
  por regresiones; no son el planificador que llama el runtime 1.5.
- `tools/scharr_reference.py` y `scharr_candidate.py` comparan la implementación de Scharr con
  su referencia; `neural_edge_refinement_study.py` proporciona fixtures y funciones de
  refinamiento necesarias para pruebas. Su presencia no activa entrenamiento o NPU.

La referencia de símbolos documenta los helpers y cada escenario de test con sus aserciones
y colaboraciones. Los scripts/resultados restantes del laboratorio de desarrollo no se copian.

## Flujos completos

### Abrir → Preview → Apply → Undo/Redo

Abrir entrega una ruta al coordinador de carga. El procesador decodifica y el controlador
acepta solo la solicitud vigente, creando un documento con fuente propia. Los controles
modifican borradores y el coordinador calcula Preview sin registrar operación. Apply captura
documento/revisión, ejecuta un comando y el slot verifica que sigan vigentes; entonces el
documento registra operación, avanza cursor/revisión y conserva checkpoint según presupuesto.

Undo reduce cursor y Redo lo aumenta. Un Apply tras Undo elimina la rama futura. El plan de
historial se reproduce fuera de UI y solo avanza al aceptarse. Los checkpoints LRU evitan
una imagen completa por cada filtro, pero una aplicación InstructIR guarda su raster para
repetirlo sin ONNX: varias aplicaciones neurales sí aumentan memoria. No hay promesa de
memoria total constante. Cambiar de imagen invalida los resultados de la anterior.

### Persistencia y migración

Guardar codifica un archivo UUID, lo escribe atómicamente y registra metadatos/checksum.
Los hashes son únicos: bytes idénticos pueden rechazarse como duplicado. Convertir escribe
el formato nuevo, actualiza SQL y elimina el anterior. Papelera es reversible; borrado
permanente exige marca previa y ruta administrada correcta. Fallos permiten reintentar,
aunque disco y SQL no constituyen una única transacción.

Al arrancar se importa la galería heredada pendiente situada junto al proyecto o ejecutable.
Detecta duplicados, conserva originales y convierte BMP cuando corresponde. Los corruptos
se omiten; excepciones temporales mantienen pendiente la migración y limpian copias fallidas.
No rastrea todo el disco: una galería antigua de otra ubicación debe localizarse correctamente.
Settings cambia su estado vigente después de persistir el borrador, no antes.

### Reconstruction

Sin Qwen: preflight y tokens → BGE → proyección entrenada → red visual → Preview. Es una
sola pasada con el prompt completo; una instrucción compuesta puede cumplirse parcialmente.
Apply reutiliza píxeles de un preview coincidente. Imagen/revisión/prompt/tokens/modelo nuevos
invalidan su clave. Se muestran diferencias medibles, que no equivalen a mejora perceptual.

Con Qwen: preflight → JSON acotado → revisión independiente → hasta un intento de reparación
→ acciones canónicas en orden → Preview. El planificador no tiene herramientas de archivos o
shell. Un esquema válido no garantiza intención correcta, por eso se conserva la inspección
visual. Regiones se detienen por ausencia de máscara; resolución sin defecto pide aclaración.
Para 2× se presupuesta la salida: restauración → bicúbica → superresolución → exportación.

Las sesiones permanecen cargadas para reutilizarse. Pasar de Qwen a InstructIR cierra el proceso
textual y conserva ONNX. Stop invalida resultados, solicita terminar ONNX/cierra Qwen y descarga
cuando el worker sale. Una operación nativa puede tardar en responder a esa solicitud.

## Invariantes para mantener y extender

- Documento: BGR uint8, buffers propios y forma/tipo estables para el historial.
- Worker: no toca widgets y no adopta resultados sin revisar identidad/revisión/generación.
- Preview no incrementa historial; Apply no usa un resultado de otro estado.
- Los originales en disco se conservan; las exportaciones neurales bloquean origen y galería.
- Nombres visibles no forman rutas UUID administradas; antes de borrar se verifica carpeta/nombre.
- Fallar al persistir settings conserva el estado vigente. Ocultar filtros no cambia su historial.
- Pesos y ejecutables se verifican. No se cambia un hash para aceptar una procedencia desconocida.
- Una respuesta textual no instala dependencias, modelos ni ejecuta órdenes del sistema.

Para añadir un filtro, extiende catálogo/parámetros y procesador, expón su opción y prueba el
resultado/historial. Una operación nueva debe ser reproducible o conservar su raster de forma
explícita. Un repositorio alternativo debe cumplir el protocolo y sus errores. Un modelo nuevo
requiere revisar licencia, procedencia, grafo, preprocessing/postprocessing, RAM, cancelación y
despliegue. Apply 2× necesita cambiar historial, máscaras y comparaciones; quitar el chequeo
de forma sería incorrecto. Una restauración regional necesita ejecutar y componer la máscara.

## Seguridad y documentación de mantenimiento

El procesamiento es local. llama.cpp escucha en `127.0.0.1` con clave efímera; el navegador
gestiona el acceso privado a GitHub. Credenciales de publicación pertenecen al mantenimiento,
nunca al runtime distribuido, URLs, Markdown o logs publicados. Una Release no cambia la
visibilidad privada del repositorio.

El desarrollo puede contener fotografías, evaluaciones, entornos, credenciales externas y
respaldos. La publicación usa una selección permitida, revisión de texto y hashes sobre una
copia basada en historial ya publicado; no sube carpetas de laboratorio ni historial local.
El escaneo es preventivo y no prueba ausencia matemática de cualquier dato sensible.
La documentación usa rutas relativas y variables genéricas, sin rutas personales.

Neural Edge declara permiso `private-noncommercial-research`; una distribución privada y las
licencias de bibliotecas no autorizan automáticamente uso comercial o clínico de sus pesos.
Los demás modelos y runtimes conservan los avisos correspondientes.

Las pruebas cubren dominio, persistencia, Qt, revisiones, colas y cancelación. Los dobles
validan coordinación; no prueban calidad neural. Los smokes sintéticos del ejecutable prueban
contratos/dimensiones/rutas, no superioridad general. Regenera el catálogo con
`python tools/generate_architecture_reference.py`: analiza AST sin importar/ejecutar el producto.
Sus llamadas son referencias estáticas, no un grafo completo de despacho dinámico.
