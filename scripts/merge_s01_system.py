#!/usr/bin/env python3
"""Merge only the cb_s01 registrations into an existing CoC system.ltx; stdout/file, never installs."""
import argparse
from pathlib import Path

def merge(data):
    text=data.decode('cp1251'); section=None; found=set(); out=[]
    additions={('dialogs','files'):'cb_s01_dialogs',('profiles','files'):'cb_s01_profiles',
               ('profiles','specific_characters_files'):'cb_s01_characters'}
    for line in text.splitlines():
        stripped=line.strip()
        if stripped.startswith('[') and ']' in stripped: section=stripped[1:stripped.index(']')]
        if '=' in line and not stripped.startswith(';'):
            key=line.split('=',1)[0].strip(); pair=(section,key)
            if pair in additions:
                left,right=line.split('=',1); value,sep,comment=right.partition(';')
                values=[s.strip() for s in value.split(',') if s.strip()]
                if additions[pair] not in values: values.append(additions[pair])
                line=left+'= '+', '.join(values)+(' ;'+comment if sep else '')
                found.add(pair)
        out.append(line)
    if found!=set(additions): raise ValueError('Missing expected CoC dialogs/profiles registration sections')
    include='#include "misc\\items\\cb_s01.ltx"'
    if not any(line.strip()==include for line in out): out += ['', '; CB_S01 first-iteration definitions (after base classes).',include]
    return ('\r\n'.join(out)+'\r\n').encode('cp1251')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('output',type=Path)
    args=p.parse_args();result=merge(args.base.read_bytes());args.output.write_bytes(result)
