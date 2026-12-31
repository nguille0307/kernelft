"""Generate the 1.5 symbol reference by static AST inspection, without importing product code."""
from __future__ import annotations

import ast
from collections import defaultdict
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "REFERENCIA-FUNCIONES-1.5.md"
EXTRA = ("tests/test_release_15.py", "tools/generate_architecture_reference.py")
PUBLISHED_TOOLS = {
    "generate_doc_examples.py", "generate_architecture_reference.py", "stage_reconstruction_planner.py",
    "reconstruction_candidate_guard.py", "reconstruction_phase0_eval_cases.py",
    "reconstruction_phase0_execute.py", "reconstruction_phase0_planner.py",
    "reconstruction_qwen_smoke.py", "reconstruction_qwen_qt_smoke.py",
    "scharr_candidate.py", "scharr_reference.py", "neural_edge_refinement_study.py",
    "neural_reconstruction_gain_preview.py", "export_pidi_edge_model.py",
}


def selected_sources(root: Path = ROOT) -> list[str]:
    """Use versioned product/tests plus the explicit new release files; exclude private labs."""
    names = subprocess.check_output(
        ["git", "-C", str(root), "ls-files", "--", "app.py", "kernelft", "packaging", "tests", "tools"],
        text=True,
    ).splitlines()
    names.extend(EXTRA)
    names.extend("tools/" + name for name in PUBLISHED_TOOLS)
    return sorted({name for name in names if name.endswith(".py") and (root / name).is_file()
                   and (not name.startswith("tools/") or Path(name).name in PUBLISHED_TOOLS)})


def dotted(node: ast.AST) -> str:
    """Render only readable names for a call target; omit arbitrary expression contents."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = dotted(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return ""


def short(value: str, limit: int = 180) -> str:
    """Keep signatures readable without dumping large defaults or model prompts."""
    value = " ".join(value.split()).replace("`", "'")
    return value if len(value) <= limit else value[:limit - 1] + "…"


def local_nodes(node: ast.AST):
    """Visit a function body without attributing nested callback bodies to its effects."""
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        yield child
        yield from local_nodes(child)


def describe_function(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    """Describe source-visible effects, returns and calls without inventing runtime guarantees."""
    nodes = list(local_nodes(node))
    calls = sorted({dotted(n.func) for n in nodes if isinstance(n, ast.Call)} - {""})
    writes = sorted({dotted(target) for n in nodes if isinstance(n, (ast.Assign, ast.AnnAssign, ast.AugAssign))
                     for target in (n.targets if isinstance(n, ast.Assign) else [n.target])
                     if dotted(target).startswith(("self.", "cls."))})
    errors = sorted({dotted(n.exc.func if isinstance(n.exc, ast.Call) else n.exc)
                     for n in nodes if isinstance(n, ast.Raise) and n.exc is not None} - {""})
    doc = ast.get_docstring(node)
    parts = [short(doc, 800)] if doc else []
    if writes:
        parts.append("Actualiza estado: " + ", ".join(f"`{x}`" for x in writes) + ".")
    if errors:
        parts.append("Puede lanzar explícitamente: " + ", ".join(f"`{x}`" for x in errors) + ".")
    returns = [n for n in nodes if isinstance(n, ast.Return) and n.value is not None]
    if returns:
        parts.append("Devuelve " + (f"`{short(ast.unparse(node.returns))}`" if node.returns else
                     "un resultado calculado o una decisión de salida") + ".")
    if any(isinstance(n, ast.Assert) for n in nodes):
        parts.append("Comprueba invariantes mediante aserciones; no sustituyen validación de entradas en producción.")
    if any(isinstance(n, ast.Yield) for n in nodes):
        parts.append("Produce elementos de forma incremental.")
    if calls:
        parts.append("Colabora mediante: " + ", ".join(f"`{x}`" for x in calls) + ".")
    if not parts:
        parts.append("Declaración de contrato o implementación sin efectos/calls detectables por AST; consulta el enlace de código.")
    return " ".join(parts)


def module_name(name: str) -> str:
    """Convert a repository source path into its import name."""
    return name.removesuffix(".py").replace("/", ".").removesuffix(".__init__")


def imports_for(tree: ast.Module, name: str) -> set[str]:
    """Resolve internal import edges, including imports made inside functions."""
    package = module_name(name).split(".")
    if not name.endswith("/__init__.py"):
        package = package[:-1]
    edges = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            edges.update(alias.name for alias in node.names if alias.name.startswith("kernelft"))
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                prefix = package[:len(package) - node.level + 1]
                target = ".".join(prefix + ([node.module] if node.module else []))
            else:
                target = node.module or ""
            if target.startswith("kernelft"):
                edges.add(target)
    return edges


def write_symbols(lines: list[str], nodes: list[ast.stmt], name: str, prefix: str = "") -> tuple[int, int]:
    """Document every named class/function, including callbacks nested inside functions."""
    classes = functions = 0
    for node in nodes:
        if isinstance(node, ast.ClassDef):
            classes += 1
            qualified = prefix + node.name
            bases = ", ".join(ast.unparse(base) for base in node.bases) or "object"
            fields = [f"`{n.target.id}: {short(ast.unparse(n.annotation))}`"
                      for n in node.body if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name)]
            lines.extend([f"#### Clase `{qualified}`", "", f"Base(s): `{short(bases)}`. " +
                          f"[Código](../{name}#L{node.lineno}).", ""])
            if ast.get_docstring(node):
                lines.extend([short(ast.get_docstring(node), 1600), ""])
            if fields:
                lines.extend(["Campos/contrato: " + ", ".join(fields) + ".", ""])
            c, f = write_symbols(lines, node.body, name, qualified + ".")
            classes += c
            functions += f
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions += 1
            qualified = prefix + node.name
            signature = short(ast.unparse(node.args), 500)
            suffix = f" -> {short(ast.unparse(node.returns))}" if node.returns else ""
            decorators = ", ".join(short(ast.unparse(d)) for d in node.decorator_list)
            lines.extend([f"- **`{qualified}({signature}){suffix}`** " +
                          f"([código](../{name}#L{node.lineno}))" +
                          (f" · decoradores: `{decorators}`" if decorators else ""),
                          "  " + describe_function(node), ""])
            c, f = write_symbols(lines, node.body, name, qualified + ".<local>.")
            classes += c
            functions += f
        else:
            # Named callbacks can be declared under a conditional/try block.
            for field in ("body", "orelse", "finalbody"):
                body = getattr(node, field, [])
                if body:
                    c, f = write_symbols(lines, body, name, prefix)
                    classes += c
                    functions += f
    return classes, functions


def generate(root: Path = ROOT, output: Path = OUTPUT) -> tuple[int, int, int]:
    """Write deterministic source-relative Markdown and report complete symbol counts."""
    sources = selected_sources(root)
    trees = {name: ast.parse((root / name).read_text(encoding="utf-8-sig")) for name in sources}
    edges = {name: imports_for(tree, name) for name, tree in trees.items()}
    consumers = defaultdict(set)
    for source, targets in edges.items():
        for target in targets:
            consumers[target].add(source)
    lines = ["# Referencia de clases y funciones — KernelFT 1.5.0", "",
             "Complementa [la arquitectura](ARQUITECTURA-1.5.md). Generado desde AST sin ejecutar el producto.", "",
             "La firma identifica entradas; el docstring conserva la explicación del autor cuando existe.",
             "Las notas de estado, retornos, excepciones y llamadas describen hechos sintácticos del código.",
             "Una llamada listada puede pertenecer a una rama condicional; no se promete que siempre ocurra.",
             "No se resuelve despacho dinámico. Los callbacks lambda pertenecen al bloque que los construye;",
             "todos los callbacks con nombre y métodos privados sí se enumeran. Las funciones de tests",
             "expresan escenarios/contratos, no servicios del ejecutable. Los enlaces son relativos al repositorio.", ""]
    class_count = function_count = 0
    lines.extend(["## Índice por archivo", ""])
    for name in sources:
        anchor = "archivo-" + name.replace("/", "-").replace(".", "-").replace("_", "-")
        lines.append(f"- [{name}](#{anchor})")
    lines.append("")
    for name, tree in trees.items():
        anchor = "archivo-" + name.replace("/", "-").replace(".", "-").replace("_", "-")
        lines.extend([f'<a id="{anchor}"></a>', "", f"## `{name}`", "", f"[Archivo](../{name}) · import: `{module_name(name)}`.", ""])
        if ast.get_docstring(tree):
            lines.extend([short(ast.get_docstring(tree), 1800), ""])
        constants = [target.id for node in tree.body if isinstance(node, ast.Assign)
                     for target in node.targets if isinstance(target, ast.Name)]
        if constants:
            lines.extend(["Datos/constantes del módulo: " + ", ".join(f"`{x}`" for x in constants) + ".", ""])
        if edges[name]:
            lines.extend(["Dependencias internas: " + ", ".join(f"`{x}`" for x in sorted(edges[name])) + ".", ""])
        used_by = consumers[module_name(name)]
        if used_by:
            lines.extend(["Consumido directamente por: " + ", ".join(f"`{x}`" for x in sorted(used_by)) + ".", ""])
        c, f = write_symbols(lines, tree.body, name)
        class_count += c
        function_count += f
        if not c and not f:
            lines.extend(["Bloque de entrada, catálogo o reexportación; no declara clases ni funciones propias.", ""])
    total_ast = sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for tree in trees.values() for n in ast.walk(tree))
    if total_ast != function_count:
        raise RuntimeError(f"Incomplete function reference: {function_count}/{total_ast}")
    lines.insert(10, f"Cobertura: **{len(sources)} archivos, {class_count} clases y {function_count} funciones/métodos**.")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return len(sources), class_count, function_count


if __name__ == "__main__":
    print("Documented files/classes/functions:", generate())
