#!/usr/bin/env python3
"""Build all LaTeX papers in the repo by calling latexmk in a subprocess.

A "paper" is any .tex file that contains both \\documentclass and
\\begin{document}, so included fragments (e.g. changes sections) are skipped.
Each paper is built with its own directory as the working directory, so
relative \\input, \\includegraphics and .bib paths resolve as they do when
you build by hand.

Examples:
    tools/build_papers.py                    # build everything (pdflatex)
    tools/build_papers.py --list             # show what would be built
    tools/build_papers.py -k Derivation      # only paths containing "Derivation"
    tools/build_papers.py --engine xelatex -j 4
    tools/build_papers.py --outdir build     # PDFs/aux go to build/<relative dir>/
    tools/build_papers.py --clean            # remove build products
    tools/build_papers.py --single           # also assemble everything into one book PDF
"""
import argparse
import copy
import concurrent.futures as cf
import fnmatch
import re
import shutil
import subprocess
import sys
import time
import tomllib
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "build", "node_modules"}
DOCCLASS = re.compile(r"^[^%\n]*\\documentclass", re.M)
USES_BIBFILE = re.compile(r"^[^%\n]*\\bibliography\{", re.M)
BEGINDOC = re.compile(r"^[^%\n]*\\begin\{document\}", re.M)

# Glob patterns (matched against the path relative to the repo root, or the bare
# file name) for .tex files that are not standalone papers.
DEFAULT_EXCLUDES = ["*/changes.tex", "*/refereeResponse.tex", "*/pictures/*", "tools/*"]

MISSING = re.compile(r"File `([^']+)' not found")

ENGINE_FLAGS = {
    "pdflatex": ["-pdf"],
    "xelatex": ["-xelatex"],
    "lualatex": ["-lualatex"],
}


@dataclass
class Result:
    tex: Path
    ok: bool
    seconds: float
    log: str


def is_excluded(rel: Path, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel.as_posix(), pat) for pat in patterns)


def find_papers(root: Path, keyword: str | None = None,
                excludes: list[str] = ()) -> list[Path]:
    """Return every top-level (compilable) .tex file under root."""
    papers = []
    for tex in sorted(root.rglob("*.tex")):
        if any(part in SKIP_DIRS for part in tex.relative_to(root).parts):
            continue
        if is_excluded(tex.relative_to(root), list(excludes)):
            continue
        try:
            text = tex.read_text(errors="replace")
        except OSError:
            continue
        if DOCCLASS.search(text) and BEGINDOC.search(text):
            if keyword is None or keyword.lower() in str(tex.relative_to(root)).lower():
                papers.append(tex)
    return papers


def latexmk_cmd(tex: Path, args, root: Path) -> list[str]:
    cmd = ["latexmk", *ENGINE_FLAGS[args.engine]]
    if args.clean:
        cmd += ["-C" if args.clean == "all" else "-c"]
    else:
        cmd += [
            "-interaction=nonstopmode",
            "-file-line-error",
            "-halt-on-error",
        ]
        if args.force:
            cmd.append("-g")
    # Papers with an inline thebibliography have no .bib file, but some classes
    # (revtex) still write \\bibdata to the .aux, which makes latexmk run bibtex
    # and fail. Only let latexmk use bibtex when the paper asks for a .bib file.
    if not USES_BIBFILE.search(tex.read_text(errors="replace")):
        cmd.append("-bibtex-")
    if args.outdir:
        out = Path(args.outdir).resolve() / tex.parent.relative_to(root)
        out.mkdir(parents=True, exist_ok=True)
        cmd.append(f"-outdir={out}")
    cmd.append(tex.name)
    return cmd


def build_one(tex: Path, args, root: Path) -> Result:
    cmd = latexmk_cmd(tex, args, root)
    start = time.monotonic()
    try:
        proc = subprocess.run(
            cmd,
            cwd=tex.parent,
            stdin=subprocess.DEVNULL,  # never let TeX wait on a prompt
            capture_output=True,
            text=True,
            errors="replace",
            timeout=args.timeout,
        )
        ok, log = proc.returncode == 0, proc.stdout + proc.stderr
    except subprocess.TimeoutExpired as e:
        ok, log = False, f"TIMEOUT after {args.timeout}s\n{e.stdout or ''}"
    return Result(tex, ok, time.monotonic() - start, log)


def tail(text: str, n: int = 25) -> str:
    return "\n".join(text.rstrip().splitlines()[-n:])


# --------------------------------------------------------------------------
# Single-volume book (--single)
# --------------------------------------------------------------------------
TOOLS_DIR = Path(__file__).resolve().parent
BOOK_TEMPLATE = TOOLS_DIR / "book" / "book_template.tex"
BOOK_CHAPTERS = TOOLS_DIR / "book" / "chapters.toml"
BOOK_NAME = "physics_book"
TITLE_RE = re.compile(r"^[^%\n]*\\title\{([^}\n]*)\}", re.M)


def pdf_path(tex: Path, args, root: Path) -> Path:
    base = (Path(args.outdir).resolve() / tex.parent.relative_to(root)
            if args.outdir else tex.parent)
    return base / (tex.stem + ".pdf")


def last_revised(tex: Path, root: Path) -> str:
    """Date (YYYY-MM-DD) of the last git commit touching the file, or ''."""
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%as", "--", str(tex.relative_to(root))],
            cwd=root, capture_output=True, text=True, timeout=30)
        return out.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def guess_title(tex: Path) -> str:
    m = TITLE_RE.search(tex.read_text(errors="replace"))
    if m and m.group(1).strip():
        return m.group(1).strip()
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", tex.stem).strip().capitalize()


def plan_chapters(papers: list[Path], root: Path, meta: dict) -> list[dict]:
    """Order the papers per chapters.toml; unlisted ones are appended at the end."""
    by_rel = {p.relative_to(root).as_posix(): p for p in papers}
    chapters, used = [], set()
    for ch in meta.get("chapter", []):
        tex = by_rel.get(ch["path"])
        if tex is None:
            # Silently skip chapters deselected by -k/-x; only a path that does
            # not exist at all is worth a warning.
            if not (root / ch["path"]).exists():
                print(f"warning: {ch['path']} is listed in chapters.toml but does "
                      f"not exist; skipping it", file=sys.stderr)
            continue
        used.add(ch["path"])
        chapters.append({**ch, "tex": tex})
    extra = [rel for rel in by_rel if rel not in used]
    for i, rel in enumerate(sorted(extra)):
        tex = by_rel[rel]
        print(f"note: {rel} is not in chapters.toml; adding it as an extra chapter",
              file=sys.stderr)
        ch = {"path": rel, "title": guess_title(tex), "tex": tex}
        if i == 0:
            ch["part"] = "Additional Papers"
        chapters.append(ch)
    return chapters


def render_chapters(chapters: list[dict], args, root: Path) -> str:
    out = []
    appendix_started = False
    for ch in chapters:
        if ch.get("appendix") and not appendix_started:
            out.append("\\appendix\n")
            appendix_started = True
        if ch.get("part"):
            out.append(f"\\part{{{ch['part']}}}\n")
        tex = ch["tex"]
        pdf = pdf_path(tex, args, root)
        out.append(f"\\chapter{{{ch['title']}}}")
        out.append(f"\\chaptermeta{{{ch.get('authors', '')}}}"
                   f"{{{tex.relative_to(root).as_posix()}}}"
                   f"{{{last_revised(tex, root)}}}")
        if ch.get("intro"):
            out.append(ch["intro"].strip())
        opts = "[landscape]" if ch.get("landscape") else ""
        out.append(f"\\includepaper{opts}{{{pdf.as_posix()}}}\n")
    return "\n".join(out)


def build_book(papers: list[Path], results: dict, args, root: Path) -> int:
    """Assemble the already-built papers into one book PDF."""
    bad = [p for p in papers if not results[p].ok]
    if bad:
        print("\nNot building the book: these papers failed to build:", file=sys.stderr)
        for p in bad:
            print(f"  {p.relative_to(root)}", file=sys.stderr)
        return 1

    meta = tomllib.loads(BOOK_CHAPTERS.read_text()) if BOOK_CHAPTERS.exists() else {}
    chapters = plan_chapters(papers, root, meta)

    book_dir = Path(args.book_dir).resolve()
    book_dir.mkdir(parents=True, exist_ok=True)
    src = BOOK_TEMPLATE.read_text()
    fills = {
        "%%TITLE%%": meta.get("title", "Collected Papers"),
        "%%SUBTITLE%%": meta.get("subtitle", ""),
        "%%AUTHOR%%": meta.get("author", ""),
        "%%DATE%%": "\\today",
        "%%PREFACE%%": meta.get("preface", "").strip(),
        "%%CHAPTERS%%": render_chapters(chapters, args, root),
    }
    for key, value in fills.items():
        src = src.replace(key, value)
    book_tex = book_dir / f"{BOOK_NAME}.tex"
    book_tex.write_text(src)

    bargs = copy.copy(args)
    bargs.outdir, bargs.force, bargs.clean = None, False, None
    print(f"\nAssembling {len(chapters)} chapters into {book_tex}")
    r = build_one(book_tex, bargs, root=book_dir)
    if not r.ok:
        print(f"[FAIL] book\n{tail(r.log, 40)}")
        return 1
    print(f"[ok  ] book: {book_dir / (BOOK_NAME + '.pdf')}  ({r.seconds:.1f}s)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=REPO_ROOT, help="repo root (default: this repo)")
    ap.add_argument("-k", "--keyword", help="only build papers whose relative path contains this text")
    ap.add_argument("-x", "--exclude", action="append", default=[], metavar="GLOB",
                    help="extra glob to skip, e.g. 'Notes/*' (repeatable)")
    ap.add_argument("--no-default-excludes", action="store_true",
                    help=f"also build files normally skipped: {', '.join(DEFAULT_EXCLUDES)}")
    ap.add_argument("--engine", choices=ENGINE_FLAGS, default="pdflatex")
    ap.add_argument("-j", "--jobs", type=int, default=1, help="papers to build in parallel")
    ap.add_argument("--outdir", help="put build output in OUTDIR/<paper's relative dir>")
    ap.add_argument("--force", action="store_true", help="rebuild even if up to date (latexmk -g)")
    ap.add_argument("--clean", nargs="?", const="aux", choices=["aux", "all"],
                    help="clean instead of build: 'aux' keeps PDFs (-c), 'all' removes them too (-C)")
    ap.add_argument("--timeout", type=int, default=600, help="seconds per paper (default 600)")
    ap.add_argument("--single", action="store_true",
                    help="after building, assemble all papers into one book PDF "
                         "(chapter order and linking text: tools/book/chapters.toml)")
    ap.add_argument("--book-dir", default=str(REPO_ROOT / "build" / "book"),
                    help="where --single writes the book (default: build/book)")
    ap.add_argument("--list", action="store_true", help="list papers and exit")
    ap.add_argument("-v", "--verbose", action="store_true", help="print the full log of every paper")
    args = ap.parse_args()

    root = args.root.resolve()
    excludes = args.exclude + ([] if args.no_default_excludes else DEFAULT_EXCLUDES)
    papers = find_papers(root, args.keyword, excludes)
    if not papers:
        print("No LaTeX papers found.", file=sys.stderr)
        return 1

    if args.single and args.clean:
        ap.error("--single and --clean cannot be combined")

    if args.list:
        for p in papers:
            print(p.relative_to(root))
        return 0

    if shutil.which("latexmk") is None:
        print("error: latexmk not found on PATH (install TeX Live / MiKTeX).", file=sys.stderr)
        return 127

    verb = "Cleaning" if args.clean else "Building"
    print(f"{verb} {len(papers)} paper(s) with {args.engine}, {args.jobs} job(s)\n")

    results: list[Result] = []
    with cf.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {pool.submit(build_one, p, args, root): p for p in papers}
        for fut in cf.as_completed(futures):
            r = fut.result()
            results.append(r)
            status = "ok  " if r.ok else "FAIL"
            print(f"[{status}] {r.tex.relative_to(root)}  ({r.seconds:.1f}s)", flush=True)
            if args.verbose and r.log:
                print(r.log)

    failed = sorted((r for r in results if not r.ok), key=lambda r: r.tex)
    print(f"\n{len(results) - len(failed)} succeeded, {len(failed)} failed")
    missing: dict[str, list[Path]] = {}
    for r in failed:
        # latexmk's own output may not repeat the error on a re-run, so also
        # read the .log that TeX wrote for this paper.
        outbase = (Path(args.outdir).resolve() / r.tex.parent.relative_to(root)
                   if args.outdir else r.tex.parent)
        texlog = outbase / (r.tex.stem + ".log")
        extra = texlog.read_text(errors="replace") if texlog.exists() else ""
        for name in set(MISSING.findall(r.log + extra)):
            missing.setdefault(name, []).append(r.tex)
    if missing:
        print("\nMissing TeX files (install the matching TeX Live packages):")
        for name, users in sorted(missing.items()):
            print(f"  {name}  <- {len(users)} paper(s)")
    for r in failed:
        print(f"\n--- {r.tex.relative_to(root)} (last lines) ---\n{tail(r.log)}")
    if args.single:
        return build_book(papers, {r.tex: r for r in results}, args, root) or (1 if failed else 0)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
