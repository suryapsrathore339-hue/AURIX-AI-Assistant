import csv
import os
from pathlib import Path
import subprocess
from .wmi_provider import normalize

def executable():
    # Fixed installation locations, never the working directory or PATH.
    import winreg
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\Microsoft\Windows NT\CurrentVersion') as key:
        root=Path(winreg.QueryValueEx(key,'SystemRoot')[0])
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\Microsoft\Windows\CurrentVersion') as key:
        program=Path(winreg.QueryValueEx(key,'ProgramFilesDir')[0])
    for path in (root/'System32'/'nvidia-smi.exe',program/'NVIDIA Corporation'/'NVSMI'/'nvidia-smi.exe'):
        if path.is_absolute() and path.is_file():
            return str(path)
    raise FileNotFoundError('NVIDIA utility unavailable in standard locations')

def parse(text, telemetry=False):
    rows=[]
    for row in csv.reader(text.splitlines()):
        if len(row)!=3: continue
        name=normalize('Name',row[0])
        if not name: continue
        if telemetry:
            def number(s,lo,hi):
                try:
                    v=int(s.strip())
                    return v if lo<=v<=hi else None
                except ValueError: return None
            rows.append({'Name':name,'temperature_c':number(row[1],-40,150),'utilization_percent':number(row[2],0,100)})
        else:
            rows.append({'Name':name,'vram_mib':normalize('Capacity',row[1].strip()),'nvidia_driver':normalize('DriverVersion',row[2])})
    return rows

def query(telemetry=False):
    fields='name,temperature.gpu,utilization.gpu' if telemetry else 'name,memory.total,driver_version'
    result=subprocess.run([executable(),f'--query-gpu={fields}','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=3,check=True,shell=False,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    return parse(result.stdout,telemetry)
