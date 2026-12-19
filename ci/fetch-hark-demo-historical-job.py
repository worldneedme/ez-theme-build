from pathlib import Path
import hashlib
import os
import stat
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

JOB_URL="https://api.github.com/repos/worldneedme/ez-theme-build/actions/jobs/155810886691/logs"
BLOB_HOST="productionresultssa14.blob.core.windows.net"
BLOB_PATH_SHA="9cf628d55174f64ea82edd785b25efbe7d5b0caea0cdd93d1261248cbba15576"
RECEIPT_SHA="c8384ec86110ce9b44d101cc92d954633b92dcc8e9cc03a482f05852292e1c48"
MAX_BYTES=2*1024*1024

class Denied(Exception): pass
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):
        return None

def checked_url(raw):
    if not raw or len(raw)>8192 or not raw.isascii() or any(ord(c)<33 or ord(c)>126 for c in raw):
        raise Denied("invalid-redirect")
    try:
        p=urllib.parse.urlsplit(raw)
        qs=urllib.parse.parse_qs(p.query,strict_parsing=True,max_num_fields=20)
        valid=(p.scheme=="https" and p.netloc==BLOB_HOST and not p.fragment
               and hashlib.sha256(p.path.encode("ascii")).hexdigest()==BLOB_PATH_SHA
               and qs.get("sp")==["r"] and qs.get("sr")==["b"]
               and bool(qs.get("sig",[None])[0]) and len(qs.get("sig",[]))==1)
    except (ValueError,UnicodeError):
        valid=False
    if not valid:
        raise Denied("unexpected-redirect-destination")
    return raw

def checked_body(r):
    if r.status!=200 or r.headers.get("Content-Encoding","identity").lower()!="identity":
        raise Denied("unexpected-blob-response")
    if r.headers.get_content_type() not in ("text/plain","application/octet-stream"):
        raise Denied("unexpected-blob-content-type")
    length=r.headers.get("Content-Length")
    if length is not None and (not length.isdecimal() or int(length)>MAX_BYTES):
        raise Denied("invalid-blob-length")
    data=bytearray()
    deadline=time.monotonic()+35
    while True:
        if time.monotonic()>deadline: raise Denied("blob-read-deadline")
        b=r.read1(65536)
        if not b: break
        data+=b
        if len(data)>MAX_BYTES: raise Denied("blob-size-limit")
    if length is not None and len(data)!=int(length):
        raise Denied("blob-length-mismatch")
    if hashlib.sha256(data).hexdigest()!=RECEIPT_SHA:
        raise Denied("raw-historical-job-digest-mismatch")
    return data

def fetch(opener,auth):
    try:
        with opener.open(urllib.request.Request(JOB_URL,headers={
            "Authorization":"Bearer "+auth, "Accept":"application/vnd.github+json",
            "X-GitHub-Api-Version":"2022-11-28",
        }),timeout=8):
            raise Denied("github-expected-302")
    except urllib.error.HTTPError as e:
        try:
            if e.code!=302: raise Denied("github-log-lookup-http")
            url=checked_url(e.headers.get("Location"))
        finally:e.close()
    # Independent URL and request. Never pass any auth from the API to blob.
    with opener.open(urllib.request.Request(url,headers={"Accept-Encoding":"identity"}),timeout=8) as r:
        return checked_body(r)

def main(out):
    root=out.parent.stat()
    if not stat.S_ISDIR(root.st_mode) or root.st_uid!=os.getuid() or root.st_mode&0o077:
        raise Denied("scratch-not-private")
    token=os.environ.get("GH_TOKEN","")
    if not token or any(ord(c)<33 or ord(c)>126 for c in token):
        raise Denied("github-auth-unavailable")
    data=fetch(urllib.request.build_opener(NoRedirect),token)
    fd=os.open(out,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"wb") as out_file:out_file.write(data)
    print("HARK_HISTORICAL_JOB_DOWNLOAD_OK id=155810886691 bytes="+str(len(data)))

if __name__=="__main__":
    try:main(Path(sys.argv[1]))
    except Denied as e:
        sys.exit("HARK_HISTORICAL_JOB_DOWNLOAD_FAIL "+str(e))
    except (OSError,ValueError,IndexError):
        sys.exit("HARK_HISTORICAL_JOB_DOWNLOAD_FAIL transport-or-storage")
