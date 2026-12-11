"""Fictional records for layout review only. No SQL, accounts or stored changes."""
SAMPLE_ITEMS = {
    14: {'itemID':14,'collectionID':10,'title':'Workshop programme','statusID':2,
         'collectionTitle':'Educational Materials','format':'Programme','creator':'Fictional library events team',
         'year':2024,'circa':False,'description':'A fictional workshop programme prepared as a teaching example.',
         'image_file':'sample-programme.png','image_alt':'Original blue and lime typographic workshop programme',
         'image_caption':'Original illustrative layout for this prototype; not a reproduction of cultural collection material.',
         'communities':[{'communityID':3,'name':'Community C','traditionalName':None,
                         'communityDescription':'Fictional teaching guidance: check permissions before reuse.'}],
         'protocols':[{'label':'Attribution required','description':'Credit the relevant community when permitted use is agreed.'}]},
    3: {'itemID':3,'collectionID':1,'title':'Ceremony recording','statusID':3,'collectionTitle':'Field Recordings',
        'format':'Sound recording','creator':'Fictional example','year':1962,'circa':False,
        'description':'INTERNAL_ONLY_SENTINEL: fictional restricted description for testing; not public content.',
        'communities':[{'communityID':4,'name':'Community D','traditionalName':None,
                        'communityDescription':'INTERNAL_ONLY_SENTINEL: restricted consultation guidance.'}],
        'protocols':[{'label':'Community consultation required','description':'Internal teaching example awaiting agreement.'}]},
    5: {'itemID':5,'collectionID':2,'title':'Photograph, family group','statusID':1,'collectionTitle':'Photographic Collection',
        'format':'Photograph','creator':None,'year':1948,'circa':False,
        'description':'Fictional teaching record awaiting a description and appropriate cultural guidance.',
        'communities':[{'communityID':5,'name':'Community E','traditionalName':None,
                        'communityDescription':'Fictional teaching guidance awaiting community confirmation.'},
                       {'communityID':6,'name':'Community F','traditionalName':None,
                        'communityDescription':'Further consultation is required before public release.'}],
        'protocols':[{'label':'Contains people who have died','description':'Check the appropriate cultural conditions before display.'}]}
}
SAMPLE_COMMENTS=[{'author_name':'Demo Reviewer','postedAt':'2 November 2026, 9:00 am AEST',
                 'community_name':'Community E','body':'Review the proposed description with the relevant communities before deciding.'}]
SAMPLE_DECISIONS=[{'community_name':'Community E','reviewer_name':'Demo Reviewer','outcomeStatusID':1,
                  'date':'2 November 2026, 9:15 am AEST','notes':'Consultation remains open. Keep the content under review.'}]
SAMPLE_REQUESTS=[{'requestID':3,'requester_name':'Demo Visitor','requester_email':'visitor@example.test',
                  'statement':'Request access for a class research project.','requestedAt':'3 November 2026, 10:00 am AEST',
                  'status_label':'Pending'}]
