"""Run with: python preview.py. This preview does not connect to a database."""
from copy import deepcopy
from flask import Flask, Blueprint, abort, render_template, request, url_for
from preview_data import SAMPLE_ITEMS, SAMPLE_COMMENTS, SAMPLE_DECISIONS, SAMPLE_REQUESTS


def create_preview_app():
    app=Flask(__name__, template_folder='project/templates', static_folder='project/static')
    app.config['DEBUG']=False
    main=Blueprint('main',__name__)

    @app.context_processor
    def preview_context():
        return {'preview_mode':True,
                'viewer':{'authenticated':True,'display_name':'Demo Reviewer','role':'Design preview','can_assess':True},
                'links':{'assessments':url_for('main.assessment',item_id=5)}}

    def item_copy(item_id):
        if item_id not in SAMPLE_ITEMS:
            abort(404)
        item=deepcopy(SAMPLE_ITEMS[item_id])
        if item.get('image_file'):
            item['image_url']=url_for('static',filename='img/'+item.pop('image_file'))
        return item

    @main.route('/')
    def index():
        filters={name:request.args.get(name,'') for name in ('search','collection','community','access','format_name')}
        items=[item_copy(i) for i in (14,3)]
        items=[i for i in items if
               (not filters['search'] or filters['search'].casefold() in (i['title']+' '+i['collectionTitle']+' '+i['format']).casefold())
               and (not filters['collection'] or filters['collection']==str(i['collectionID']))
               and (not filters['community'] or any(str(c['communityID'])==filters['community'] for c in i['communities']))
               and (not filters['access'] or filters['access']==str(i['statusID']))
               and (not filters['format_name'] or filters['format_name']==i['format'])]
        options={'collections':[{'collectionID':10,'title':'Educational Materials'},{'collectionID':1,'title':'Field Recordings'}],
                 'communities':[{'communityID':3,'name':'Community C'},{'communityID':4,'name':'Community D'}],
                 'formats':['Programme','Sound recording'],'statuses':[(2,'Public'),(3,'Restricted')]}
        return render_template('index.html',items=items,filters=filters,filter_options=options)

    @main.route('/items/<int:item_id>')
    def item_details(item_id):
        item=item_copy(item_id)
        if item['statusID']==1:
            abort(404)
        return render_template('item-details.html',item=item,
            permissions={'can_view_full':item['statusID']==2,'can_request':item['statusID']==3,'can_assess':False},
            actions={})

    @main.route('/items/<int:item_id>/assessment')
    def assessment(item_id):
        item=item_copy(item_id)
        if item_id!=5:
            abort(404)
        selected=request.args.get('community_id','5')
        community=next((c for c in item['communities'] if str(c['communityID'])==selected),None)
        if not community:
            abort(404)
        return render_template('item-assessment.html',item=item,comments=SAMPLE_COMMENTS,
            decisions=SAMPLE_DECISIONS,access_requests=SAMPLE_REQUESTS,
            review_communities=item['communities'],metadata_community=community,
            permissions=dict.fromkeys(['can_assess','can_comment','can_edit_metadata','can_decide',
                                       'can_view_requests','can_decide_requests'],True),actions={})

    app.register_blueprint(main)
    return app

if __name__=='__main__':
    create_preview_app().run(port=5003,debug=False)
