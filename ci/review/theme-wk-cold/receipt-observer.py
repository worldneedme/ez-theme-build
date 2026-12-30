"""Post-witness original receipt runner; fixed safe exception IDs only."""
import hashlib
import runpy
import sys
from pathlib import Path

ORIGINAL = 'ci/hark-geometry-regression-receipt-webkit-split.py'
SHA = '399effbe07e88fe073ce9406b84c00feb9f80ee5d989603fad4823fd724ac2df'
IDS = frozenset((4,5,8,11,15,17,22,33,34,35,37,38,39,40,43,45,47,48,49,51,52,55,56,57,59,65,67,68,70,76,77,78,79,81,82,83,84,85,86,89,91,95,99,100,101))
def main():
    if len(sys.argv) != 7 or sys.argv[1] != ORIGINAL:
        print('EZ_B18_RECEIPT_OBSERVER kind=admission id=0', flush=True)
        return 1
    p=Path(ORIGINAL)
    if not p.is_file() or p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest()!=SHA:
        print('EZ_B18_RECEIPT_OBSERVER kind=identity id=0', flush=True)
        return 1
    target=p.resolve()
    sys.argv=sys.argv[1:]
    try:
        runpy.run_path(ORIGINAL,run_name='__main__')
    except AssertionError as exc:
        tb=exc.__traceback__
        found=[]
        while tb is not None:
            if Path(tb.tb_frame.f_code.co_filename).resolve()==target:
                found.append(tb.tb_lineno)
            tb=tb.tb_next
        line=found[-1] if found and found[-1] in IDS else 0
        print('EZ_B18_RECEIPT_OBSERVER kind=assertion id='+str(line),flush=True)
        return 1
    except Exception:
        print('EZ_B18_RECEIPT_OBSERVER kind=other id=0',flush=True)
        return 1
    print('EZ_B18_RECEIPT_OBSERVER kind=pass id=0',flush=True)
    return 0

if __name__=='__main__':
    sys.exit(main())
