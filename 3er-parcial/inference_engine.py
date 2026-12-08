"""Encadenamiento hacia adelante para bases de conocimiento proposicionales.

El motor es explicable: solo deriva literales cuando una regla A -> B tiene un
antecedente demostrado por hechos disponibles. Para reglas Horn frecuentes,
como (p AND q) -> r, aplica modus ponens generalizado.
"""
from __future__ import annotations

from typing import Any, Iterable

from logic_engine import (Atom, Binary, Formula, Not, canonical_atom, formula_key, format_formula, parse_formula, split_text_statements, strip_entry_label)


def _flatten_and(node: Formula) -> list[Formula]:
    if isinstance(node, Binary) and node.op == "AND":
        return _flatten_and(node.left) + _flatten_and(node.right)
    return [node]


def _literal(node: Formula) -> tuple[str, bool] | None:
    if isinstance(node, Atom):
        return canonical_atom(node.text), True
    if isinstance(node, Not) and isinstance(node.child, Atom):
        return canonical_atom(node.child.text), False
    return None


def forward_chain_from_text(text: str, *, max_steps: int = 10000) -> dict[str, Any]:
    """Analiza reglas y hechos escritos en un único cuadro de texto.

    Separa enunciados por líneas, puntos de cierre o punto y coma, formaliza cada
    uno y ejecuta el mismo motor de encadenamiento que utiliza el modo manual.
    """
    premises: list[dict[str, Any]] = []
    parse_warnings: list[str] = []
    for index, statement in enumerate(split_text_statements(text), start=1):
        content = strip_entry_label(statement)
        if not content:
            continue
        node, _rewritten, warnings = parse_formula(content)
        premises.append({
            "id": index,
            "original_text": statement,
            "node": node,
        })
        parse_warnings.extend(warnings)

    if not premises:
        return {
            "status": "No se detectaron enunciados para el encadenamiento.",
            "initial_facts": [], "facts": [], "derivations": [], "conclusions": [],
            "conflicts": [], "rules_count": 0, "warnings": [],
            "method": "Encadenamiento hacia adelante.", "input_statements": [],
        }

    result = forward_chain(premises, max_steps=max_steps)
    result["warnings"] = list(dict.fromkeys(parse_warnings + result.get("warnings", [])))
    result["input_statements"] = [item["original_text"] for item in premises]
    result["input_statement_count"] = len(premises)
    if len(premises) > 1:
        result["status"] = f"Se analizaron {len(premises)} enunciados. {result['status']}"
    return result


def forward_chain(
    premises: Iterable[dict[str, Any]],
    *,
    max_steps: int = 10000,
) -> dict[str, Any]:
    """Deriva conclusiones a partir de premisas/reglas introducidas manualmente.

    Cada premise debe incluir ``id``, ``original_text`` y ``node`` (AST Formula).
    Reglas admitidas: condicionales cuyo consecuente sea un átomo, su negación o
    una conjunción de dichos literales. Los antecedentes pueden ser conjunciones,
    disyunciones y literales; la conjunción exige que todos los elementos estén
    probados. No realiza diagnóstico clínico.
    """
    items = list(premises)
    positive: set[str] = set()
    negative: set[str] = set()
    literal_sources: dict[tuple[str, bool], str] = {}
    known_formula_keys: set[str] = set()
    known_formula_sources: dict[str, str] = {}
    initial_facts: list[dict[str, Any]] = []
    derivations: list[dict[str, Any]] = []
    warnings: list[str] = []

    # Se consideran hechos los átomos/negaciones y las partes de conjunciones
    # afirmadas. Si una entrada contiene varias premisas unidas por AND, también
    # se extraen de ella las reglas condicionales independientes.
    rules: list[dict[str, Any]] = []
    for position, item in enumerate(items, start=1):
        node: Formula = item["node"]
        source = f"Premisa #{item.get('id', position)}: {item.get('original_text', format_formula(node))}"
        known_formula_keys.add(formula_key(node))
        known_formula_sources.setdefault(formula_key(node), source)
        for asserted in _flatten_and(node):
            if isinstance(asserted, Binary) and asserted.op == "IMP":
                rules.append({
                    "id": item.get("id", position),
                    "label": f"R{len(rules) + 1}",
                    "source": source,
                    "node": asserted,
                    "antecedent": asserted.left,
                    "consequent": asserted.right,
                })
                continue
            asserted_key = formula_key(asserted)
            known_formula_keys.add(asserted_key)
            known_formula_sources.setdefault(asserted_key, source)
            for fact_node in _flatten_and(asserted):
                lit = _literal(fact_node)
                if lit is None:
                    fact_key = formula_key(fact_node)
                    known_formula_keys.add(fact_key)
                    known_formula_sources.setdefault(fact_key, source)
                    continue
                atom, truth = lit
                target = positive if truth else negative
                key = (atom, truth)
                if atom not in target:
                    target.add(atom)
                    literal_sources[key] = source
                    initial_facts.append({
                        "Proposición": ("" if truth else "¬") + atom,
                        "Tipo": "Hecho inicial",
                        "Origen": source,
                        "Justificación": "Premisa proporcionada por el usuario",
                    })

    def prove(node: Formula) -> tuple[bool, list[tuple[str, bool]], str]:
        lit = _literal(node)
        if lit is not None:
            atom, truth = lit
            available = positive if truth else negative
            if atom in available:
                return True, [(atom, truth)], literal_sources.get((atom, truth), "hecho conocido")
            return False, [], ""
        key = formula_key(node)
        if key in known_formula_keys:
            return True, [], known_formula_sources.get(key, "premisa compuesta registrada")
        if isinstance(node, Binary) and node.op == "AND":
            left_ok, left_evidence, left_source = prove(node.left)
            right_ok, right_evidence, right_source = prove(node.right)
            if left_ok and right_ok:
                evidence = left_evidence + right_evidence
                sources = "; ".join(dict.fromkeys(filter(None, [left_source, right_source])))
                return True, evidence, sources
            return False, [], ""
        if isinstance(node, Binary) and node.op == "OR":
            left = prove(node.left)
            if left[0]:
                return left
            return prove(node.right)
        return False, [], ""

    def consequent_literals(node: Formula) -> list[tuple[str, bool]] | None:
        if isinstance(node, Binary) and node.op == "AND":
            left = consequent_literals(node.left)
            right = consequent_literals(node.right)
            if left is None or right is None:
                return None
            return left + right
        lit = _literal(node)
        return [lit] if lit is not None else None

    changed = True
    step = 0
    firing_order = 0
    fired_rules: set[int] = set()
    rule_firings: list[dict[str, Any]] = []
    while changed:
        changed = False
        for rule_index, rule in enumerate(rules):
            if rule_index in fired_rules:
                continue
            ok, evidence, source_text = prove(rule["antecedent"])
            if not ok:
                continue
            conclusions = consequent_literals(rule["consequent"])
            if conclusions is None:
                fired_rules.add(rule_index)
                warnings.append(
                    f"{rule['label']} tiene un consecuente complejo que no es una conjunción de literales; "
                    "se conservó como regla lógica, pero el encadenamiento no lo convirtió en un hecho atómico."
                )
                continue

            fired_rules.add(rule_index)
            firing_order += 1
            used = ", ".join(("" if sign else "¬") + name for name, sign in evidence) or source_text or "antecedente registrado"
            newly_inferred: list[str] = []
            for atom, truth in conclusions:
                target = positive if truth else negative
                if atom in target:
                    continue
                step += 1
                if step > max_steps:
                    warnings.append(f"El encadenamiento alcanzó el límite preventivo de {max_steps} inferencias.")
                    break
                target.add(atom)
                literal_sources[(atom, truth)] = f"Inferencia {step} por {rule['label']}"
                inferred = ("" if truth else "¬") + atom
                newly_inferred.append(inferred)
                derivations.append({
                    "Paso": step,
                    "Regla": rule["label"],
                    "Regla ingresada": rule["source"],
                    "Antecedente demostrado": format_formula(rule["antecedent"]),
                    "Hechos utilizados": used,
                    "Conclusión": inferred,
                })
                initial_facts.append({
                    "Proposición": inferred,
                    "Tipo": "Conclusión derivada",
                    "Origen": rule["label"],
                    "Justificación": f"El antecedente se satisfizo con: {used}",
                })
                changed = True
            rule_firings.append({
                "Orden": firing_order,
                "Regla": rule["label"],
                "Regla ingresada": rule["source"],
                "Antecedente demostrado": format_formula(rule["antecedent"]),
                "Evidencia": used,
                "Consecuentes": ", ".join(_format_literal(item) for item in conclusions),
                "Nuevos hechos": ", ".join(newly_inferred) or "Sin hechos nuevos (ya conocidos)",
            })

    conflicts = sorted(positive.intersection(negative))
    facts = [
        {"Proposición": atom, "Valor": "V", "Origen": literal_sources.get((atom, True), "hecho conocido")}
        for atom in sorted(positive)
    ] + [
        {"Proposición": f"¬{atom}", "Valor": "V (negación)" , "Origen": literal_sources.get((atom, False), "hecho conocido")}
        for atom in sorted(negative)
    ]
    conclusions = sorted({row["Conclusión"] for row in derivations})

    if conflicts:
        status = "Inconsistente: se conocen un literal y su negación. Las conclusiones deben revisarse."
    elif conclusions:
        status = f"Encadenamiento completado: se derivaron {len(conclusions)} conclusión(es) nueva(s)."
    elif rules:
        status = "No se derivaron conclusiones nuevas con los hechos actuales; faltan antecedentes o reglas aplicables."
    else:
        status = "No hay reglas condicionales en el conjunto manual; solo se registraron los hechos introducidos."

    return {
        "status": status,
        "initial_facts": initial_facts,
        "facts": facts,
        "derivations": derivations,
        "rule_firings": rule_firings,
        "conclusions": conclusions,
        "conflicts": conflicts,
        "rules_count": len(rules),
        "warnings": list(dict.fromkeys(warnings)),
        "method": "Encadenamiento hacia adelante (modus ponens generalizado para antecedentes demostrables).",
    }

# ---------------------------------------------------------------------------
# Encadenamiento hacia atrás (backward chaining)
# ---------------------------------------------------------------------------

def _consequent_literals(node: Formula) -> list[tuple[str, bool]] | None:
    """Devuelve los literales que una regla produce; admite conjunciones."""
    if isinstance(node, Binary) and node.op == "AND":
        left = _consequent_literals(node.left)
        right = _consequent_literals(node.right)
        if left is None or right is None:
            return None
        return left + right
    literal = _literal(node)
    return [literal] if literal is not None else None


def _format_literal(literal: tuple[str, bool]) -> str:
    atom, truth = literal
    return atom if truth else f"¬{atom}"


def backward_chain(
    premises: Iterable[dict[str, Any]],
    goal: Formula,
    *,
    max_depth: int = 80,
) -> dict[str, Any]:
    """Intenta demostrar una meta mediante encadenamiento hacia atrás.

    La búsqueda parte de la meta y busca hechos o reglas cuyo consecuente la
    produzca. Los antecedentes conjuntivos deben demostrarse por completo; en
    antecedentes disyuntivos basta una alternativa. Los ciclos se detectan para
    impedir recursión infinita.

    El alcance deliberadamente coincide con el motor hacia adelante: reglas
    condicionales con consecuentes formados por literales o conjunciones de
    literales, con átomos y negaciones como hechos demostrables.
    """
    items = list(premises)
    positive: dict[str, str] = {}
    negative: dict[str, str] = {}
    rules: list[dict[str, Any]] = []
    warnings: list[str] = []

    for position, item in enumerate(items, start=1):
        node: Formula = item["node"]
        source = f"Premisa #{item.get('id', position)}: {item.get('original_text', format_formula(node))}"
        for asserted in _flatten_and(node):
            if isinstance(asserted, Binary) and asserted.op == "IMP":
                produced = _consequent_literals(asserted.right)
                if produced is None:
                    warnings.append(
                        f"La regla de la premisa #{item.get('id', position)} tiene un consecuente complejo; "
                        "no se indexó para el encadenamiento hacia atrás."
                    )
                    continue
                rules.append({
                    "id": item.get("id", position),
                    "label": f"R{len(rules) + 1}",
                    "source": source,
                    "node": asserted,
                    "antecedent": asserted.left,
                    "consequent": asserted.right,
                    "produced": produced,
                })
                continue
            for fact_node in _flatten_and(asserted):
                literal = _literal(fact_node)
                if literal is None:
                    continue
                atom, truth = literal
                target = positive if truth else negative
                target.setdefault(atom, source)

    rule_index: dict[tuple[str, bool], list[dict[str, Any]]] = {}
    for rule in rules:
        for produced_literal in rule["produced"] or []:
            rule_index.setdefault(produced_literal, []).append(rule)

    failures_seen: set[str] = set()

    def failure(message: str) -> list[str]:
        return [message]

    def prove_literal(
        literal: tuple[str, bool],
        ancestors: frozenset[tuple[str, bool]],
        depth: int,
    ) -> tuple[bool, dict[str, Any] | None, list[str]]:
        atom, truth = literal
        fact_map = positive if truth else negative
        display = _format_literal(literal)
        if atom in fact_map:
            return True, {
                "kind": "fact",
                "goal": display,
                "source": fact_map[atom],
                "children": [],
            }, []
        if literal in ancestors:
            return False, None, failure(f"Se detectó un ciclo al intentar demostrar {display}.")
        if depth >= max_depth:
            return False, None, failure(f"Se alcanzó la profundidad máxima al intentar demostrar {display}.")

        candidates = rule_index.get(literal, [])
        if not candidates:
            return False, None, failure(
                f"No existe un hecho ni una regla con la que se pueda demostrar {display}."
            )

        next_ancestors = ancestors | {literal}
        failed_attempts: list[str] = []
        for rule in candidates:
            ok, antecedent_proof, antecedent_failures = prove_formula(
                rule["antecedent"], next_ancestors, depth + 1
            )
            if ok and antecedent_proof is not None:
                return True, {
                    "kind": "rule",
                    "goal": display,
                    "rule": rule["label"],
                    "rule_text": rule["source"].split(": ", 1)[-1],
                    "rule_source": rule["source"],
                    "antecedent": format_formula(rule["antecedent"]),
                    "children": [antecedent_proof],
                }, []
            details = "; ".join(antecedent_failures) or "no se demostraron todos sus antecedentes"
            failed_attempts.append(f"{rule['label']} no se pudo aplicar: {details}")
        return False, None, failed_attempts

    def prove_formula(
        node: Formula,
        ancestors: frozenset[tuple[str, bool]],
        depth: int,
    ) -> tuple[bool, dict[str, Any] | None, list[str]]:
        literal = _literal(node)
        if literal is not None:
            return prove_literal(literal, ancestors, depth + 1)
        if isinstance(node, Binary) and node.op == "AND":
            left_ok, left_proof, left_failures = prove_formula(node.left, ancestors, depth + 1)
            right_ok, right_proof, right_failures = prove_formula(node.right, ancestors, depth + 1)
            if left_ok and right_ok and left_proof and right_proof:
                return True, {
                    "kind": "conjunction",
                    "goal": format_formula(node),
                    "children": [left_proof, right_proof],
                }, []
            return False, None, left_failures + right_failures
        if isinstance(node, Binary) and node.op == "OR":
            left_ok, left_proof, left_failures = prove_formula(node.left, ancestors, depth + 1)
            if left_ok and left_proof:
                return True, {
                    "kind": "alternative",
                    "goal": format_formula(node),
                    "selected": format_formula(node.left),
                    "children": [left_proof],
                }, []
            right_ok, right_proof, right_failures = prove_formula(node.right, ancestors, depth + 1)
            if right_ok and right_proof:
                return True, {
                    "kind": "alternative",
                    "goal": format_formula(node),
                    "selected": format_formula(node.right),
                    "children": [right_proof],
                }, []
            return False, None, left_failures + right_failures
        if isinstance(node, Not):
            return False, None, failure(
                "Solo se admiten metas negativas de átomos (por ejemplo, «no llueve»); "
                "la negación de fórmulas compuestas requiere un método adicional."
            )
        return False, None, failure(
            f"La submeta «{format_formula(node)}» no pertenece al subconjunto admitido "
            "por el motor de encadenamiento hacia atrás."
        )

    goal_literal = _literal(goal)
    ok, proof_tree, failures = prove_formula(goal, frozenset(), 0)

    trace: list[dict[str, Any]] = []

    def collect_trace(proof: dict[str, Any] | None) -> None:
        if not proof:
            return
        for child in proof.get("children", []):
            collect_trace(child)
        if proof.get("kind") == "rule":
            trace.append({
                "Paso": len(trace) + 1,
                "Regla": proof.get("rule", ""),
                "Meta demostrada": proof.get("goal", ""),
                "Antecedente requerido": proof.get("antecedent", ""),
                "Regla ingresada": proof.get("rule_text", ""),
            })

    collect_trace(proof_tree)
    if ok:
        status = f"META DEMOSTRADA: «{format_formula(goal)}». Se utilizaron {len(trace)} regla(s)."
    else:
        status = f"META NO DEMOSTRADA: «{format_formula(goal)}». No se encontró una cadena completa de justificación."

    unique_failures = list(dict.fromkeys(failures))
    failures_seen.update(unique_failures)
    return {
        "goal": format_formula(goal),
        "proved": bool(ok),
        "status": status,
        "proof_tree": proof_tree,
        "trace": trace,
        "rules_count": len(rules),
        "facts_count": len(positive) + len(negative),
        "facts": [
            {"Hecho": name, "Valor": "V", "Origen": source}
            for name, source in sorted(positive.items())
        ] + [
            {"Hecho": f"¬{name}", "Valor": "V (negación)", "Origen": source}
            for name, source in sorted(negative.items())
        ],
        "unproved_subgoals": unique_failures,
        "trace_rows": trace,
        "method": "Encadenamiento hacia atrás: búsqueda dirigida desde la meta, resolución recursiva de antecedentes y detección de ciclos.",
        "warnings": warnings,
    }


def backward_chain_from_text(
    text: str,
    goal_text: str,
    *,
    max_depth: int = 80,
) -> dict[str, Any]:
    """Formaliza enunciados y una meta recibidos como texto y ejecuta backward chaining."""
    statements = split_text_statements(text)
    if not statements:
        raise ValueError("No se encontraron hechos ni reglas en el texto de entrada.")
    premises: list[dict[str, Any]] = []
    warnings: list[str] = []
    for index, statement in enumerate(statements, start=1):
        content = strip_entry_label(statement)
        if not content:
            continue
        node, _rewritten, item_warnings = parse_formula(content)
        premises.append({"id": index, "original_text": statement, "node": node})
        warnings.extend(item_warnings)
    clean_goal = (goal_text or "").strip().strip("¿?¡! .")
    if not clean_goal:
        raise ValueError("Escribe o dicta una meta que el sistema deba demostrar.")
    goal_node, _goal_rewritten, goal_warnings = parse_formula(clean_goal)
    result = backward_chain(premises, goal_node, max_depth=max_depth)
    result["input_statements"] = [item["original_text"] for item in premises]
    result["warnings"] = list(dict.fromkeys(warnings + goal_warnings + result.get("warnings", [])))
    return result
