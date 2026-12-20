from types import SimpleNamespace
import pytest
from app.api.models import AnalysisRequest
from app.counting.engine import Counter
from evaluate import score


def gate(a=(.2,.5), b=(.8,.5), entry="left", size=1000):
    line = AnalysisRequest(start=dict(zip("xy", a)), end=dict(zip("xy", b)), entry=entry)
    return Counter(line, size+1, size+1)


def person(y, ident=1, x=500, scale=1):
    return SimpleNamespace(track_id=ident, confidence=.8,
                           bounding_box=((x-5)*scale, (y-40)*scale, (x+5)*scale, y*scale))


@pytest.mark.parametrize("path,expected", [
    ([600,400],"I"), ([400,600],"O"), ([600,400,600],"IO"),
    ([600,400,600,400],"IOI"), ([600,499,560],""),
    ([600,550,580],""), ([500]*30,""), ([550]+[494,506]*20,""),
    ([625,375],"I"), (range(550,440,-1),"I"),
    ([600,None,None,400],"I"), ([600,None,600],""),
    ([500,501,450],""), ([600]+[None]*20+[400],""),
    ([600,400]+[400]*80,"I"), ([600,400,None,400],"I"),
    ([600,500,500,490,489],"I"), ([950,60],""),
    ([600,495,None,498,520],""), ([600,500,None],"")
])
@pytest.mark.parametrize("fps",[10,15,24,25,30,60])
def test_paths(path, expected, fps):
    c = gate()
    for i,y in enumerate(path):
        t = i/fps
        if len(path)==22:
            t = i*.1
        c.update(i,t,[] if y is None else [person(y)])
        c.update(i,t,[person(450),person(600)])
    assert "".join(e["direction"][0] for e in c.events)==expected
    assert (c.ins,c.outs)==(expected.count("I"),expected.count("O"))
    for n,e in enumerate(c.events,1):
        assert e["track_id"]==1 and e["event_id"]==n==e["in_total"]+e["out_total"]
        assert e["intersection_point"] == pytest.approx((500,500))
        assert e["estimated_seconds"] <= e["timestamp_seconds"] == e["frame_index"]/fps


@pytest.mark.parametrize("starts",[(600,600),(400,400),(600,400),(600,600,600)])
@pytest.mark.parametrize("scale",[.36,1,1.92])
def test_groups_and_reset(starts, scale):
    for _ in range(2):
        c=gate(size=int(1000*scale))
        assert not c.events
        for i in (0,1):
            c.update(i,i*.1,[person(1000-y if i else y,k,500+k,scale)
                             for k,y in enumerate(starts,1)])
        assert (c.ins,c.outs)==(starts.count(600),starts.count(400))
        assert [e["track_id"] for e in c.events]==list(range(1,len(starts)+1))
        assert all(e["estimated_seconds"]==.05 for e in c.events)


def test_outside_parallel_then_endpoint():
    c=gate()
    for i,(x,y) in enumerate([(100,600),(100,500),(100,400),(200,400),(200,600)]):
        c.update(i,i*.1,[person(y,x=x)])
        assert len(c.events)==int(i==4)
    assert c.outs==1


@pytest.mark.parametrize("a,b", [((.5,.1),(.5,.9)),((.1,.1),(.9,.9))])
@pytest.mark.parametrize("entry",["left","right"])
def test_direction(a,b,entry):
    c=gate(a,b,entry)
    for i,x in enumerate([400,500,600]):
        c.update(i,i*.1,[person(500,x=x)])
    assert [e["direction"] for e in c.events]==["IN" if entry=="left" else "OUT"]


@pytest.mark.parametrize("a",[(.8,.5),(float("nan"),0),(1.2,0),(-1,0),(0,float("inf"))])
def test_invalid(a):
    with pytest.raises(ValueError):
        gate(a=a)


def test_no_merge_and_expiry():
    c=gate()
    c.update(0,0,[person(600),person(600,2)])
    c.update(1,.1,[person(400,3)])
    assert not c.events and c.active[3].side==-1
    c.update(2,1,[])
    assert not c.active


def test_one_to_one():
    events=[dict(estimated_seconds=1,direction="IN")]*3
    result=score([[1,"IN"],[1,"IN"],[1,"OUT"]],events)
    assert result["matched"]==2 and result["fp"]==result["fn"]==1


def test_tall_box_stride_then_sustained_crossing():
    c = gate()
    for i, y in enumerate([570, 485, 530, 485, 482, 480]):
        p = person(y)
        p.bounding_box = (450, y-400, 550, y)
        c.update(i, i/60, [p])
        assert c.ins == int(i == 5)
        assert c.outs == 0


@pytest.mark.parametrize("sign", [1, -1])
@pytest.mark.parametrize("offsets,expected", [
    ([-50, -5, 6, 8, 11], 1), ([-50, 0, 0], 0), ([-50, 8, -12], 0),
    ([-50, 11, None], 0), ([0, 8, 11], 0), ([-50, 6, None, None], 0),
    ([-50, 8, 9], 0), ([-50, 11, 0], 0)
])
def test_last_clear_frame(sign, offsets, expected):
    c=gate()
    for i, delta in enumerate(offsets):
        rows=[]
        if delta is not None:
            y=500+sign*delta
            p=person(y)
            p.bounding_box=(450,y-350,550,y)
            rows.append(p)
        c.update(i,i/30,rows)
    first=c.result(1)
    assert first == c.result(1) and len(c.events)==expected
    if expected:
        assert c.events[0]["direction"]==("OUT" if sign==1 else "IN")
        assert c.events[0]["frame_index"]==len(offsets)-1


def test_shallow_reversal_then_clear_return():
    c=gate()
    for i,y in enumerate([560,440,515,516,443,560]):
        p=person(y)
        p.bounding_box=(450,y-300,550,y)
        c.update(i,i/30,[p])
    assert [e["frame_index"] for e in c.events]==[1,5]


def test_invalid_samples():
    c=gate()
    c.update(0,0,[person(600)])
    c.update(1,.1,[person(float("nan")), person(400,float("inf"))])
    assert not c.events and list(c.active)==[1]
