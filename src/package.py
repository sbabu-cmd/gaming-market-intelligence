"""Run with tableauhyperapi. No private inputs needed."""
import csv
from pathlib import Path
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED
from tableauhyperapi import HyperProcess, Telemetry, Connection, CreateMode, TableDefinition, TableName, SqlType, Inserter

def package():
    folder=Path('tableau/public')
    dest=folder.parent/'Gaming Intelligence.twbx'
    root=ET.parse(folder/'Summary.twb')
    with tempfile.TemporaryDirectory() as tmp, HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU,parameters={'log_dir':tmp}) as proc, ZipFile(dest,'w',ZIP_DEFLATED) as archive:
        for ds in root.findall('./datasources/datasource'):
            name=ds.get('name')
            assert name in ['Genres','Publishers']
            file=Path(tmp)/(name+'.hyper')
            table=TableName('Extract','Extract')
            types={'string':(SqlType.text(),str),'integer':(SqlType.big_int(),int),'real':(SqlType.double(),float)}
            cols=ds.findall('column')
            schema=TableDefinition(table,[TableDefinition.Column(c.get('name')[1:-1],types[c.get('datatype')][0]) for c in cols])
            with open(folder/(name+'.csv')) as f:
                data=csv.reader(f)
                assert next(data)==[c.get('name')[1:-1] for c in cols]
                rows=[[types[c.get('datatype')][1](v) for v,c in zip(row,cols)] for row in data]
            assert len(rows)==(12 if name=='Genres' else 10)
            with Connection(proc.endpoint,str(file),CreateMode.CREATE_AND_REPLACE) as conn:
                conn.catalog.create_schema('Extract')
                conn.catalog.create_table(schema)
                with Inserter(conn,schema) as ins:
                    ins.add_rows(rows)
                    ins.execute()
                assert sorted(conn.execute_list_query('SELECT * FROM "Extract"."Extract"'))==sorted(rows)
            archive.write(file,'Data/'+file.name)
            conn=ds.find('connection')
            conn.clear()
            conn.attrib.update({'class':'hyper','dbname':'Data/'+file.name,'schema':'Extract','tablename':'Extract','server':'','update-time':''})
            ET.SubElement(conn,'relation',name='Extract',table='[Extract].[Extract]',type='table')
        archive.writestr('Gaming Intelligence.twb',ET.tostring(root.getroot(),encoding='utf-8',xml_declaration=True))
if __name__=='__main__':
    package()
