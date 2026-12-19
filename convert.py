"""Turn a subject's material into Markdown so the AI (and you) can read it.

    python convert.py PHY

Reads every file in subjects/PHY/material/originals/ (PDF, PowerPoint, Word, Excel, HTML, EPUB, text...)
and writes subjects/PHY/material/md/<name>.md with MarkItDown. Files already converted are skipped unless the
original is newer. Afterwards the AI cleans each .md (see prompts/convert.md).
Needs MarkItDown only for non-text files:  pip install "markitdown[all]"   (.md and .txt are copied as they are)
"""
import shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXT = {'.md', '.txt'}
LITTLE_TEXT = 200   # fewer characters than this: probably a scan or photo


def main():
    if len(sys.argv) != 2:
        sys.exit('Usage: python convert.py <SUBJECT CODE>   e.g.  python convert.py PHY')
    sdir = HERE / 'subjects' / sys.argv[1]
    src, dst = sdir / 'material' / 'originals', sdir / 'material' / 'md'
    if not src.is_dir():
        sys.exit(f'{src} does not exist. Put the course files there first.')
    dst.mkdir(parents=True, exist_ok=True)
    md = None   # MarkItDown is loaded on the first file that needs it, so text-only courses work without it
    done, skipped, failed, thin = [], [], [], []
    for f in sorted(p for p in src.rglob('*') if p.is_file() and not p.name.startswith('.')):
        rel = f.relative_to(src)
        out = dst / rel.with_suffix('.md')
        if out.exists() and out.stat().st_mtime >= f.stat().st_mtime:
            skipped.append(rel)
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            if f.suffix.lower() in TEXT:
                shutil.copyfile(f, out)
            else:
                if md is None:
                    try:
                        from markitdown import MarkItDown
                    except ImportError:
                        failed.append((rel, 'MarkItDown is not installed. Run:  pip install "markitdown[all]"   then run this again.'))
                        continue
                    md = MarkItDown()
                out.write_text(md.convert(str(f)).text_content, encoding='utf-8')
            done.append(rel)
            if len(out.read_text(encoding='utf-8').strip()) < LITTLE_TEXT:
                thin.append(rel)
        except Exception as e:
            failed.append((rel, e))
    print(f'Converted {len(done)}, already up to date {len(skipped)}, failed {len(failed)}.')
    for rel, e in failed:
        print(f'  FAILED {rel}: {e}')
    for rel in thin:
        print(f'  NEEDS THE AI TO READ IT (almost no text, probably scanned): {rel}')
    print(f'Markdown is in {dst.relative_to(HERE)}. Next: the AI cleans each new .md (prompts/convert.md, step 4).')


if __name__ == '__main__':
    main()
