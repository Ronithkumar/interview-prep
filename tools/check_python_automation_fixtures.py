"""Local synthetic automation tests. Standard library only."""
import argparse, io, json, os, subprocess, sys, tempfile, unittest
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
from unittest.mock import Mock

def parse_log(lines):
    counts=Counter()
    malformed=0
    for line in lines:
        parts=line.split(maxsplit=1)
        if len(parts)!=2 or parts[0] not in {"INFO","ERROR","WARN"}:
            malformed+=1
        else:
            counts[parts[0]]+=1
    return counts,malformed

def config(text):
    data=json.loads(text)
    if not isinstance(data,dict) or type(data.get("port")) is not int or not 1<=data["port"]<=65535:
        raise ValueError("invalid port")
    return data

def inventory(fetch):
    token=None
    seen=set()
    results=[]
    while True:
        if token in seen:
            raise ValueError("repeated pagination token")
        seen.add(token)
        page=fetch(token)
        results.extend(page["items"])
        token=page.get("next")
        if token is None:
            return results

def desired(state,key,value):
    if state.get(key)==value:
        return False
    state[key]=value
    return True

def replace_file(target,text,validate):
    validate(text)
    with tempfile.TemporaryDirectory(dir=target.parent) as directory:
        pending=Path(directory)/"pending"
        pending.write_text(text,encoding="utf-8")
        os.replace(pending,target)

class AutomationTests(unittest.TestCase):
    def test_log(self):
        self.assertEqual(parse_log(io.StringIO("INFO hello\nERROR failed\nERROR slow\nbroken\n")),(Counter(INFO=1,ERROR=2),1))
    def test_config(self):
        self.assertEqual(config('{"port":8080}')["port"],8080)
        for bad in ('{"port":"8080"}','{"port":true}','{"port":0}','[]'):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    config(bad)
        with self.assertRaises(json.JSONDecodeError):
            config("{")
    def test_cli(self):
        p=argparse.ArgumentParser()
        p.add_argument("--limit",type=int,required=True)
        self.assertEqual(p.parse_args(["--limit","3"]).limit,3)
    def test_child_success(self):
        r=subprocess.run([sys.executable,"-c","print('hello')"],capture_output=True,text=True,stdin=subprocess.DEVNULL,timeout=5,check=True)
        self.assertEqual(r.stdout.strip(),"hello")
    def test_child_failure(self):
        with self.assertRaises(subprocess.CalledProcessError) as ctx:
            subprocess.run([sys.executable,"-c","raise SystemExit(7)"],timeout=5,check=True)
        self.assertEqual(ctx.exception.returncode,7)
    def test_child_timeout(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            subprocess.run([sys.executable,"-c","import time; time.sleep(2)"],timeout=.2,check=True)
    def test_pagination(self):
        f=Mock(side_effect=[{"items":["a"],"next":"x"},{"items":[],"next":"y"},{"items":["b"]}])
        self.assertEqual(inventory(f),["a","b"])
        self.assertEqual([c.args for c in f.call_args_list],[(None,),("x",),("y",)])
    def test_repeated_token(self):
        f=Mock(side_effect=[{"items":[],"next":"x"},{"items":[],"next":"x"}])
        with self.assertRaises(ValueError):
            inventory(f)
    def test_partial_failure(self):
        f=Mock(side_effect=[{"items":["a"],"next":"x"},TimeoutError("synthetic")])
        with self.assertRaises(TimeoutError):
            inventory(f)
    def test_idempotent(self):
        s={}
        self.assertTrue(desired(s,"service","enabled"))
        self.assertFalse(desired(s,"service","enabled"))
        self.assertEqual(s,{"service":"enabled"})
    def test_atomic_local(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"config"
            target.write_text('{"port":80}',encoding="utf-8")
            with self.assertRaises(ValueError):
                replace_file(target,'{"port":0}',config)
            self.assertEqual(target.read_text(encoding="utf-8"),'{"port":80}')
            replace_file(target,'{"port":8080}',config)
            self.assertEqual(target.read_text(encoding="utf-8"),'{"port":8080}')
    def test_utc(self):
        a=datetime.fromisoformat("2026-01-01T10:00:00+05:30")
        self.assertEqual(a.astimezone(timezone.utc).isoformat(),"2026-01-01T04:30:00+00:00")

if __name__=="__main__":
    unittest.main(verbosity=2)
