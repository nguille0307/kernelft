#ifndef AppVersion
  #define AppVersion "1.7.0"
#endif
#ifndef SliceSize
  ; Production parts; tests pass /DSliceSize=<bytes> to exercise multi-part setups quickly.
  #define SliceSize "1500000000"
#endif
#ifndef AppName
  #define AppName "KernelFT"
#endif
#ifndef AppIdValue
  ; Tests compile with another AppId/AppName so they never touch a real installation.
  #define AppIdValue "{{382F1A9C-9CEF-4A5E-9E9B-7F82EE689284}"
#endif
#define AppRepo "https://github.com/nguille0307/kernelft"
#define Internal "{app}\_internal\kernelft"
#define DistInternal "..\dist\KernelFT\_internal\kernelft"
; The Qwen planner is optional at build time (tools/stage_reconstruction_planner.py stages it).
; Without it the setup simply has no Full type and no planner component.
#if FileExists(SourcePath + "..\dist\KernelFT\_internal\kernelft\bundled_planner\llama-server.exe")
  #define HasPlanner
  #define FullType " full"
#else
  #define FullType ""
#endif

[Setup]
AppId={#AppIdValue}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=KernelFT
AppPublisherURL={#AppRepo}
AppSupportURL={#AppRepo}/issues
AppUpdatesURL={#AppRepo}/releases
DefaultDirName={localappdata}\Programs\KernelFT
DefaultGroupName=KernelFT
DisableDirPage=no
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible and not arm64
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
OutputDir=..\dist\installers
OutputBaseFilename=KernelFT-{#AppVersion}-windows-x64-setup
SetupIconFile=..\kernelft\ui\assets\kft_icon.ico
UninstallDisplayIcon={app}\KernelFT.exe
UninstallDisplayName={#AppName} {#AppVersion}
InfoBeforeFile=installer-info.txt
Compression=lzma2/max
SolidCompression=yes
; Large Qwen weights are spread over numbered .bin parts. They are written last, so a
; setup without the planner never needs the parts that only contain it.
DiskSpanning=yes
DiskSliceSize={#SliceSize}
SlicesPerDisk=1
WizardStyle=modern
WizardSizePercent=110
CloseApplications=yes
RestartApplications=no
UsePreviousAppDir=yes
UsePreviousTasks=yes
UsePreviousSetupType=yes
SetupLogging=yes
VersionInfoVersion={#AppVersion}
VersionInfoProductName={#AppName}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[CustomMessages]
english.TypeFull=Full: editor + all local AI models (about 5.3 GB)
spanish.TypeFull=Completa: editor + todos los modelos de IA locales (unos 5,3 GB)
english.TypeStandard=Recommended: editor + Neural Edge + Neural Reconstruction
spanish.TypeStandard=Recomendada: editor + Neural Edge + Neural Reconstruction
english.TypeCompact=Editor only, without AI models
spanish.TypeCompact=Solo el editor, sin modelos de IA
english.TypeCustom=Custom
spanish.TypeCustom=Personalizada
english.CompMain=KernelFT: editor, filters, zones, kernels, Gallery and guide
spanish.CompMain=KernelFT: editor, filtros, zonas, kernels, Galería y guía
english.CompAI=Local AI models (run on your CPU, offline)
spanish.CompAI=Modelos de IA locales (se ejecutan en tu CPU, sin conexión)
english.CompEdge=Neural Edge (PiDi-Edge Small) — learned colored edges
spanish.CompEdge=Neural Edge (PiDi-Edge Small) — bordes de color aprendidos
english.CompRecon=Neural Reconstruction — InstructIR + BGE, restoration from text
spanish.CompRecon=Neural Reconstruction — InstructIR + BGE, restauración desde texto
english.CompPlanner=Qwen3-8B planner — splits compound requests (needs ~5 GB and plenty of RAM)
spanish.CompPlanner=Planificador Qwen3-8B — divide peticiones compuestas (necesita ~5 GB y bastante RAM)
english.DeleteUserData=Also delete your Gallery images, settings and installed models?%n%n%1%n%nChoose No to keep them for a future installation.
spanish.DeleteUserData=¿Borrar también las imágenes de tu Galería, los ajustes y los modelos instalados?%n%n%1%n%nElige No para conservarlos para una instalación futura.

[Types]
Name: "standard"; Description: "{cm:TypeStandard}"
#ifdef HasPlanner
Name: "full"; Description: "{cm:TypeFull}"
#endif
Name: "compact"; Description: "{cm:TypeCompact}"
Name: "custom"; Description: "{cm:TypeCustom}"; Flags: iscustom

[Components]
Name: "main"; Description: "{cm:CompMain}"; Types: standard compact custom{#FullType}; Flags: fixed
Name: "ai"; Description: "{cm:CompAI}"; Types: standard{#FullType}
Name: "ai\neuraledge"; Description: "{cm:CompEdge}"; Types: standard{#FullType}
Name: "ai\reconstruction"; Description: "{cm:CompRecon}"; Types: standard{#FullType}
#ifdef HasPlanner
Name: "ai\planner"; Description: "{cm:CompPlanner}"; Types: full
#endif

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[InstallDelete]
; Upgrading with fewer components must not leave old model files behind (a 1.5 install
; could keep a 5 GB planner). User models in AppData are never touched here.
Type: filesandordirs; Name: "{#Internal}\bundled_model"; Components: not ai\neuraledge
Type: filesandordirs; Name: "{#Internal}\bundled_instructir"; Components: not ai\reconstruction
#ifdef HasPlanner
Type: filesandordirs; Name: "{#Internal}\bundled_planner"; Components: not ai\planner
#else
Type: filesandordirs; Name: "{#Internal}\bundled_planner"
#endif

[Files]
; Application. ONNX Runtime stays in the base install so a model can be added later.
Source: "..\dist\KernelFT\*"; DestDir: "{app}"; Components: main; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "\_internal\kernelft\bundled_model\*,\_internal\kernelft\bundled_instructir\*,\_internal\kernelft\bundled_planner\*"
Source: "{#DistInternal}\bundled_model\*"; DestDir: "{#Internal}\bundled_model"; Components: ai\neuraledge; Flags: ignoreversion recursesubdirs solidbreak
Source: "{#DistInternal}\bundled_instructir\*"; DestDir: "{#Internal}\bundled_instructir"; Components: ai\reconstruction; Flags: ignoreversion recursesubdirs solidbreak
#ifdef HasPlanner
Source: "{#DistInternal}\bundled_planner\*"; DestDir: "{#Internal}\bundled_planner"; Components: ai\planner; Excludes: "*.gguf"; Flags: ignoreversion recursesubdirs solidbreak
; Quantized weights compress poorly; store once, last, without recompressing them.
Source: "{#DistInternal}\bundled_planner\*.gguf"; DestDir: "{#Internal}\bundled_planner"; Components: ai\planner; Flags: ignoreversion nocompression solidbreak
#endif

[Icons]
Name: "{userprograms}\{#AppName}"; Filename: "{app}\KernelFT.exe"; WorkingDir: "{app}"
Name: "{userdesktop}\{#AppName}"; Filename: "{app}\KernelFT.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\KernelFT.exe"; Description: "{cm:LaunchProgram,KernelFT}"; Flags: nowait postinstall skipifsilent

[Code]
{ Uninstall keeps user data by default. Only an explicit "Yes" in an interactive
  uninstall removes %LOCALAPPDATA%\KernelFT (Gallery, settings, models, cache). }
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  DataDir: String;
begin
  if CurUninstallStep <> usPostUninstall then
    Exit;
  DataDir := ExpandConstant('{localappdata}\KernelFT');
  if UninstallSilent or not DirExists(DataDir) then
    Exit;
  if MsgBox(FmtMessage(CustomMessage('DeleteUserData'), [DataDir]),
            mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
    DelTree(DataDir, True, True, True);
end;
