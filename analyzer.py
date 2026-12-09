"""Bounded, non-executing Python syntax and heuristic name analysis."""
import ast
import builtins
import symtable

MESSAGES = {
    'English': {
        'indent': ('Python cannot determine the block structure.', 'Align block indentation using four spaces and avoid mixing tabs and spaces.'),
        'syntax': ('Python could not compile this source.', 'Inspect the indicated line and the preceding line for missing delimiters, colons or invalid syntax.'),
        'name': ('Name {name} has no visible global binding in this file.', 'Check spelling, imports, and initialization. Dynamic bindings may make this warning a false positive.'),
        'bare': ('A bare except catches even system-exit exceptions.', 'Catch the specific exception types expected by this operation.'),
    },
    'Deutsch': {
        'indent': ('Python kann die Blockstruktur nicht erkennen.', 'Einrückungen mit vier Leerzeichen ausrichten und Tabs nicht mit Leerzeichen mischen.'),
        'syntax': ('Python konnte den Quelltext nicht kompilieren.', 'Die angegebene und die vorherige Zeile auf fehlende Klammern, Doppelpunkte oder ungültige Syntax prüfen.'),
        'name': ('Für {name} ist keine globale Definition in dieser Datei sichtbar.', 'Schreibweise, Imports und Initialisierung prüfen. Dynamische Bindungen können Fehlalarme verursachen.'),
        'bare': ('Ein nacktes except fängt auch SystemExit ab.', 'Nur die erwarteten Ausnahmetypen abfangen.'),
    },
    'العربية': {
        'indent': ('تعذر على بايثون تحديد بنية الكتل البرمجية.', 'وحّد المسافات البادئة إلى أربع مسافات وتجنب خلطها بعلامات الجدولة.'),
        'syntax': ('تعذر ترجمة الكود بسبب خطأ في الصياغة.', 'راجع السطر المحدد والسابق بحثاً عن الأقواس أو النقطتين أو الصياغة غير الصحيحة.'),
        'name': ('لا يظهر تعريف عام للاسم {name} في هذا الملف.', 'راجع التهجئة والاستيراد والتهيئة. قد تظهر إنذارات خاطئة عند استخدام تعريفات ديناميكية.'),
        'bare': ('يلتقط except غير المقيّد حتى استثناءات إنهاء البرنامج.', 'حدد أنواع الاستثناءات المتوقعة فقط.'),
    },
}


def analyze(source, language='English'):
    if not isinstance(source, str) or len(source) > 100_000:
        raise ValueError('Provide Python text of at most 100,000 characters.')
    messages = MESSAGES.get(language, MESSAGES['English'])
    lines = source.splitlines()
    results = []
    def add(kind, line, severity, category, name='', detail=''):
        reason, suggestion = messages[category]
        results.append(dict(kind=kind, line=line, severity=severity, reason=reason.format(name=name) + (' ' + detail if detail else ''), suggestion=suggestion, source=lines[line-1] if 0 < line <= len(lines) else ''))
    try:
        compile(source, '<analysis>', 'exec')  # Compile only: never execute.
        tree = ast.parse(source)
        table = symtable.symtable(source, '<analysis>', 'exec')
    except SyntaxError as exc:
        add(type(exc).__name__, exc.lineno or 1, 'error', 'indent' if isinstance(exc, IndentationError) else 'syntax', detail=exc.msg)
        return results
    except (ValueError, RecursionError, OverflowError) as exc:
        raise ValueError('Source exceeds parser limits or contains invalid characters.') from exc
    known = set(dir(builtins)) | {'__file__', '__name__', '__package__', '__spec__', '__loader__', '__builtins__', '__annotations__', '__doc__'}
    known |= {s.get_name() for s in table.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()}
    # Global assignments in nested scopes may define names dynamically.
    pending = [table]; tables = []
    while pending:
        t = pending.pop(); tables.append(t); pending.extend(t.get_children())
        known |= {s.get_name() for s in t.get_symbols() if s.is_global() and s.is_assigned()}
    if not any(isinstance(n, ast.ImportFrom) and any(a.name == '*' for a in n.names) for n in ast.walk(tree)):
        missing = {s.get_name() for t in tables for s in t.get_symbols() if s.is_referenced() and s.is_global() and s.get_name() not in known}
        # Report only if name is never bound anywhere in the file; avoids misattributing a local use.
        bound = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        bound |= {a.arg for a in ast.walk(tree) if isinstance(a, ast.arg)}
        bound |= {s.get_name() for t in tables for s in t.get_symbols() if s.is_imported() or s.is_namespace() or s.is_assigned()}
        for n in ast.walk(tree):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load) and n.id in missing - bound:
                add('Possible undefined name', n.lineno, 'warning', 'name', name=n.id)
    for n in ast.walk(tree):
        if isinstance(n, ast.ExceptHandler) and n.type is None:
            add('Bare except', n.lineno, 'warning', 'bare')
    return sorted(results, key=lambda x: (x['line'], x['kind']))
