#!/usr/bin/env python3
"""Reconstruct a verified GMS-ANIMATION or GMS-VFX-BUNDLE v1 JSON from a Kitty chunk index.

Uses only Python's standard library. Does not execute Luau, fetch URLs, or
change Roblox assets. Part files contain consecutive bytes, not standalone
JSON. UTF-8 decoding happens after all parts have been concatenated.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
import zlib

INDEX_SOURCES = {"GMS-ANIMATION-CHUNKED": "GMS-ANIMATION", "GMS-VFX-CHUNKED": "GMS-VFX-BUNDLE"}
INDEX_LIMIT = 16 * 1024 * 1024
DEFAULT_MAX_BYTES = 512 * 1024 * 1024
READ_SIZE = 1024 * 1024
HEX8 = re.compile(r"^[0-9a-fA-F]{8}$")
HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")


class ArchiveError(ValueError):
    """The archive is incomplete, ambiguous, unsafe, or inconsistent."""


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ArchiveError(f"Chave JSON duplicada: {key!r}")
        result[key] = value
    return result


def _reject_constant(value):
    raise ArchiveError(f"Número JSON não finito: {value}")


def _parse_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ArchiveError("Número JSON excede o intervalo finito.")
    return number


def _decode_json(stream):
    return json.load(stream, object_pairs_hook=_unique_pairs,
                     parse_constant=_reject_constant, parse_float=_parse_float)


def _integer(value, field, minimum=0, maximum=DEFAULT_MAX_BYTES):
    if type(value) not in (int, float) or not minimum <= value <= maximum \
            or type(value) is float and (not math.isfinite(value) or value % 1 != 0):
        raise ArchiveError(f"{field} deve ser inteiro entre {minimum} e {maximum}.")
    return int(value)


def _adler_digest(value, field):
    if not isinstance(value, dict) or value.get("algorithm") != "adler32" \
            or value.get("encoding") != "hex" \
            or not isinstance(value.get("value"), str) \
            or not HEX8.fullmatch(value["value"]):
        raise ArchiveError(f"{field}: checksum Adler-32 hexadecimal inválido.")
    return value["value"].lower()


def _part_path(base: Path, name: str):
    if not isinstance(name, str) or not name or len(name) > 2048:
        raise ArchiveError("Nome de parte inválido.")
    if "\\" in name or ":" in name or any(ord(c) < 32 or ord(c) == 127 for c in name):
        raise ArchiveError(f"Nome de parte não portátil: {name!r}")
    pieces = name.split("/")
    if any(piece in ("", ".", "..") for piece in pieces) or PurePosixPath(name).is_absolute():
        raise ArchiveError(f"Caminho de parte inválido: {name!r}")
    try:
        candidate = base.joinpath(*pieces).resolve(strict=True)
    except OSError as exc:
        raise ArchiveError(f"Parte ausente ou inacessível: {name}") from exc
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise ArchiveError(f"Parte aponta para fora da pasta do índice: {name}") from exc
    if not candidate.is_file():
        raise ArchiveError(f"A parte não é um arquivo: {name}")
    return candidate


def load_index(index_path: Path, max_bytes=DEFAULT_MAX_BYTES):
    index_path = index_path.resolve(strict=True)
    if index_path.stat().st_size > INDEX_LIMIT:
        raise ArchiveError("Índice excede 16 MiB.")
    with index_path.open("r", encoding="utf-8-sig") as stream:
        doc = _decode_json(stream)
    if not isinstance(doc, dict) or not isinstance(doc.get("format"), str) or doc["format"] not in INDEX_SOURCES \
            or type(doc.get("version")) not in (int, float) or doc["version"] != 1:
        raise ArchiveError("Use um índice GMS-ANIMATION-CHUNKED ou GMS-VFX-CHUNKED versão 1.")
    if doc.get("sourceFormat") != INDEX_SOURCES[doc["format"]] or type(doc.get("sourceVersion")) not in (int, float) \
            or doc["sourceVersion"] != 1:
        raise ArchiveError("A origem precisa corresponder ao formato do índice, versão 1.")
    if doc.get("serialization") != "json-concatenation" or doc.get("encoding") != "utf-8":
        raise ArchiveError("Serialização ou codificação do índice não suportada.")
    if doc.get("status") != "complete":
        raise ArchiveError("O índice está incompleto. Verifique se todas as partes foram gravadas.")
    total = _integer(doc.get("totalBytes"), "totalBytes", 1, max_bytes)
    count = _integer(doc.get("partCount"), "partCount", 1, 131072)
    part_limit = _integer(doc.get("partSizeLimit"), "partSizeLimit", 1, max_bytes)
    _adler_digest(doc.get("payloadDigest"), "payloadDigest")
    parts = doc.get("parts")
    if not isinstance(parts, list) or len(parts) != count:
        raise ArchiveError("partCount diverge da lista de partes.")
    names, paths, size_sum = set(), set(), 0
    resolved = []
    for position, part in enumerate(parts, 1):
        if not isinstance(part, dict):
            raise ArchiveError(f"Parte {position} não é um objeto.")
        if _integer(part.get("index"), "parts.index", 1, count) != position:
            raise ArchiveError("Partes fora de ordem, repetidas ou com lacunas.")
        size = _integer(part.get("bytes"), "parts.bytes", 1, part_limit)
        digest = _adler_digest(part.get("digest"), f"parts[{position}].digest")
        sha = part.get("sha256")
        if sha is not None and (not isinstance(sha, str) or not HEX64.fullmatch(sha)):
            raise ArchiveError(f"SHA-256 inválido na parte {position}.")
        name = part.get("file")
        path = _part_path(index_path.parent, name)
        # Case folding keeps archives unambiguous on common Windows workspaces.
        token = name.casefold()
        if token in names or path in paths or path == index_path:
            raise ArchiveError("Parte repetida ou apontando para o próprio índice.")
        names.add(token)
        paths.add(path)
        if path.stat().st_size != size:
            raise ArchiveError(f"Tamanho da parte diverge do índice: {name}")
        size_sum += size
        if size_sum > total:
            raise ArchiveError("A soma das partes excede totalBytes.")
        resolved.append((part, path, digest, sha.lower() if sha else None))
    if size_sum != total:
        raise ArchiveError("A soma das partes diverge de totalBytes.")
    return index_path, doc, resolved


def _values(value, field):
    # Empty Luau tables can be represented as [] even for a property map.
    if value == []:
        return ()
    if not isinstance(value, dict):
        raise ArchiveError(f"{field} deve ser um objeto JSON.")
    return value.values()


def _binary_attributes(value):
    count = 0
    for item in _values(value, "attributes"):
        if not isinstance(item, dict) or item.get("type") != "BinaryString":
            continue
        size = _integer(item.get("byteLength"), "BinaryString.byteLength", 0, 1024 * 1024)
        data = item.get("data")
        if item.get("encoding") != "base64" or not isinstance(data, str) or len(data) != 4 * ((size + 2) // 3):
            raise ArchiveError("Metadados de atributo BinaryString inválidos.")
        try:
            raw = base64.b64decode(data, validate=True)
        except (ValueError, binascii.Error) as exc:
            raise ArchiveError("Base64 de atributo BinaryString inválida.") from exc
        if len(raw) != size or base64.b64encode(raw).decode("ascii") != data:
            raise ArchiveError("Tamanho ou padding de atributo BinaryString inválido.")
        count += 1
    return count


def _validate_vfx(doc):
    """Validate stored structure only. Never fill in missing fields or fetch external references."""
    nodes, summary = doc.get("nodes"), doc.get("summary")
    if not isinstance(nodes, list) or not isinstance(summary, dict) \
            or _integer(summary.get("nodes"), "summary.nodes") != len(nodes):
        raise ArchiveError("Lista de nós VFX ausente ou divergente de summary.nodes.")
    parents = {}
    for node in nodes:
        key = node.get("key") if isinstance(node, dict) else None
        if not isinstance(key, str) or not key.strip() or key in parents:
            raise ArchiveError("Chave de nó VFX ausente, vazia ou duplicada.")
        if "parentKey" in node and not isinstance(node["parentKey"], str):
            raise ArchiveError("parentKey VFX inválida.")
        parents[key] = node.get("parentKey")

    def local_key(key, field):
        if not isinstance(key, str) or key not in parents:
            raise ArchiveError(f"{field} aponta para um nó VFX inexistente.")

    # Timelines can include several independent roots. Static bundles have one rootKey.
    timeline = doc.get("timeline", {})
    if not isinstance(timeline, dict):
        raise ArchiveError("Timeline VFX inválida.")
    if "rootKey" in doc or "timeline" not in doc:
        local_key(doc.get("rootKey"), "rootKey")
    visited = set()
    for key in parents:
        branch = set()
        while key is not None and key not in visited:
            local_key(key, "parentKey")
            if key in branch:
                raise ArchiveError("Ciclo na hierarquia de nós VFX.")
            branch.add(key)
            key = parents[key]
        visited.update(branch)

    counts = dict(nodes=len(nodes), localReferences=0, externalReferences=0, binaryAttributes=0)

    def reference(ref):
        if not isinstance(ref, dict) or not ref:
            raise ArchiveError("Referência VFX inválida.")
        if "key" in ref:
            local_key(ref["key"], "refs.key")
            counts["localReferences"] += 1
        else:
            if not (ref.get("blocked") is True or ref.get("requiresBinding") is True
                    or ref.get("external") is True or ref.get("path") or ref.get("name")):
                raise ArchiveError("Referência externa VFX sem identificação.")
            counts["externalReferences"] += 1

    for node in nodes:
        for ref in _values(node.get("refs", {}), "refs"):
            reference(ref)
        for field in ("attributes", "initialAttributes", "preparationInitialAttributes"):
            if field in node:
                counts["binaryAttributes"] += _binary_attributes(node[field])
    for phase in ("preparationEvents", "events"):
        events = timeline.get(phase, [])
        if events == {}:
            continue
        if not isinstance(events, list):
            raise ArchiveError("Eventos VFX inválidos.")
        for event in events:
            if not isinstance(event, dict):
                raise ArchiveError("Evento VFX inválido.")
            for field in ("key", "parentKey"):
                if field in event:
                    local_key(event[field], "timeline." + field)
            if "reference" in event:
                reference(event["reference"])
            if event.get("kind") == "attributes":
                counts["binaryAttributes"] += _binary_attributes(event.get("value"))
    return counts


def _validate_payload(path: Path, source_format):
    """Validate format and counts, not Roblox playback/permissions or full schema."""
    with path.open("r", encoding="utf-8") as stream:
        doc = _decode_json(stream)
    if not isinstance(doc, dict) or doc.get("format") != source_format \
            or type(doc.get("version")) not in (int, float) or doc["version"] != 1:
        raise ArchiveError(f"As partes não formam um {source_format} versão 1.")
    if source_format == "GMS-VFX-BUNDLE":
        return _validate_vfx(doc), doc.get("status")
    clip, expected = doc.get("clip"), doc.get("stats")
    if not isinstance(clip, dict) or clip.get("class") not in ("KeyframeSequence", "CurveAnimation"):
        raise ArchiveError("Raiz do clipe reconstruído inválida.")
    if not isinstance(expected, dict):
        raise ArchiveError("Contagens de origem (stats) ausentes.")
    counts = dict(nodes=0, poses=0, keyframes=0, curveKeys=0, markers=0)
    stack = [(clip, 0)]
    while stack:
        node, depth = stack.pop()
        if not isinstance(node, dict) or depth > 96:
            raise ArchiveError("Árvore de clipe inválida ou acima de 96 níveis.")
        counts["nodes"] += 1
        if counts["nodes"] > 200000:
            raise ArchiveError("Clipe acima do limite de 200.000 instâncias do codec.")
        cls = node.get("class")
        if not isinstance(cls, str) or not isinstance(node.get("name"), str):
            raise ArchiveError("Nó sem classe/nome válido.")
        if cls in ("Pose", "NumberPose"):
            counts["poses"] += 1
        elif cls == "Keyframe":
            counts["keyframes"] += 1
        elif cls in ("FloatCurve", "RotationCurve"):
            keys = node.get("keys")
            if not isinstance(keys, list):
                raise ArchiveError("Curva sem lista de chaves.")
            counts["curveKeys"] += len(keys)
        elif cls == "KeyframeMarker":
            counts["markers"] += 1
        elif cls == "MarkerCurve":
            markers = node.get("markers")
            if not isinstance(markers, list):
                raise ArchiveError("MarkerCurve sem lista de marcadores.")
            counts["markers"] += len(markers)
        children = node.get("children")
        if not isinstance(children, list):
            # Roblox can serialize an empty Luau table as an empty JSON object.
            if children != {}:
                raise ArchiveError("Nó sem lista de filhos.")
            children = []
        stack.extend((child, depth + 1) for child in reversed(children))
    for field, actual in counts.items():
        if _integer(expected.get(field), f"stats.{field}", 0, 500000) != actual:
            raise ArchiveError(f"stats.{field} diverge do conteúdo reconstruído.")
    return counts, None


def reassemble(index_path, output=None, *, overwrite=False, max_bytes=DEFAULT_MAX_BYTES):
    index_path, doc, parts = load_index(Path(index_path), max_bytes=max_bytes)
    if output is None:
        stem = index_path.name[:-5] if index_path.name.lower().endswith(".json") else index_path.name
        output = index_path.with_name(stem + ".reassembled.json")
    output = Path(output).resolve()
    if output == index_path or output in {entry[1] for entry in parts}:
        raise ArchiveError("A saída não pode substituir o índice nem uma parte do arquivo.")
    if output.exists() and not overwrite:
        raise ArchiveError("A saída já existe. Use outro nome ou --overwrite explicitamente.")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", dir=output.parent,
                                         prefix=".kitty-reassemble-", suffix=".tmp",
                                         delete=False) as stream:
            temporary = Path(stream.name)
            payload_adler, payload_sha, actual_total = 1, hashlib.sha256(), 0
            for part, path, expected_adler, expected_sha in parts:
                part_adler, part_sha, actual_size = 1, hashlib.sha256(), 0
                with path.open("rb") as source:
                    while True:
                        chunk = source.read(READ_SIZE)
                        if not chunk:
                            break
                        actual_size += len(chunk)
                        actual_total += len(chunk)
                        if actual_size > part["bytes"] or actual_total > doc["totalBytes"]:
                            raise ArchiveError("Uma parte mudou de tamanho durante a leitura.")
                        part_adler = zlib.adler32(chunk, part_adler)
                        payload_adler = zlib.adler32(chunk, payload_adler)
                        part_sha.update(chunk)
                        payload_sha.update(chunk)
                        stream.write(chunk)
                if actual_size != part["bytes"] or f"{part_adler & 0xffffffff:08x}" != expected_adler:
                    raise ArchiveError(f"Parte ausente, alterada ou corrompida: {part['file']}")
                if expected_sha and part_sha.hexdigest() != expected_sha:
                    raise ArchiveError(f"SHA-256 divergente: {part['file']}")
            if actual_total != doc["totalBytes"] \
                    or f"{payload_adler & 0xffffffff:08x}" != _adler_digest(doc["payloadDigest"], "payloadDigest"):
                raise ArchiveError("Checksum ou tamanho total do conteúdo diverge do índice.")
            stream.flush()
            os.fsync(stream.fileno())
        counts, payload_status = _validate_payload(temporary, doc["sourceFormat"])
        if overwrite:
            os.replace(temporary, output)
        else:
            # Exclusive creation prevents replacing a file created meanwhile.
            # A hard link publishes the already completed file atomically.
            try:
                os.link(temporary, output)
            except FileExistsError as exc:
                raise ArchiveError("A saída passou a existir; nenhum arquivo foi substituído.") from exc
            temporary.unlink()
        temporary = None
        result = {"output": str(output), "bytes": actual_total, "partCount": doc["partCount"],
                  "sha256": payload_sha.hexdigest(), "stats": counts,
                  "validation": "checksums_bytes_utf8_json_format_counts",
                  "robloxPlaybackTested": False}
        if doc["sourceFormat"] == "GMS-VFX-BUNDLE":
            result.update(sourceFormat=doc["sourceFormat"], indexStatus=doc["status"],
                          validation="checksums_bytes_utf8_json_vfx_graph_binary_attributes")
            if payload_status is not None:
                result["payloadStatus"] = payload_status
        return result
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Recompõe um índice Kitty chunked em JSON GMS v1, sem executar código.")
    parser.add_argument("index", type=Path, help="Índice .json GMS-ANIMATION-CHUNKED ou GMS-VFX-CHUNKED")
    parser.add_argument("--output", type=Path, help="JSON de saída; por padrão, acrescenta .reassembled.json")
    parser.add_argument("--overwrite", action="store_true", help="Permite substituir explicitamente o JSON de saída")
    parser.add_argument("--max-mib", type=int, default=512, help="Teto de tamanho reconstruído, em MiB (padrão:512)")
    args = parser.parse_args(argv)
    if not 1 <= args.max_mib <= 4096:
        parser.error("--max-mib precisa estar entre 1 e 4096.")
    try:
        result = reassemble(args.index, args.output, overwrite=args.overwrite,
                            max_bytes=args.max_mib * 1024 * 1024)
    except (ValueError, OSError, UnicodeError, RecursionError, OverflowError) as exc:
        print(f"Falha: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
