"""Read-only disk inventory. Does not follow junctions or scan this project."""
import os, stat, json, heapq, time, sys
from pathlib import Path

workspace = Path(__file__).resolve().parents[2]
excluded = str(workspace).casefold()
sizes, counts, errors, skipped = {}, {}, [], []
largest = []
started = time.time()

def scan(folder):
    total = count = 0
    try:
        with os.scandir(folder) as entries:
            for entry in entries:
                try:
                    if entry.path.casefold() == excluded:
                        skipped.append(entry.path)
                        continue
                    info = entry.stat(follow_symlinks=False)
                    if info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                        skipped.append(entry.path)
                        continue
                    if stat.S_ISDIR(info.st_mode):
                        n, c = scan(entry.path)
                        total += n
                        count += c
                    else:
                        total += info.st_size
                        count += 1
                        item = (info.st_size, entry.path)
                        if len(largest) < 100:
                            heapq.heappush(largest, item)
                        elif item > largest[0]:
                            heapq.heapreplace(largest, item)
                except OSError as exc:
                    errors.append({'path': entry.path, 'error': str(exc)})
    except OSError as exc:
        errors.append({'path': folder, 'error': str(exc)})
    sizes[folder], counts[folder] = total, count
    return total, count

roots = sys.argv[1:] or ['C:\\']
for root in roots:
    n, _ = scan(root)
    print(f'SCANNED {n/1024**3:.2f} GiB {root}', flush=True)
report = {'elapsed_seconds': round(time.time()-started, 1), 'excluded': str(workspace),
          'directory_bytes': sizes, 'file_counts': counts,
          'largest_files': sorted(largest, reverse=True), 'errors': errors,
          'skipped_links_and_project': skipped,
          'note': 'Logical file sizes, not allocated space; Windows hardlinks can be counted multiple times.'}
out = workspace/'output'/'maintenance'/('disk-audit-caches-2026-11-30.json' if len(sys.argv)>1 else 'disk-audit-2026-11-30.json')
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(report, ensure_ascii=False), encoding='utf-8')
print('REPORT', out, 'seconds', report['elapsed_seconds'], 'unreadable',len(errors), flush=True)
for path, size in sorted(sizes.items(), key=lambda item:item[1], reverse=True):
    if size >= 512*1024**2 and len(Path(path).parts) <= 5:
        print(f'{size/1024**3:9.2f} GiB  {path}', flush=True)
print('LARGEST FILES', flush=True)
for size, path in sorted(largest, reverse=True)[:25]:
    print(f'{size/1024**3:9.2f} GiB  {path}', flush=True)
