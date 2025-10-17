"""
ETL script to normalize and load property JSON into MySQL.

Usage: python scripts/etl.py

The script reads `data/fake_property_data_new.json`, creates reference rows
for markets/sources/reviewers, inserts properties, and inserts child rows for
valuations, hoas, and rehabs.
"""
import json
import re
import os
import argparse
from decimal import Decimal
try:
    import mysql.connector
except Exception:
    mysql = None

ROOT = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(ROOT, 'data', 'fake_property_data_new.json')
DDL_PATH = os.path.join(ROOT, 'sql', 'ddl.sql')

DB_CONFIG = {
    'user': 'db_user',
    'password': '6equj5_db_user',
    'host': '127.0.0.1',
    'database': 'home_db',
    'port': 3306,
}


def to_int(v):
    if v is None or v == '':
        return None
    if isinstance(v, (int, float)):
        return int(v)
    if isinstance(v, str):
        m = re.search(r"(\d+)", v)
        return int(m.group(1)) if m else None
    return None


def to_decimal(v):
    if v is None or v == '':
        return None
    try:
        return Decimal(str(v))
    except Exception:
        return None


def load_ddl(cursor):
    with open(DDL_PATH, 'r', encoding='utf8') as f:
        ddl = f.read()
    for stmt in ddl.split(';'):
        s = stmt.strip()
        if s:
            cursor.execute(s + ';')


def get_or_create(cursor, table, name):
    cursor.execute(f"SELECT id FROM {table} WHERE name=%s", (name,))
    r = cursor.fetchone()
    if r:
        return r[0]
    cursor.execute(f"INSERT INTO {table} (name) VALUES (%s)", (name,))
    return cursor.lastrowid


def insert_property(cursor, p):
    market_id = None
    source_id = None
    reviewer_id = None
    if p.get('Market'):
        market_id = get_or_create(cursor, 'markets', p['Market'])
    if p.get('Source'):
        source_id = get_or_create(cursor, 'sources', p['Source'])
    if p.get('Final_Reviewer'):
        reviewer_id = get_or_create(cursor, 'reviewers', p['Final_Reviewer'])

    rent_restricted = None
    if p.get('Rent_Restricted') in ('Yes', 'yes', 'Y', 'True', True):
        rent_restricted = 1
    elif p.get('Rent_Restricted') in ('No', 'no', 'N', 'False', False):
        rent_restricted = 0

    sqft_total = to_int(p.get('SQFT_Total'))

    prop_vals = (
        p.get('Property_Title'),
        p.get('Address'),
        p.get('Street_Address'),
        p.get('City'),
        p.get('State'),
        p.get('Zip'),
        p.get('Reviewed_Status'),
        p.get('Most_Recent_Status'),
        market_id,
        source_id,
        p.get('Occupancy'),
        p.get('Flood'),
        p.get('Property_Type'),
        p.get('Highway'),
        p.get('Train'),
        to_decimal(p.get('Tax_Rate')),
        to_int(p.get('SQFT_Basement')),
        p.get('HTW'),
        p.get('Pool'),
        p.get('Commercial'),
        p.get('Water'),
        p.get('Sewage'),
        to_int(p.get('Year_Built')),
        to_int(p.get('SQFT_MU')),
        sqft_total,
        p.get('Parking'),
        to_int(p.get('Bed')),
        to_int(p.get('Bath')),
        p.get('BasementYesNo'),
        p.get('Layout'),
        to_decimal(p.get('Net_Yield')),
        to_decimal(p.get('IRR')),
        rent_restricted,
        to_int(p.get('Neighborhood_Rating')),
        to_decimal(p.get('Latitude')),
        to_decimal(p.get('Longitude')),
        p.get('Subdivision'),
        to_decimal(p.get('Taxes')),
        p.get('Selling_Reason'),
        p.get('Seller_Retained_Broker'),
        reviewer_id,
        to_decimal(p.get('School_Average')),
    )

    cursor.execute(
        """
        INSERT INTO properties (
          property_title,address,street_address,city,`state`,zip,reviewed_status,most_recent_status,
          market_id,source_id,occupancy,flood,property_type,highway,`train`,tax_rate,
          sqft_basement,htw,pool,commercial,water,sewage,year_built,sqft_mu,sqft_total,parking,
          bed,bath,basement_yes_no,layout,net_yield,irr,rent_restricted,neighborhood_rating,
          latitude,longitude,subdivision,taxes,selling_reason,seller_retained_broker,final_reviewer_id,school_average
        ) VALUES (
          %s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s
        )
        """,
        prop_vals
    )
    return cursor.lastrowid


def insert_valuations(cursor, property_id, valuations):
    if not valuations:
        return
    for v in valuations:
        cursor.execute(
            "INSERT INTO valuations (property_id,list_price,zestimate,previous_rent,expected_rent,rent_zestimate,low_fmr,high_fmr,arv,redfin_value) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (
                property_id,
                to_decimal(v.get('List_Price')),
                to_decimal(v.get('Zestimate')),
                to_decimal(v.get('Previous_Rent')),
                to_decimal(v.get('Expected_Rent')),
                to_decimal(v.get('Rent_Zestimate')),
                to_decimal(v.get('Low_FMR')),
                to_decimal(v.get('High_FMR')),
                to_decimal(v.get('ARV')),
                to_decimal(v.get('Redfin_Value')),
            ),
        )


def insert_hoas(cursor, property_id, hoas):
    if not hoas:
        return
    for h in hoas:
        cursor.execute(
            "INSERT INTO hoas (property_id,hoa_amount,hoa_flag) VALUES (%s,%s,%s)",
            (property_id, to_decimal(h.get('HOA')), h.get('HOA_Flag')),
        )


def insert_rehabs(cursor, property_id, rehabs):
    if not rehabs:
        return
    for r in rehabs:
        cursor.execute(
            "INSERT INTO rehabs (property_id,underwriting_rehab,rehab_calculation,paint,flooring_flag,foundation_flag,roof_flag,hvac_flag,kitchen_flag,bathroom_flag,appliances_flag,windows_flag,landscaping_flag,trashout_flag) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (
                property_id,
                to_decimal(r.get('Underwriting_Rehab')),
                to_decimal(r.get('Rehab_Calculation')),
                r.get('Paint'),
                r.get('Flooring_Flag'),
                r.get('Foundation_Flag'),
                r.get('Roof_Flag'),
                r.get('HVAC_Flag'),
                r.get('Kitchen_Flag'),
                r.get('Bathroom_Flag'),
                r.get('Appliances_Flag'),
                r.get('Windows_Flag'),
                r.get('Landscaping_Flag'),
                r.get('Trashout_Flag'),
            ),
        )


def main():
    parser = argparse.ArgumentParser(description='ETL script for properties JSON')
    parser.add_argument('--dry-run', action='store_true', help='Parse and preview rows without writing to DB')
    parser.add_argument('--limit', type=int, default=None, help='Limit number of rows to process')
    args = parser.parse_args()

    with open(DATA_PATH, 'r', encoding='utf8') as f:
        data = json.load(f)

    # If dry-run, just parse and show samples
    if args.dry_run:
        print('Dry-run mode: parsing and previewing rows')
        cnt = 0
        for row in data:
            cnt += 1
            print('--- Row', cnt, 'sample keys:', list(row.keys())[:10])
            # show a few normalized sample values
            print('  Street:', row.get('Street_Address'))
            print('  City,State,Zip:', row.get('City'), row.get('State'), row.get('Zip'))
            print('  SQFT_Total (raw):', row.get('SQFT_Total'), '-> parsed:', to_int(row.get('SQFT_Total')))
            print('  Rent_Restricted:', row.get('Rent_Restricted'))
            print('  Valuations count:', len(row.get('Valuation') or []))
            print('  HOAs count:', len(row.get('HOA') or []))
            print('  Rehabs count:', len(row.get('Rehab') or []))
            if args.limit and cnt >= args.limit:
                break
        print('Dry-run complete. Parsed', cnt, 'rows')
        return

    # Ensure mysql connector available
    if mysql is None:
        raise RuntimeError('MySQL connector not available; install mysql-connector-python or run with --dry-run')

    cnx = mysql.connector.connect(**DB_CONFIG)
    cursor = cnx.cursor()

    # Load DDL (creates tables)
    print('Applying DDL...')
    try:
        load_ddl(cursor)
        cnx.commit()
    except Exception as e:
        print('DDL load failed:', e)
        cnx.rollback()

    total = 0
    for row in data:
        try:
            prop_id = insert_property(cursor, row)
            insert_valuations(cursor, prop_id, row.get('Valuation'))
            insert_hoas(cursor, prop_id, row.get('HOA'))
            insert_rehabs(cursor, prop_id, row.get('Rehab'))
            cnx.commit()
            total += 1
            if total % 100 == 0:
                print(f'Inserted {total} properties...')
        except Exception as e:
            print('Failed to insert row:', e)
            cnx.rollback()

    print('Done. Inserted', total, 'rows')
    cursor.close()
    cnx.close()


if __name__ == '__main__':
    main()
