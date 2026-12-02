#!/usr/bin/env python3
"""Merge only slice02 native topics/registrations, preserving native descriptor bytes."""
import argparse
import re
from pathlib import Path

TOPICS={'bar_dolg_general_petrenko_stalker':'cb_s02_petrenko','bar_dolg_leader':'cb_s02_voronin'}

def merge_bar(data):
    newline=b'\r\n' if b'\r\n' in data else b'\n'
    for ident,topic in TOPICS.items():
        matches=list(re.finditer(rb'(<specific_character\b[^>]*\bid="'+ident.encode()+rb'"[^>]*>)(.*?)(</specific_character>)',data,re.S))
        if len(matches)!=1:raise ValueError('Expected one native profile '+ident)
        m=matches[0];tag=b'<actor_dialog>'+topic.encode()+b'</actor_dialog>'
        if tag not in m[2]:data=data[:m.start(3)]+b'    '+tag+newline+b'    '+data[m.start(3):]
    return data

def merge_system(data):
    text=data.decode('cp1251');section=None;found=set();out=[]
    pairs={('dialogs','files'):'cb_s02_dialogs',('profiles','files'):'cb_s02_profiles',('profiles','specific_characters_files'):'cb_s02_characters'}
    for line in text.splitlines():
        st=line.strip()
        if st.startswith('[') and ']' in st:section=st[1:st.index(']')]
        if '=' in line and not st.startswith(';'):
            left,right=line.split('=',1);pair=(section,left.strip())
            if pair in pairs:
                value,sep,comment=right.partition(';');values=[s.strip() for s in value.split(',') if s.strip()]
                if pairs[pair] not in values:values.append(pairs[pair])
                line=left+'= '+', '.join(values)+(' ;'+comment if sep else '');found.add(pair)
        out.append(line)
    if found!=set(pairs):raise ValueError('Missing CoC registration sections')
    include='#include "misc\\items\\cb_s02.ltx"'
    if not any(l.strip()==include for l in out):out+=['','; CB_S02 separate test slice.',include]
    return ('\r\n'.join(out)+'\r\n').encode('cp1251')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('kind',choices=['bar','system']);p.add_argument('base',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();a.output.write_bytes((merge_bar if a.kind=='bar' else merge_system)(a.base.read_bytes()))
