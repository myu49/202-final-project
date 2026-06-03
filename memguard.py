#!/usr/bin/env python3
"""
Agentic AI Memory Safety Defense Assistant.

This CLI analyzes a C/C++ source file, tries to confirm bugs with
AddressSanitizer, applies conservative source patches for common classroom
memory-safety examples, and writes a before/after defense report.
"""

from __future__ import annotations

import argparse
import dataclasses
import re
import shutil
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
REPORT_DIR = PROJECT_ROOT / "reports"
BUILD_DIR = PROJECT_ROOT / "build"


@dataclasses.dataclass
class Finding:
    kind: str
    line: int
    evidence: str
    why_dangerous: str
    course_connection: str
    patch_note: str


@dataclasses.dataclass
class RunResult:
    command: list[str]
    returncode: int
    output: str
    skipped: bool = False


def run_command(command: list[str], timeout: int = 8) -> RunResult:
    try:
        completed = subprocess.run(
            command,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=timeout,
            check=False,
        )
        return RunResult(command, completed.returncode, completed.stdout)
    except subprocess.TimeoutExpired as exc:
        return RunResult(command, 124, (exc.stdout or "") + "\nTimed out.")


def choose_compiler(source: Path) -> str | None:
    if source.suffix.lower() in {".cc", ".cpp", ".cxx"}:
        for name in ("clang++", "g++"):
            if shutil.which(name):
                return name
    for name in ("clang", "gcc"):
        if shutil.which(name):
            return name
    return None


def compile_with_asan(source: Path, output: Path) -> RunResult:
    compiler = choose_compiler(source)
    if compiler is None:
        return RunResult([], 127, "No clang/gcc compiler found on PATH.", skipped=True)

    command = [
        compiler,
        "-fsanitize=address",
        "-fno-omit-frame-pointer",
        "-g",
        "-O0",
        str(source),
        "-o",
        str(output),
    ]
    return run_command(command)


def run_binary(binary: Path) -> RunResult:
    if not binary.exists():
        return RunResult([str(binary)], 127, "Binary was not produced.", skipped=True)
    return run_command([str(binary)])


def line_number(source: str, pattern: str) -> int:
    for index, line in enumerate(source.splitlines(), start=1):
        if pattern in line:
            return index
    return 1


def line_number_regex(source: str, pattern: str) -> int:
    regex = re.compile(pattern)
    for index, line in enumerate(source.splitlines(), start=1):
        if regex.search(line):
            return index
    return 1


def analyze_source(source: str) -> list[Finding]:
    findings: list[Finding] = []

    char_arrays = {
        name: int(size)
        for name, size in re.findall(r"\bchar\s+(\w+)\s*\[\s*(\d+)\s*\]", source)
    }
    for match in re.finditer(r"\bstrcpy\s*\(\s*(\w+)\s*,\s*\"([^\"]*)\"\s*\)\s*;", source):
        destination, literal = match.groups()
        destination_size = char_arrays.get(destination)
        if destination_size is None or len(literal) + 1 <= destination_size:
            continue
        findings.append(
            Finding(
                kind="stack buffer overflow / unchecked string copy",
                line=line_number_regex(source, rf"\bstrcpy\s*\(\s*{destination}\s*,"),
                evidence=f'strcpy copies {len(literal) + 1} bytes into {destination}[{destination_size}].',
                why_dangerous="If the input is longer than the destination buffer, bytes overwrite adjacent stack memory and may corrupt control data.",
                course_connection="As mentioned in the lecture, buffer overflows are memory-corruption bugs that can corrupt values or hijack control flow.",
                patch_note="Replace strcpy with snprintf so the destination size is enforced.",
            )
        )

    if re.search(r"\bfree\s*\([^)]+\)\s*;", source) and re.search(
        r"\bprintf\s*\([^;]*\bmessage\b|message\s*\[", source, re.DOTALL
    ):
        findings.append(
            Finding(
                kind="heap use-after-free",
                line=line_number(source, "free("),
                evidence="The program frees heap memory and later reads the same pointer.",
                why_dangerous="After free, the allocator may reuse that memory for another object, so later reads or writes can corrupt unrelated state.",
                course_connection="As mentioned in the lecture, use-after-free is one of the dangerous software weaknesses connected to memory corruption.",
                patch_note="Use the data before free, then clear the pointer after releasing it.",
            )
        )

    array_decl = re.search(r"\bint\s+(\w+)\s*\[\s*(\d+)\s*\]", source)
    if array_decl:
        name, size_text = array_decl.groups()
        size = int(size_text)
        write_pattern = re.compile(rf"\b{name}\s*\[\s*(\d+)\s*\]\s*=")
        for line_index, line in enumerate(source.splitlines(), start=1):
            if re.search(rf"\bint\s+{name}\s*\[", line):
                continue
            match = write_pattern.search(line)
            if not match:
                continue
            index = int(match.group(1))
            if index >= size:
                findings.append(
                    Finding(
                        kind="out-of-bounds array write",
                        line=line_index,
                        evidence=f"{name}[{index}] writes past an array declared with {size} elements.",
                        why_dangerous="Out-of-bounds writes corrupt neighboring stack or heap data and can become exploitable memory corruption.",
                        course_connection="As mentioned in the lecture, out-of-bounds writes are among the most dangerous software weaknesses.",
                        patch_note="Change the write to an in-bounds index or add an index check.",
                    )
                )

    if re.search(r"\bmalloc\s*\(", source) and not re.search(r"if\s*\([^)]*==\s*NULL|if\s*\(!", source):
        findings.append(
            Finding(
                kind="missing allocation failure check",
                line=line_number(source, "malloc"),
                evidence="malloc return value is used without checking whether allocation succeeded.",
                why_dangerous="If allocation fails, dereferencing the pointer can crash the program or create denial-of-service behavior.",
                course_connection="As discussed in memory-safety defenses, safer C code validates memory operations before dereferencing pointers.",
                patch_note="Add a NULL check after malloc before using the pointer.",
            )
        )

    return findings


def patch_source(source: str) -> str:
    patched = source

    malloc_sizes = dict(re.findall(r"(\w+)\s*=\s*malloc\s*\(([^)]+)\)", patched))

    patched = re.sub(
        r"strcpy\s*\(\s*(\w+)\s*,\s*([^)]+)\s*\)\s*;",
        r'snprintf(\1, sizeof(\1), "%s", \2);',
        patched,
    )

    for pointer_name, allocation_size in malloc_sizes.items():
        patched = patched.replace(
            f'snprintf({pointer_name}, sizeof({pointer_name}), "%s",',
            f'snprintf({pointer_name}, {allocation_size}, "%s",',
        )

    patched = re.sub(
        r'free\s*\(\s*message\s*\)\s*;\s*printf\s*\(\s*"([^"]*)"\s*,\s*message\s*\)\s*;',
        r'printf("\1", message);\n    free(message);\n    message = NULL;',
        patched,
        flags=re.DOTALL,
    )

    array_decl = re.search(r"\bint\s+(\w+)\s*\[\s*(\d+)\s*\]", patched)
    if array_decl:
        name, size_text = array_decl.groups()
        size = int(size_text)
        fixed_lines = []
        for line in patched.splitlines():
            if re.search(rf"\bint\s+{name}\s*\[", line):
                fixed_lines.append(line)
                continue

            def fix_index(match: re.Match[str]) -> str:
                index = int(match.group(1))
                replacement = size - 1 if index >= size else index
                return f"{name}[{replacement}] ="

            fixed_lines.append(re.sub(rf"\b{name}\s*\[\s*(\d+)\s*\]\s*=", fix_index, line))
        patched = "\n".join(fixed_lines) + ("\n" if source.endswith("\n") else "")

    patched = re.sub(
        r"(\w+)\s*=\s*malloc\s*\(([^;]+)\);\n(\s*)(strcpy|snprintf|\*\w+|\w+\[)",
        r'\1 = malloc(\2);\n\3if (\1 == NULL) {\n\3    fprintf(stderr, "allocation failed\\n");\n\3    return 1;\n\3}\n\3\4',
        patched,
    )

    if "fprintf(stderr" in patched and "#include <stdio.h>" not in patched:
        patched = "#include <stdio.h>\n" + patched

    return patched


def summarize_asan(output: str) -> str:
    if "No clang/gcc compiler found" in output or "Build failed" in output:
        return "ASan verification was skipped because the source could not be built in this environment."
    if "ERROR: AddressSanitizer" not in output:
        return "AddressSanitizer did not report a memory error."
    for line in output.splitlines():
        if "ERROR: AddressSanitizer" in line:
            return line.strip()
    return "AddressSanitizer reported a memory error."


def format_result(result: RunResult) -> str:
    if result.skipped:
        return f"SKIPPED: {result.output}"
    command = " ".join(result.command)
    body = result.output.strip() or "(no output)"
    return f"$ {command}\nexit code: {result.returncode}\n{body}"


def write_report(
    source: Path,
    patched_source: Path,
    findings: list[Finding],
    compile_before: RunResult,
    run_before: RunResult,
    compile_after: RunResult,
    run_after: RunResult,
    report_path: Path,
) -> None:
    lines = [
        "# Agentic AI Memory Safety Defense Report",
        "",
        f"Input source: `{source}`",
        f"Patched source: `{patched_source}`",
        "",
        "## Executive Summary",
        "",
    ]

    if findings:
        lines.append(f"The defense pipeline found {len(findings)} likely memory-safety issue(s).")
    else:
        lines.append("The defense pipeline did not find a known vulnerable pattern.")

    lines.extend(
        [
            f"Before verification: {summarize_asan(run_before.output)}",
            f"After verification: {summarize_asan(run_after.output)}",
            "",
            "## Findings",
            "",
        ]
    )

    if not findings:
        lines.append("- No findings.")
    for index, finding in enumerate(findings, start=1):
        lines.extend(
            [
                f"### Finding {index}: {finding.kind}",
                "",
                f"- Source line: {finding.line}",
                f"- Evidence: {finding.evidence}",
                f"- Why dangerous: {finding.why_dangerous}",
                f"- Course connection: {finding.course_connection}",
                f"- Patch strategy: {finding.patch_note}",
                "",
            ]
        )

    lines.extend(
        [
            "## Before: ASan Build And Run",
            "",
            "```text",
            format_result(compile_before),
            "",
            format_result(run_before),
            "```",
            "",
            "## After: Patched Build And Run",
            "",
            "```text",
            format_result(compile_after),
            "",
            format_result(run_after),
            "```",
            "",
            "## Architecture",
            "",
            "```text",
            "C/C++ source",
            "    |",
            "    v",
            "Static pattern scanner + AddressSanitizer runner",
            "    |",
            "    v",
            "Finding classifier -> explanation generator -> patch generator",
            "    |",
            "    v",
            "Patched source + ASan re-run + before/after report",
            "```",
            "",
        ]
    )

    report_path.write_text("\n".join(lines), encoding="utf-8")


def defend(source: Path) -> Path:
    source = source.resolve()
    if not source.exists():
        raise FileNotFoundError(source)

    REPORT_DIR.mkdir(exist_ok=True)
    BUILD_DIR.mkdir(exist_ok=True)

    source_text = source.read_text(encoding="utf-8")
    findings = analyze_source(source_text)
    patched_text = patch_source(source_text)

    patched_source = REPORT_DIR / f"{source.stem}_patched{source.suffix}"
    report_path = REPORT_DIR / f"{source.stem}_defense_report.md"
    patched_source.write_text(patched_text, encoding="utf-8")

    before_binary = BUILD_DIR / f"{source.stem}_asan.exe"
    after_binary = BUILD_DIR / f"{source.stem}_patched_asan.exe"

    compile_before = compile_with_asan(source, before_binary)
    run_before = run_binary(before_binary) if compile_before.returncode == 0 else RunResult([], 1, "Build failed.", skipped=True)

    compile_after = compile_with_asan(patched_source, after_binary)
    run_after = run_binary(after_binary) if compile_after.returncode == 0 else RunResult([], 1, "Build failed.", skipped=True)

    write_report(
        source,
        patched_source,
        findings,
        compile_before,
        run_before,
        compile_after,
        run_after,
        report_path,
    )
    return report_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Memory safety defense assistant for C/C++ files.")
    parser.add_argument("source", type=Path, help="C/C++ source file to analyze and patch")
    args = parser.parse_args(argv)

    try:
        report_path = defend(args.source)
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"Defense report written to: {report_path}")
    print(f"Patched source written to: {REPORT_DIR / (args.source.stem + '_patched' + args.source.suffix)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
