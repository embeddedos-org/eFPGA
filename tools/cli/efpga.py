#!/usr/bin/env python3
"""Standard-library research-profile validator and educational LUT packet tool."""
import argparse
import json
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FOLDERS = {'S': 'small', 'M': 'medium', 'L': 'large'}
MAGIC = b'EFPD'

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def keys(obj, fields, name):
    require(isinstance(obj, dict) and set(obj) == set(fields), f'{name}: invalid or missing fields')

def integer(value, minimum, name):
    require(type(value) is int and value >= minimum, f'{name}: expected integer >= {minimum}')

def unique_strings(value, name):
    require(isinstance(value, list) and all(isinstance(s, str) and s for s in value), f'{name}: expected list of strings')
    require(len(set(value)) == len(value), f'{name}: duplicate entry')

def unique_object(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,f'duplicate JSON key: {k}')
        out[k]=v
    return out

def load_json(text):
    # json.loads keeps the last of repeated keys silently; reject them instead.
    return json.loads(text,object_pairs_hook=unique_object)

def validate_profile(p):
    """Check one parsed profile dict; return its product ID or raise ValueError."""
    keys(p, ['schema_version','product_id','generation','family','status','fabric','routing','resources','research_targets','host_interfaces_target','note'], 'profile')
    require(p['schema_version'] == '0.1' and p['status'] == 'proposed', 'schema/status mismatch')
    integer(p['generation'], 1, 'generation')
    require(p['generation'] <= 4 and p['family'] in ('S','M','L'), 'invalid generation/family')
    require(p['product_id'] == f"eFPGA-G{p['generation']}-{p['family']}", 'product ID mismatch')
    f=p['fabric']; keys(f,['rows','columns','luts_per_tile','lut_inputs','reference_lut_count'],'fabric')
    for k,v in f.items(): integer(v,1,k)
    require(f['lut_inputs'] == 4, 'only LUT4 reference architecture defined')
    require(f['reference_lut_count'] == f['rows']*f['columns']*f['luts_per_tile'],'LUT count mismatch')
    r=p['routing']; keys(r,['topology','tracks_per_channel_target','segment_lengths_target'],'routing')
    require(r['topology']=='directional-mesh','unsupported routing topology')
    integer(r['tracks_per_channel_target'],1,'tracks')
    require(isinstance(r['segment_lengths_target'],list) and bool(r['segment_lengths_target']),'missing segments')
    for x in r['segment_lengths_target']: integer(x,1,'segment length')
    q=p['resources']; keys(q,['bram_blocks_target','dsp_blocks_target'],'resources')
    for k,v in q.items(): integer(v,0,k)
    unique_strings(p['research_targets'],'research targets')
    unique_strings(p['host_interfaces_target'],'host interfaces')
    require(set(p['host_interfaces_target']) <= {'local','AXI4-Lite','APB','Wishbone','stream','DMA'},'unknown host interface')
    require(isinstance(p['note'],str),'missing note')
    return p['product_id']

def validate_catalog(root=ROOT):
    """Check configs/catalog.json and every profile it lists; return the sorted IDs or raise ValueError."""
    c=load_json((root/'configs/catalog.json').read_text(encoding='utf-8'))
    keys(c,['schema_version','profiles'],'catalog')
    require(c['schema_version']=='0.1' and isinstance(c['profiles'],list),'invalid catalog')
    expected={f'eFPGA-G{g}-{f}': f'configs/{folder}/gen{g}.yaml' for f,folder in FOLDERS.items() for g in range(1,5)}
    seen=set()
    for entry in c['profiles']:
        keys(entry,['id','path','status'],'catalog entry')
        ident=entry['id']; require(isinstance(ident,str) and ident in expected and ident not in seen,'unknown or duplicate ID')
        require(entry['path']==expected[ident] and entry['status']=='proposed','catalog path/status mismatch')
        data=load_json((root/entry['path']).read_text(encoding='utf-8'))
        require(validate_profile(data)==ident,'profile/catalog ID mismatch')
        seen.add(ident)
    require(seen==set(expected),'catalog does not contain all 12 profiles')
    return sorted(seen)

def pack_demo(lut, registered=False):
    """Return a 12-byte EFPD v1 demo packet for a 16-bit LUT4 truth table; raise ValueError on bad input."""
    integer(lut,0,'LUT'); require(lut<=0xffff,'LUT must fit 16 bits')
    require(type(registered) is bool,'registered flag must be boolean')
    header=struct.pack('<4sBBH',MAGIC,1,int(registered),lut)
    return header+struct.pack('<I',zlib.crc32(header)&0xffffffff)

def unpack_demo(data):
    """Decode and check a 12-byte EFPD v1 demo packet; return its fields as a dict or raise ValueError."""
    require(len(data)==12,'expected exactly 12 bytes')
    magic,version,flags,lut,crc=struct.unpack('<4sBBHI',data)
    require(magic==MAGIC and version==1,'invalid demo magic/version')
    require(flags in (0,1),'unknown flags')
    require(crc==(zlib.crc32(data[:8])&0xffffffff),'CRC mismatch')
    return {'format':'EFPD-demo-v1','lut':f'0x{lut:04x}','registered':bool(flags),'crc32':f'{crc:08x}','authenticity':'not authenticated'}

def lut_arg(value):
    """Parse --lut in any Python integer syntax; range is checked by pack_demo."""
    try:
        return int(value,0)
    except ValueError:
        raise argparse.ArgumentTypeError(f'expected an integer such as 0x6996, got {value!r}') from None

def main():
    """Run the command line; return 0 on success, 1 on a validation, packet or file error."""
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('validate',help='validate official profile catalog')
    p=sub.add_parser('pack',help='create an educational LUT packet, not a production bitstream')
    p.add_argument('--lut',required=True,type=lut_arg);p.add_argument('--registered',action='store_true');p.add_argument('--output',required=True,type=Path)
    p=sub.add_parser('inspect',help='inspect a demo packet');p.add_argument('path',type=Path)
    args=parser.parse_args()
    try:
        if args.command=='validate': print('Validated',len(validate_catalog()),'proposed profiles')
        elif args.command=='pack':
            args.output.write_bytes(pack_demo(args.lut,args.registered)); print(f'Wrote demo packet: {args.output}')
        else: print(json.dumps(unpack_demo(args.path.read_bytes()),indent=2))
    except (ValueError,OSError,TypeError) as exc:
        print(f'error: {exc}',file=sys.stderr);return 1
    return 0

if __name__=='__main__':
    sys.exit(main())
