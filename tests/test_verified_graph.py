import pytest
from src.verified_graph import validate_verified
from algorithms.astar import search


def dataset():
    return {'mode':'VERIFIED_PEDESTRIAN','reviewed':True,
            'nodes':[{'id':'A','map_xy':[.1,.2],'source':'reviewed map'}, {'id':'B','map_xy':[.6,.7],'source':'reviewed map'}],
            'edges':[{'a':'A','b':'B','meters':23,'source':'survey','method':'wheel'}]}


def test_verified_valid():
    g, pos, names, edges = validate_verified(dataset())
    assert search(g, 'A', 'B')['cost'] == 23
    assert pos['B']==[.6,.7]


def test_review_required():
    data=dataset();data['reviewed']=False
    with pytest.raises(ValueError):validate_verified(data)


def test_missing_source_rejected():
    data=dataset();data['edges'][0].pop('source')
    with pytest.raises(ValueError):validate_verified(data)


def test_negative_or_zero_meters_rejected():
    data=dataset();data['edges'][0]['meters']=0
    with pytest.raises(ValueError):validate_verified(data)


def test_trace():
    r=search({'A':{'B':2},'B':{'A':2}},'A','B')
    assert r['explored']==len(r['trace'])==2
    assert all(abs(x['f']-x['g']-x['h'])<1e-9 for x in r['trace'])
