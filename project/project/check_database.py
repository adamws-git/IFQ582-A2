"""Read-only check against the configured MySQL server: python -m project.check_database."""
from . import create_app, models

def main():
    app=create_app()
    with app.app_context():
        counts={name:models.query('SELECT COUNT(*) AS total FROM '+name,one=True)['total']
                for name in ('Item','User','AccessRequest','AccessDecision','RequestDecision')}
        print('MySQL connected. Record counts:',counts)
        assert counts['Item']>=15,'Load the revised sample data first.'
        assert counts['User']>=6 and counts['AccessRequest']>=3 and counts['AccessDecision']>=3
        for row in models.query('SELECT itemID FROM Item'):
            item=models.get_item(row['itemID'])
            assert item['statusID']==item['effectiveStatus'], 'Status cache mismatch on item '+str(item['itemID'])
        response=app.test_client().get('/')
        assert response.status_code==200,'Catalogue route did not return 200.'
        response.close()
        print('Catalogue rendered; saved statuses agree with the latest community decisions.')
        print('Continue with the manual role and upload checks in README.txt.')

if __name__=='__main__':main()
