import json
import subprocess
import sys
import time
import urllib.request


B = "http://127.0.0.1:4199"
C = "TESTEUR/captures/t12_"


def appel(u, corps=None):
    r = urllib.request.Request(B + u, data=None if corps is None else json.dumps(corps).encode(),
                               headers={} if corps is None else {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=30))


def descendants():
    s = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "$s=(Get-NetTCPConnection -LocalPort 4199 -State Listen).OwningProcess; $a=Get-CimInstance Win32_Process; $f=@($s); $r=@(); "
                        "while($f){$e=$a|?{$f -contains $_.ParentProcessId -and $_.Name -ne 'conhost.exe'}; $r+=$e; $f=@($e|%{$_.ProcessId})}; "
                        "'serveur ' + $s; $r|%{'{0} {1} {2}' -f $_.ProcessId,$_.ParentProcessId,$_.Name}"], capture_output=True, text=True).stdout.split("\n")
    serveur = int(s[0].split()[1])
    return serveur, [(int(l.split()[0]), int(l.split()[1]), l.split()[2]) for l in s[1:] if l.strip()]


