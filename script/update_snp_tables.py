#!/usr/bin/env python3
"""
Add a new DEST release to docs/data-files/SNP-tables.md, with MD5 hashes and sizes.

Lives in script/, which _config.yml excludes from the Jekyll build, so it is not published.

Two steps, because the data files are on Rivanna and the repo may not be:

  1. On Rivanna, hash the release files where the website serves them (/vcf/ is
     /project/berglandlab/DEST/vcf, /gds/ is /project/berglandlab/DEST/gds; reads every byte):

       python3 script/update_snp_tables.py md5 \
           /project/berglandlab/DEST/gds/dest.mel.all.PoolSNP.001.50.11Dec2026.ann.gds \
           /project/berglandlab/DEST/vcf/dest.mel.all.PoolSNP.001.50.11Dec2026.ann.vcf.gz \
           /project/berglandlab/DEST/vcf/dest.mel.all.PoolSNP.001.50.11Dec2026.ann.vcf.gz.tbi \
           /project/berglandlab/DEST/gds/dest.mel.PoolSeq.SNAPE.001.50.11Dec2026.norep.eff.strict.gds \
           /project/berglandlab/DEST/vcf/dest.mel.PoolSeq.SNAPE.001.50.11Dec2026.norep.eff.strict.vcf.gz \
           /project/berglandlab/DEST/vcf/dest.mel.PoolSeq.SNAPE.001.50.11Dec2026.norep.eff.strict.vcf.gz.tbi \
           /project/berglandlab/DEST/gds/dest.sim.all.SNAPE.001.50.20Nov2025.norep.eff.gds \
           /project/berglandlab/DEST/vcf/dest.sim.all.SNAPE.001.50.20Nov2025_sim.norep.eff.vcf.gz \
           /project/berglandlab/DEST/vcf/dest.sim.all.SNAPE.001.50.20Nov2025_sim.norep.eff.vcf.gz.tbi \
           > script/releases/11Dec2026.md5.tsv

     D. melanogaster files are named dest.mel.*; earlier releases were plain dest.* (e.g.
     dest.all.PoolSNP.001.50.24Aug2024.ann.gds), and those rows are still treated as the
     same files, so they lose their "current version" tag. D. simulans files (dest.sim.*)
     keep their own date (20Nov2025, or 20Nov2025_sim in the VCF names); the page's
     "current version" line follows the D. melanogaster files.

  2. In the repo, update the page (and assets/gds.txt, assets/vcf.txt):

       python3 script/update_snp_tables.py update script/releases/11Dec2026.md5.tsv --dry-run   # show the diff
       python3 script/update_snp_tables.py update script/releases/11Dec2026.md5.tsv

     Optional: --check-urls sends a HEAD request for each new download link, to confirm
     the files are actually being served at berglandlab.pods.uvarc.io/{gds,vcf}/.

What `update` does:
  * "The current version is X." -> the new version
  * old rows described "DEST_V2 - current version <old>" become "DEST_V2 - <old>"
  * new rows go at the top of the gds / vcf tables (a row for a file already listed is
    replaced, so rerunning is safe)
  * assets/gds.txt and assets/vcf.txt are rewritten from the download links in each table
Descriptions for the new files come from describe() below; edit there for future releases.

Renamed samples (SYNC/BAM/BED page, docs/data-files/syncbambed.md, and pipeline-output.md):

  1. On Rivanna, hash the renamed samples' files (BAMs were reheadered, so their MD5s change):

       python3 script/update_snp_tables.py md5 \
           /project/berglandlab/DEST/dest_mapped/DESTv1/UA_Cri_Yal_*/*{.bed.gz,.masked.sync.gz,.masked.sync.gz.tbi,.mel.bam} \
           > script/releases/11Dec2026.samples.md5.tsv

  2. In the repo:

       python3 script/update_snp_tables.py rename ~/misc/1000G/renameDEST_RU_UA/sampleKey.csv \
           --md5 script/releases/11Dec2026.samples.md5.tsv --dry-run

What `rename` does:
  * swaps old -> new sample IDs (key: old,new; no header) in every text file under
    _includes/ (the per-sample tables), assets/ (link lists, MD5 lists, source CSVs),
    docs/, and samps.csv -- only files that mention an old ID are touched
  * for every renamed file listed in the --md5 manifest, replaces its MD5 wherever it
    appears: table rows, "url,md5" CSV lines, and url/md5 alternating .txt lists
  * warns about renamed files that have an MD5 on the site but are not in the manifest
"""

import argparse
import difflib
import hashlib
import os
import re
import sys
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(REPO, "docs", "data-files", "SNP-tables.md")
ASSETS = os.path.join(REPO, "assets")
BASE_URL = "https://berglandlab.pods.uvarc.io"


# ---------------------------------------------------------------- helpers

def md5sum(path, chunk=8 * 1024 * 1024):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def human(nbytes):
    """Size like `ls -lh` / the existing table: 11G, 3.5G, 870M."""
    size = float(nbytes)
    for unit in ["B", "K", "M", "G", "T"]:
        if size < 1024 or unit == "T":
            if unit == "B":
                return "%d%s" % (size, unit)
            return ("%.1f%s" % (size, unit)) if size < 10 else ("%d%s" % (round(size), unit))
        size /= 1024.0


def section_of(name):
    if name.endswith(".gds"):
        return "gds"
    if name.endswith(".vcf.gz") or name.endswith(".vcf.gz.tbi"):
        return "vcf"
    sys.exit("don't know which table %s belongs in (expected .gds, .vcf.gz or .vcf.gz.tbi)" % name)


VERSION_RE = re.compile(r"\.(\d{1,2}[A-Z][a-z]+\d{4})(_[A-Za-z0-9]+)?\.")   # .11Dec2026.  or  .20Nov2025_sim.


def version_of(name):
    m = VERSION_RE.search(name)
    if not m:
        sys.exit("no version date (e.g. 11Dec2026) in file name %s" % name)
    return m.group(1)


def series_of(name):
    """File name with its version token blanked: rows of the same file across releases share it.
    The species tag added in 11Dec2026 (dest.mel.*) is dropped, so dest.mel.all.PoolSNP...
    matches the earlier dest.all.PoolSNP... rows."""
    if name.startswith("dest.mel."):
        name = "dest." + name[len("dest.mel."):]
    return VERSION_RE.sub(".{V}.", name, count=1)


def is_sim(name):
    return name.startswith("dest.sim.")


def describe(name, version):
    """Description column for a new file."""
    if is_sim(name):
        what = "D. simulans DEST SNAPE (PoolSeq samples, no replicates; Dsim3.1 coordinates)"
    elif ".SNAPE." in name:
        what = "DEST_V2 SNAPE (PoolSeq samples, no replicates; snpEff EFF annotation)"
    else:
        what = "DEST_V2"
    suffix = " !" if name.endswith(".gds") and ".PoolSNP." in name else ""
    return "%s - current version %s%s" % (what, version, suffix)


def demote(line):
    """'... - current version X !' in a table row's description cell -> '... - X'."""
    cells = line.split("|")
    if len(cells) > 4:
        new = re.sub(r"\s*-?\s*current version (\S+?)\s*!?\s*$", r" - \1", cells[3].rstrip())
        if new != cells[3].rstrip():
            cells[3] = " %s " % new.strip()
    return "|".join(cells)


def row(name, section, desc, md5, size):
    link = "[Download](%s/%s/%s){: .btn .btn-primary }" % (BASE_URL, section, name)
    return "| %s | %s | %s | %s | %s |" % (name, link, desc, md5, size)


# ---------------------------------------------------------------- md5 step

def cmd_md5(args):
    print("# name\tmd5\tbytes")
    for path in args.files:
        if not os.path.isfile(path):
            sys.exit("not a file: %s" % path)
        print("hashing %s" % path, file=sys.stderr)
        print("%s\t%s\t%d" % (os.path.basename(path), md5sum(path), os.path.getsize(path)))
        sys.stdout.flush()


def read_text(path):
    """Read without touching line endings or odd bytes, so unchanged lines stay byte-identical."""
    with open(path, encoding="utf-8", errors="surrogateescape", newline="") as fh:
        return fh.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8", errors="surrogateescape", newline="") as fh:
        fh.write(text)


def write_changes(changes, dry_run):
    """changes: [(path, old_text, new_text)]. Prints a unified diff; writes unless dry_run."""
    changed = 0
    for path, old, new in changes:
        if old == new:
            continue
        changed += 1
        rel = os.path.relpath(path, REPO)
        sys.stdout.writelines(difflib.unified_diff(old.splitlines(True), new.splitlines(True), "a/" + rel, "b/" + rel))
        if not dry_run:
            write_text(path, new)
    print("", file=sys.stderr)
    return changed


# ---------------------------------------------------------------- update step

def read_manifest(path):
    entries = []
    with open(path) as fh:
        for line in fh:
            line = line.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            name, md5, nbytes = line.split("\t")
            if not re.fullmatch(r"[0-9a-f]{32}", md5):
                sys.exit("bad md5 for %s: %s" % (name, md5))
            entries.append((name, md5, int(nbytes)))
    if not entries:
        sys.exit("no entries in %s" % path)
    return entries


def table_bounds(lines, section):
    """(index of the |:--- separator line, index one past the last table row) for a section."""
    try:
        head = next(i for i, l in enumerate(lines) if l.strip().lower() == "### %s files" % section)
    except StopIteration:
        sys.exit("no '### %s Files' heading in %s" % (section, PAGE))
    sep = next(i for i in range(head, len(lines)) if lines[i].startswith("|:"))
    end = sep + 1
    while end < len(lines) and lines[end].startswith("|"):
        end += 1
    return sep, end


def cmd_update(args):
    entries = read_manifest(args.manifest)
    # the page's "current version" is the D. melanogaster release; D. simulans files carry their own date
    versions = {version_of(n) for n, _, _ in entries if not is_sim(n)}
    if len(versions) > 1:
        sys.exit("manifest mixes D. melanogaster versions: %s" % ", ".join(sorted(versions)))

    original = read_text(PAGE)
    lines = original.split("\n")

    # previous current version, from "The current version is X."
    cur = [i for i, l in enumerate(lines) if re.match(r"The current version is \S+\.", l)]
    if not cur:
        sys.exit("no 'The current version is X.' line in %s" % PAGE)
    old_version = re.match(r"The current version is (\S+)\.", lines[cur[0]]).group(1)
    new_version = versions.pop() if versions else old_version
    lines[cur[0]] = "The current version is %s." % new_version

    # older rows of the same files (same name apart from the date) -> no longer "current version"
    new_names = {n for n, _, _ in entries}
    new_series = {series_of(n) for n in new_names}
    for i, l in enumerate(lines):
        if l.startswith("|") and len(l.split("|")) > 2:
            name = l.split("|")[1].strip()
            if name not in new_names and VERSION_RE.search(name) and series_of(name) in new_series:
                lines[i] = demote(l)

    # new rows, at the top of each table (replacing any row for the same file):
    # Dmel PoolSNP, then Dmel SNAPE, then D. simulans
    entries.sort(key=lambda e: (is_sim(e[0]), ".PoolSNP." not in e[0], e[0]))
    for section in ["vcf", "gds"]:
        new_rows = [row(n, section, describe(n, version_of(n)), m, human(b))
                    for n, m, b in entries if section_of(n) == section]
        if not new_rows:
            continue
        names = {n for n, _, _ in entries if section_of(n) == section}
        sep, end = table_bounds(lines, section)
        kept = [l for l in lines[sep + 1:end] if l.split("|")[1].strip() not in names]
        lines[sep + 1:end] = new_rows + kept

    # note how the hashes are made now
    lines = [l.replace("<!-- MD5 hashes copied and pasted manually from MD5_bcf.txt, MD5_gds.txt, and MD5_vcf.txt -->",
                       "<!-- New releases: hashes, sizes and rows added by script/update_snp_tables.py -->")
             for l in lines]

    updated = "\n".join(lines)

    # assets/{gds,vcf}.txt = every download link in that table, in table order
    link_files = {}
    for section in ["gds", "vcf"]:
        sep, end = table_bounds(lines, section)
        urls = re.findall(r"\]\((%s/%s/[^)\s]+)\)" % (re.escape(BASE_URL), section), "\n".join(lines[sep + 1:end]))
        link_files[os.path.join(ASSETS, "%s.txt" % section)] = "\n".join(urls) + "\n"

    changes = [(PAGE, original, updated)] + \
        [(p, read_text(p) if os.path.exists(p) else "", t) for p, t in link_files.items()]
    changed = write_changes(changes, args.dry_run)
    print("%s %d file(s); version %s -> %s" % ("would change" if args.dry_run else "changed",
                                               changed, old_version, new_version), file=sys.stderr)

    if args.check_urls:
        bad = 0
        for n, _, _ in entries:
            url = "%s/%s/%s" % (BASE_URL, section_of(n), n)
            try:
                req = urllib.request.Request(url, method="HEAD")
                status = urllib.request.urlopen(req, timeout=30).status
            except Exception as e:  # noqa: BLE001 - report any failure
                status = getattr(e, "code", e)
            ok = status == 200
            bad += not ok
            print("%s  %s  %s" % ("ok " if ok else "BAD", status, url), file=sys.stderr)
        if bad:
            sys.exit("%d download link(s) not being served yet" % bad)


# ---------------------------------------------------------------- rename step

HEX32 = re.compile(r"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])")


def rename_targets():
    """Text files that can hold per-sample names: tables, link lists, MD5 lists, metadata."""
    paths = [os.path.join(REPO, "samps.csv")]
    inc = os.path.join(REPO, "_includes")
    paths += [os.path.join(inc, f) for f in sorted(os.listdir(inc)) if f.endswith(".html")]
    for top, exts in [("assets", (".txt", ".csv")), ("docs", (".md",))]:
        for root, _, files in os.walk(os.path.join(REPO, top)):
            paths += [os.path.join(root, f) for f in sorted(files) if f.endswith(exts)]
    return [p for p in paths if os.path.isfile(p)]


def line_key(line):
    """The file name a line is about: first cell of a table row, or the basename of a leading URL."""
    if line.startswith("|"):
        cells = line.split("|")
        return cells[1].strip() if len(cells) > 2 else None
    m = re.match(r"\.?(https?://[^\s,]+)", line)
    return m.group(1).rstrip("/").rsplit("/", 1)[-1] if m else None


def cmd_rename(args):
    key = []
    with open(args.key, encoding="utf-8-sig") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            old, new = [x.strip() for x in line.split(",")[:2]]
            if old[2:] != new[2:]:
                sys.exit("KEY ERROR: %s -> %s changes more than the country prefix" % (old, new))
            key.append((old, new))
    if not key:
        sys.exit("empty key: %s" % args.key)
    md5 = {n: m for n, m, _ in read_manifest(args.md5)} if args.md5 else {}
    new_ids = [n for _, n in key]

    changes, n_ids, n_md5, missing = [], 0, 0, set()
    for path in rename_targets():
        text = read_text(path)
        if not any(old in text for old, _ in key):
            continue
        out = text
        for old, new in key:
            n_ids += out.count(old)
            out = out.replace(old, new)

        # MD5s for renamed files
        lines = out.split("\n")
        for i, line in enumerate(lines):
            name = line_key(line)
            if not name or not any(n in name for n in new_ids):
                continue
            # the hash is on this line (table row, url,md5) or alone on the next line (url / md5 lists)
            j = i if HEX32.search(line) else (i + 1 if i + 1 < len(lines) and HEX32.fullmatch(lines[i + 1].strip()) else None)
            if j is None:
                continue                          # no MD5 shown for this entry (e.g. folder links)
            if name in md5:
                if not HEX32.search(lines[j]).group(0) == md5[name]:
                    n_md5 += 1
                lines[j] = HEX32.sub(md5[name], lines[j], count=1)
            else:
                missing.add(name)
        changes.append((path, text, "\n".join(lines)))

    changed = write_changes(changes, args.dry_run)
    verb = "would change" if args.dry_run else "changed"
    print("%s %d file(s): %d sample-ID replacement(s), %d MD5(s) updated" % (verb, changed, n_ids, n_md5), file=sys.stderr)
    if missing:
        print("WARNING: %d renamed file(s) show an MD5 on the site but are not in %s; their old MD5 was kept:"
              % (len(missing), args.md5 or "a manifest (--md5 not given)"), file=sys.stderr)
        for name in sorted(missing):
            flag = "   <- reheadered BAM, MD5 has changed" if name.endswith(".bam") else ""
            print("  %s%s" % (name, flag), file=sys.stderr)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("md5", help="hash release files; prints a TSV manifest (name, md5, bytes)")
    s.add_argument("files", nargs="+")
    s.set_defaults(func=cmd_md5)
    s = sub.add_parser("update", help="add the manifest's files to SNP-tables.md and assets/{gds,vcf}.txt")
    s.add_argument("manifest")
    s.add_argument("--dry-run", action="store_true", help="print the diff, change nothing")
    s.add_argument("--check-urls", action="store_true", help="HEAD-request each new download link")
    s.set_defaults(func=cmd_update)
    s = sub.add_parser("rename", help="rename samples (old,new key) across the per-sample tables, link and MD5 lists")
    s.add_argument("key", help="CSV of old,new sample IDs (no header)")
    s.add_argument("--md5", help="manifest from the md5 step for the renamed files")
    s.add_argument("--dry-run", action="store_true", help="print the diff, change nothing")
    s.set_defaults(func=cmd_rename)
    args = p.parse_args()
    if not args.cmd:
        p.print_help()
        sys.exit(1)
    args.func(args)


if __name__ == "__main__":
    main()
