from pathlib import Path
import sqlite3
import pandas as pd

def run():
    with sqlite3.connect('data/processed/games.db') as db:
        for sql in sorted(Path('sql').glob('*.sql')):
            result=pd.read_sql_query(sql.read_text(),db)
            assert len(result),sql
            result.to_csv('data/processed/'+sql.stem+'.csv',index=False)
            print(sql.stem,len(result))

if __name__=='__main__':
    run()
