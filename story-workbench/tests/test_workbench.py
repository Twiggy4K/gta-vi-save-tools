# Local workbench modifications; GNU GPL v3 + NOTICE.
import base64
import copy
import io
import json
import os
import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'engine'))
import workbench as w

def fixture(root=None):
    raw=json.dumps(root or {'example':1},separators=(',',':')).encode()
    return struct.pack('<4sIII',b'JSAV',3,1,0)+struct.pack('<IIIII',123,0,0,36,len(raw))+raw

def archive(entries):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
        for name,raw in entries:z.writestr(name,raw)
    return b.getvalue()

class InputTests(unittest.TestCase):
    def test_valid_raw(self):
        self.assertEqual(w.validate_jsav(fixture()),1)
        entries,slots=w.unpack_upload(fixture(),'example.jsav')
        self.assertEqual(slots[0][0],'SARC0000')

    def test_encoding_boundary(self):
        with self.assertRaisesRegex(ValueError,'ASAV'):
            w.validate_jsav(b'ASAV'+b'0'*60)
        with self.assertRaises(ValueError):w.validate_jsav(b'PS5IMAGE'+b'0'*60)

    def test_ranges_and_version(self):
        for offset,value in [(4,2),(8,600),(28,0),(32,9999999)]:
            b=bytearray(fixture());struct.pack_into('<I',b,offset,value)
            with self.assertRaises(ValueError):w.validate_jsav(bytes(b))

    def test_private_support_preserved(self):
        original=fixture()
        data=archive([('PPSA12345/SAVEDATASARC0000/SARC0000',original),('PPSA12345/SAVEDATASARC0000/sce_sys/param.sfo',b'fictional-support')])
        e,s=w.unpack_upload(data,'local.zip')
        self.assertEqual(s[0][1],original)
        self.assertEqual(e['PPSA12345/SAVEDATASARC0000/sce_sys/param.sfo'],b'fictional-support')

    def test_archive_paths_and_duplicates(self):
        for name in ['../SARC0000','/SARC0000','C:/SARC0000']:
            with self.assertRaises(ValueError):w.unpack_upload(archive([(name,fixture())]),'x.zip')
        with self.assertRaises(ValueError):w.unpack_upload(archive([('a/SARC0000',fixture())]).replace(b'a/SARC0000',b'a\\SARC0000'),'x.zip')
        with self.assertRaises(ValueError):w.unpack_upload(archive([('SARC0000',fixture()),('sarc0000',fixture())]),'x.zip')

    def test_slot_collision_and_wrong_formats(self):
        with self.assertRaises(ValueError):w.unpack_upload(archive([('a/SARC0000',fixture()),('b/SARC0000',fixture())]),'x.zip')
        with self.assertRaises(ValueError):w.unpack_upload(archive([('SARC0000',b'ASAV'+b'0'*100)]),'x.zip')
        with self.assertRaises(ValueError):w.unpack_upload(archive([('readme.txt',b'hello')]),'x.zip')

    def test_slot_limit(self):
        with self.assertRaises(ValueError):w.unpack_upload(archive([('SARC%04d'%i,fixture()) for i in range(33)]),'x.zip')

    def test_no_partial_export_when_second_slot_fails(self):
        old_entries,old_names=w.LOCAL['entries'],w.LOCAL['slotEntries']
        old_slots=w.app.STATE['slots']
        try:
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp);(p/'SARC0000').write_bytes(fixture())
                w.LOCAL['entries']={'SARC0000':fixture()};w.LOCAL['slotEntries']={'s':'SARC0000'}
                w.app.STATE['slots']=[{'file':'s','dir':tmp,'inner':'SARC0000','revision':w.digest(fixture())}]
                from unittest.mock import patch
                with patch.object(w.savedit,'apply',return_value=(fixture({'example':2}),[])):
                    with self.assertRaises(ValueError):w.build_export({'s':{},'unknown':{}})
                self.assertEqual(w.LOCAL['entries']['SARC0000'],fixture())
                self.assertEqual((p/'SARC0000').read_bytes(),fixture())
        finally:
            w.LOCAL['entries'],w.LOCAL['slotEntries']=old_entries,old_names
            w.app.STATE['slots']=old_slots

    def test_noop_export_preserves_all_entry_bytes(self):
        old_entries=w.LOCAL['entries']
        try:
            w.LOCAL['entries']={'SARC0000':fixture(),'sce_sys/param.sfo':b'fictional'}
            exported,manifest=w.build_export({})
            with zipfile.ZipFile(io.BytesIO(exported)) as z:
                self.assertEqual({n:z.read(n) for n in z.namelist()},w.LOCAL['entries'])
            self.assertEqual(manifest,[])
        finally:w.LOCAL['entries']=old_entries

if __name__=='__main__':unittest.main()
