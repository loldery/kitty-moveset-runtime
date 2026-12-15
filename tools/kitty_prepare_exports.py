#!/usr/bin/env python3
"""Automatically reconstruct completed Kitty chunk indexes without changing source exports.

Runs on the user's computer, not inside Potassium. This does not import into
Studio, decode models, or establish playback/permissions. Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time

from reassemble_gms import ArchiveError, DEFAULT_MAX_BYTES, load_index, reassemble


def digest_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def digest_parts(parts) -> str:
    combined = hashlib.sha256()
    for _, path, _, _ in parts:
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                combined.update(block)
    return combined.hexdigest()


def atomic_json(path: Path, document: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                         prefix=".kitty-prepare-", suffix=".tmp", delete=False) as stream:
            name = Path(stream.name)
            json.dump(document, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if name is not None and name.exists():
            name.unlink()


def inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root)
        return True
    except (ValueError, OSError):
        return False


def prepare_once(root: Path, *, max_bytes=DEFAULT_MAX_BYTES, cache=None, max_indexes=10000) -> dict:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("A origem deve ser a pasta de exports/Kitty.")
    cache = cache if cache is not None else {}
    rows = []
    limited = False
    for index in root.rglob("*.chunks.json"):
        if len(rows) >= max_indexes:
            limited = True
            break
        rel = str(index.relative_to(root))
        row = {"index": rel, "status": "pending"}
        rows.append(row)
        if not inside(index, root):
            row.update(status="rejected", error="Índice aponta para fora da pasta selecionada.")
            continue
        try:
            index_path, document, parts = load_index(index, max_bytes=max_bytes)
            # Checking every part stat allows a formerly missing/growing part to be retried.
            key = (digest_file(index_path), tuple((str(p), p.stat().st_size, p.stat().st_mtime_ns)
                                                for _, p, _, _ in parts))
            if any(not inside(p, root) for _, p, _, _ in parts):
                raise ArchiveError("Parte fora da pasta selecionada.")
            out = index_path.with_name(index_path.stem + "." + key[0][:16] + ".reassembled.json")
            if not inside(out, root):
                raise ArchiveError("Saída aponta para fora da pasta selecionada.")
            previous = cache.get(rel)
            if previous and previous["key"] == key and out.is_file() \
                    and out.stat().st_size == previous["bytes"] \
                    and out.stat().st_mtime_ns == previous["mtime_ns"]:
                # File stats only select a candidate for reuse. Current bytes are
                # checked against the already reconstructed/validated payload.
                if digest_parts(parts) != previous["sha256"]:
                    raise ArchiveError("As partes foram alteradas desde a última reconstrução verificada.")
                if digest_file(out) != previous["sha256"]:
                    raise ArchiveError("A saída foi alterada desde a última reconstrução; ela foi preservada.")
                row.update(status="ready", file=str(out.relative_to(root)), sha256=previous["sha256"],
                           bytes=previous["bytes"], reused=True)
                continue
            if out.exists():
                # A same-name file is not accepted merely because it exists.
                # Rebuild to a unique sibling and compare, keeping the old result untouched.
                with tempfile.TemporaryDirectory(prefix=".kitty-check-", dir=index_path.parent) as scratch:
                    rebuilt = Path(scratch) / "reassembled.json"
                    result = reassemble(index_path, rebuilt, max_bytes=max_bytes)
                    expected = digest_file(rebuilt)
                    if digest_file(out) != expected:
                        raise ArchiveError("A saída existente diverge das partes; ela foi preservada.")
                reused = True
            else:
                result = reassemble(index_path, out, max_bytes=max_bytes)
                expected = digest_file(out)
                reused = False
            stat = out.stat()
            cache[rel] = {"key": key, "sha256": expected, "bytes": stat.st_size, "mtime_ns": stat.st_mtime_ns}
            row.update(status="ready", file=str(out.relative_to(root)), sha256=expected,
                       bytes=stat.st_size, reused=reused)
        except (ArchiveError, ValueError, OSError, UnicodeError, RecursionError, OverflowError) as exc:
            cache.pop(rel, None)
            row.update(status="pending_or_invalid", error=str(exc)[:500])
    summary = {"indexes": len(rows), "ready": sum(r["status"] == "ready" for r in rows),
               "pendingOrInvalid": sum(r["status"] != "ready" for r in rows), "indexLimitReached": limited}
    document = {"format": "KITTY-PREPARED-EXPORTS", "version": 1,
                "status": "partial" if limited or summary["pendingOrInvalid"] else "ready" if rows else "no_indexes",
                "source": str(root), "summary": summary, "results": rows,
                "engineValidated": False,
                "limitations": ["Reconstrução de bytes/JSON; não verifica reprodução, rig ou permissões.",
                                "Os arquivos de origem e saídas divergentes não são sobrescritos."]}
    atomic_json(root / "kitty_prepared_exports.json", document)
    return document


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Pasta Kitty ou uma pasta de exportação")
    parser.add_argument("--watch", action="store_true", help="Continuar observando novos índices/partes")
    parser.add_argument("--interval", type=float, default=5, help="Intervalo em segundos (2–60)")
    parser.add_argument("--max-mib", type=int, default=512, help="Limite por clipe reconstruído")
    args = parser.parse_args(argv)
    if not 2 <= args.interval <= 60 or not 1 <= args.max_mib <= 512:
        parser.error("Use intervalo de 2–60 s e limite de 1–512 MiB.")
    cache = {}
    last = None
    try:
        while True:
            report = prepare_once(args.folder, max_bytes=args.max_mib * 1024 * 1024, cache=cache)
            message = json.dumps(report["summary"], ensure_ascii=False)
            if message != last:
                print(message, flush=True)
                last = message
            if not args.watch:
                return 0 if report["status"] in ("ready", "no_indexes") else 2
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("Observação encerrada; arquivos preservados.")
        return 0
    except (OSError, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
