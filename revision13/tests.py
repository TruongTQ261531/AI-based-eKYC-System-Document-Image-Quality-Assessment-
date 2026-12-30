from stats13 import *
from baselines import *
import unittest
import tempfile
from zipfile import ZipFile
sys.path[:0]=[str(HERE.parent/'audit_s21_human'),str(HERE.parent/'idnet_eval'),str(HERE.parent/'optional/idnet_eval')]
import compute_iaa as iaa
import check_agreement as audit
from unittest.mock import patch
import evaluate as idnet
from schedule import solve
from analyze import engine_prefixes


class Tests(unittest.TestCase):
    def test_annotations(self):
        self.assertEqual(iaa.distance('A123','a123'),1)
        self.assertAlmostEqual(iaa.compare(['AB','BC'],['AB','BD'])['cer'],.25)
        self.assertIsNone(iaa.compare(['AB'],['AB'])['kappa'])
        with self.assertRaises(ValueError):
            iaa.load(HERE.parent/'audit_s21_human/annotator_A.csv')

    def test_reported_agreement(self):
        result = audit.published()
        self.assertEqual(result["n"], len(iaa.IDS))
        self.assertEqual(result["A_to_B"]["exact"], 1 - result["A_to_B"]["different"]/result["n"])

    def test_private_order(self):
        values = [f"Mock-{i:02}" for i in audit.TEST]
        order = list(reversed(audit.TEST))
        with patch.object(audit, "TEST_SHA256", audit.digest(values)):
            self.assertTrue(audit.matches(values[::-1], order))
            self.assertFalse(audit.matches(values, order))
            self.assertFalse(audit.matches(["changed"] + values[::-1][1:], order))
            for invalid in (order[:-1], [12] * 36, list(range(36))):
                with self.assertRaises(ValueError):
                    audit.matches(values, invalid)

    def test_geometry(self):
        import cv2
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'A.zip'
            img=np.full((60,120,3),173,np.uint8)
            with ZipFile(p,'w') as z:
                z.writestr('A/positive/0.png',cv2.imencode('.png',img)[1].tobytes())
                z.writestr('A/meta/A_original_annotation.json',json.dumps({'0.png':{'list_4d':dict(text='TEST83',bbox=[10,10,100,40])}}))
            with ZipFile(p) as z:
                k,n,e=idnet.sample(z,1)[0]
                self.assertTrue(idnet.region(z.read(n),e).size>0)
                with self.assertRaises(ValueError):idnet.sample(z,2)
        self.assertIsNone(idnet.identifier({'fake':{}}))

    def test_bootstrap(self):
        rng=np.random.default_rng(15)
        g=np.repeat(np.arange(20),6)
        y=rng.binomial(1,.25,len(g))
        x=rng.integers(0,6,len(g)).astype(float)
        w=rng.multinomial(20,[.05]*20,5000)
        b=idnet.bootstrap(g,y,x,w)
        self.assertEqual(b.shape,(5000,4))
        for i in range(30):
            rep=np.arange(len(g)).repeat(w[i,g])
            m=metrics(y[rep],x[rep])
            np.testing.assert_allclose(b[i],m['recall']+[m['ap']])

    def test_layouts(self):
        d=historical()
        self.assertEqual(d['v45']['ID_CARD_TD2_B']['double'],185)
        self.assertEqual(d['v56']['eight']['hits'],[23,15,18])
        self.assertAlmostEqual(d['v45']['all']['jack'][0]['lo'],-63.394525,5)

    def test_calibration(self):
        x=np.ones(500)
        y=np.ones(500,bool)
        self.assertEqual(threshold(x,y),1.)
        self.assertEqual(threshold(x,~y),2.)
        self.assertEqual(bound(x,~y,1),2.)
        self.assertFalse(conformal(x,~y,x).any())
        self.assertEqual(bound(x,y,9),.5)
        self.assertIsNone(risk(~y,y,np.repeat(np.arange(5),100))['risk'])

    def test_fusion(self):
        rng=np.random.default_rng(3)
        a=rng.normal(size=(100,11))
        a[:,5]=0
        m,s,b=fit(a,(a[:,0]>0).astype(int))
        self.assertTrue(b[1]>0 and s[5]==1)

    def test_scheduler(self):
        q=[x['primary'] for x in read(BASE/'results/doc_scores.json') if x['primary']['disagree']]
        expected=weights([z['old']['t4']*(1-z['new']['t4']) for z in q],101)
        for method in ['old','full','symmetric','cost']:
            streams=[[engine_prefixes(r[key]) for key in ('old','new')] for r in q]
            values,c=solve(streams,101,method,4.64)
            np.testing.assert_array_equal(values,expected)

    def test_model_free(self):
        self.assertEqual(len(set(read(HERE/'valid_pins.json'))),1800)
        self.assertFalse(set(read(BASE/'images.json')) & set(read(HERE/'valid_pins.json')))


    def test_weights_tied_boundary(self):
        def single(x):
            yield 0.,1.,1
            yield x,x,3
        for p in ('full','old','symmetric','cost'):
            q=[[single(a),single(b)] for a,b in [(1,.5),(.5,0.),(.125,0.)]]
            w,_=solve(q,1,p,4.64)
            np.testing.assert_array_equal(w,[.5,.5,0.])

    def test_weighted(self):
        from diagnostics import h12
        a=h12()
        self.assertLess(a['old']['seconds'],a['online']['seconds'])
        self.assertGreater(sum(a['old']['calls']),sum(a['online']['calls']))
        self.assertAlmostEqual(a['trace']['crossover'],2.25)
        self.assertAlmostEqual(a['ratio'],4.63879753,7)

    def test_padding_triangle(self):
        from diagnostics import padding
        a=np.zeros((3,2,3,32,2))
        self.assertIsNone(padding(a)['M']['width']['quantiles'])
        a[0,0,0,2,1]=.5
        with self.assertRaises(AssertionError):padding(a)
        a[0,0,1,2,1]=.5
        self.assertEqual(sum(padding(a)['5']['width']['histogram']),1)

    def test_geometry_receipt(self):
        r=read(HERE/'warp.json')
        self.assertEqual(r['images'],r['identical_decodes'])
        self.assertEqual(r['identical_inverse_warps'],0)
        self.assertEqual(r['matches_to_synthetic_locked_forward'],dict(earlier_inverse=0,locked_inverse=48))
        self.assertEqual(r['historical_pixel_links_verified'],0)
        m=read(HERE/'models.json')
        self.assertLess(m['5']['bytes'],m['S']['bytes'])
        self.assertLess(m['S']['bytes'],m['M']['bytes'])
        self.assertEqual(m['S']['classes'],m['M']['classes'])
        self.assertNotIn(m['M']['sha256'],(HERE/'registries.csv').read_text().splitlines()[2])

    def test_precision_ties(self):
        a=metrics([1,0,1,0],[1,1,1,1])
        self.assertAlmostEqual(a['ap'],49/72)
        self.assertEqual(a['hits'],[.5,.5,.5])
        self.assertIsNone(metrics([0,0],[1,0])['ap'])

    def test_ratio_variance(self):
        m=np.ones(40,bool)
        g=np.repeat(np.arange(4),10)
        d=risk(m,g!=0,g)
        self.assertEqual(d['risk'],.25)
        self.assertAlmostEqual(d['deff'],40/3)

    def test_idnet_pipeline(self):
        rng=np.random.default_rng(8129)
        def fields():
            rows=[]
            for i in range(80):
                r=[]
                for k in range(4):
                    x=float(rng.uniform(.6,.95))
                    r.append(dict(ok=(i%4==k),conf=x,empty=False,ts=[x]*49,minimum=x,entropy=1-x,
                                  gini=1-x,margin=x,t4=x,geo=round(5*x)/5,base=.1,dt2=.3,dt4=.5,dg=.2))
                rows.append(dict(g=i//4,i=i,r=r,pairs=[[True,1.,0.]]*3))
            return rows
        train,test=fields(),fields()
        result=idnet.inference(train,test)
        for k in NAMES:
            t=result[k]
            self.assertEqual(t['test']['events'],20)
            self.assertEqual(t['intervals']['joint_minus_conf']['valid'],5000)
            self.assertEqual(len(t['intervals']['joint_t4']['jackknife']),4)
            if k!='45':
                self.assertEqual(t['calibration']['policies']['mondrian']['n'],0)
        json.dumps(result,default=lambda x:x.item(),allow_nan=False)

    def test_transfer_groups(self):
        from strata import panels
        values=list(panels())
        self.assertEqual(len(values),24)
        self.assertEqual(sum(r[2] for r in values if r[3]=='Raw'),40)
        self.assertEqual(max(float(r[9]) for r in values if r[1]=='PP upgrades' and r[3]=='Raw'), max(float(r[9]) for r in values if r[1]=='PP upgrades' and r[3]=='Raw' and r[0].startswith('M519')))
        for row in values:
            if row[1]=='Large losses' and row[3]=='Guarded':
                self.assertEqual(row[4:],[4,'0.00','---']*2)

    def test_observed_padding(self):
        d=read(HERE/'diagnostics.json')
        for engine in ['5','M']:
            for corpus in ('midv','doc'):
                r=d[corpus][engine]['batch']
                self.assertEqual((r['strings'],r['changed']),(0,0))
                forced=d['wide_'+corpus][engine]
                self.assertEqual(forced['width'],forced['batch'])
                self.assertEqual(forced['residual']['changed'],0)
                self.assertEqual(forced['residual']['strings'],0)
            self.assertEqual(d['wide_midv'][engine]['width']['changed'],19)
            self.assertEqual(d['wide_doc'][engine]['width']['strings'],3)
        self.assertEqual([d['wide_doc'][e]['width']['changed'] for e in ['5','M']],[23,17])

    def test_text_claims(self):
        c=read(HERE/'comparisons.json')
        s=c['5M']['calibration']['policies']
        self.assertEqual([round(100*s[k]['risk'],2) for k in ('raw','temp','step')],[4.33,4.05,10.31])
        self.assertEqual([round(100*s[k]['coverage'],2) for k in ('raw','temp')],[53.89,13.72])
        self.assertEqual(round(s['split_layout_error']['deff'],2),13.23)
        self.assertEqual((s['split_layout_error']['n'],s['split_layout_error']['errors']),(596,14))
        self.assertTrue(c['5M']['test']['rules']['joint_geo']['hits'][1]<c['5M']['test']['rules']['entropy']['hits'][1])

    def test_pinned_idnet_catalog(self):
        import io
        from unittest.mock import patch
        def lookup(url,timeout):
            rec=url.split('/')[-1]
            files=[{'key':c+'.zip','size':123,'checksum':'md5:'+'0'*32} for c in idnet.RECORDS[rec].split()]
            return io.BytesIO(json.dumps(dict(id=rec,metadata={'title':'ID-Net v2'},files=files)).encode())
        with patch('urllib.request.urlopen',side_effect=lookup):
            files=idnet.catalog()
            self.assertEqual(set(files),set(idnet.CODES))
            self.assertEqual(len(files),20)
            for c in ['SRB','AZE']:self.assertEqual(files[c][0],'13852263')
        with patch('urllib.request.urlopen',return_value=io.BytesIO(b'{"id":1,"metadata":{"title":"unrelated"}}')):
            with self.assertRaises(ValueError):idnet.catalog()

    def test_s33_grid(self):
        import temperature as wide
        np.testing.assert_array_equal(wide.GRID[wide.OLD], TEMP)
        self.assertEqual((len(wide.GRID),wide.GRID[-1]),(39,10.0))
        # Desirable confidence grows with T for the artificial positive row
        # and falls for the negative. The optimum must reach beyond 3.
        asc = np.linspace(.1,.4,39)
        half = np.stack((asc,asc[::-1]))
        selected, losses = wide.fit((half,half),np.array([True,False]))
        self.assertEqual(selected,[(38,38),(38,38)])
        self.assertEqual(losses.shape,(39,39))

    def test_s30_shift(self):
        rows=read(HERE/'layouts.json')['v56']
        gap=lambda x:(np.array(x['hits'][0])-x['hits'][1:])/x['events']
        np.testing.assert_allclose(100*(gap(rows['eight'])-gap(rows['all'])),[18.71,22.66],atol=.005)
        d=read(HERE/'diagnostics.json')['scheduler']
        self.assertEqual([round(d[k]['median'],1) for k in ('cost','symmetric','old')],[1244.3,1606.1,1535.8])

    def test_paper_layout_qualifications(self):
        layout=read(HERE/'layouts.json')
        exact=[('v45','all',103,[26,44,45]),('v45','eight',66,[23,27,31]),
               ('v56','all',101,[25,26,31]),('v56','eight',62,[23,15,18])]
        for code,panel,k,hits in exact:
            x=layout[code][panel]
            self.assertEqual((x['k'],x['hits']),(k,hits))
            for j in x['jack']:self.assertLess(j['lo'],0);self.assertGreater(j['hi'],0)
        d=read(HERE/'diagnostics.json')['scheduler']
        self.assertEqual([round(d[k]['median']) for k in ('cost','old','symmetric')],[1244,1536,1606])
        self.assertEqual([d[k]['calls'][0][1] for k in ('symmetric','cost')],[4358,3054])


    def test_tie_expectation_exhaustive(self):
        from itertools import permutations,product
        y=np.array([0,1,1,0,1,0,0])
        exact=[]
        for a,b in product(permutations(range(3)),permutations(range(4,7))):
            truth=y[list(a)+[3]+list(b)]
            exact.append((truth.cumsum()/np.arange(1,8))@truth/truth.sum())
        self.assertAlmostEqual(metrics(y,[3,3,3,2,1,1,1])['ap'],np.mean(exact),14)
        self.assertIsNone(metrics([0,0],[1,1])['ap'])

    def test_expected_ap_and_ordering(self):
        s=read(HERE/'sensitivity.json')['ranking']
        original=read(HERE/'comparisons.json')
        for key,item in s.items():
            for name,(previous,now) in item['aps'].items():
                if name!='joint_t2':
                    self.assertEqual(now,original[key]['test']['rules'][name]['ap'])
        self.assertEqual([v['flips'] for v in s.values()],
                         [[['t4','joint_geo']],[],[['joint_geo','joint_t4']]])

    def test_feature_settings(self):
        from sensitivity import PENALTIES,FEATURES
        s=read(HERE/'sensitivity.json')['ranking']
        self.assertEqual(FEATURES['4'],[0,3,8,9])
        for key,v in s.items():
            fits=v['fits']
            self.assertEqual([x['rank'] for x in fits.values()],[10,10,4])
            self.assertEqual(fits['10']['fixed']['hits'][1],fits['11']['fixed']['hits'][1])
            for spec,x in fits.items():
                self.assertEqual(x['selected'],PENALTIES[np.argmin(x['cv_losses'])])
                self.assertEqual(round(x['epv']*int(spec)),dict(zip(NAMES,[105,33,47]))[key])

    def test_no_test_label_in_tuning(self):
        import sensitivity
        groups=np.repeat(np.arange(9),4)
        x=np.arange(36,dtype=float)[:,None]
        y=np.tile([0,1,1,0],9)
        seen=[]
        def capture(a,b,c):
            seen.append((c,set(groups)-set(groups[a[:,0].astype(int)])))
            self.assertEqual(len(a),32)
            return fit(a,b,c)
        with patch.object(sensitivity,'fit',capture):
            sensitivity.choose(x,y,groups)
        self.assertEqual(seen,[(c,{g}) for c in sensitivity.PENALTIES for g in range(9)])

    def test_eight_layout_rankings(self):
        s=read(HERE/'sensitivity.json')['ranking']
        for k,expected in zip(NAMES,[(329,83,66),(283,20,57),(309,48,62)]):
            a=s[k]['eight']
            self.assertEqual((a['q'],a['events'],a['budgets'][1]),expected)
        r=s['5S']['eight']['rules']
        self.assertEqual([r[k]['hits'][1] for k in ('conf','entropy','joint_t4','fusion','joint_geo')],
                         [2,2,4,10,4.625])

    def test_eight_layout_risk(self):
        s=read(HERE/'sensitivity.json')['admission']
        for k,expected in zip(('Small','Medium'),[2.22,1.71]):
            for mode in ('test_only','both'):
                a=s[k][mode]
                self.assertEqual(len(a),11)
                self.assertEqual(round(a['split_layout_error']['deff'],2),expected)
                for rule,v in a.items():
                    self.assertEqual(v['coverage'],v['n']/1600)
                    if v['n']:self.assertAlmostEqual(v['risk'],v['errors']/v['n'],7)
                    if rule.startswith('wide'):self.assertGreater(v['risk'],.05)

    def test_combined_audit(self):
        with tempfile.TemporaryDirectory() as work:
            t,c=Path(work)/'test',Path(work)/'cal'
            for p,indices,ids,suffix in [(t,range(12,48),iaa.IDS,''),(c,range(12),iaa.CAL_IDS,'_cal')]:
                p.mkdir()
                order=list(reversed(indices))
                (p/'private_order.json').write_text(json.dumps(order))
                for name in 'AB':
                    (p/f'annotator_{name}{suffix}.csv').write_text(
                        'blind_id,transcription\n'+''.join(f'{i},sample-{j}\n' for i,j in zip(ids,order)))
            self.assertEqual(iaa.evaluate(t)['n'],36)
            a=iaa.evaluate(t,calibration=c)
            self.assertEqual(a['calibration']['n'],12)
            self.assertEqual(a['combined']['n'],48)
            self.assertEqual(a['combined']['A_to_B']['exact'],1.)
            self.assertFalse(a['A_reference_exact_all'])
            self.assertNotIn('sample-',json.dumps(a))
            (c/'private_order.json').write_text(json.dumps([0]*12))
            with self.assertRaises(ValueError):iaa.evaluate(t,calibration=c)

    def test_numeric_only(self):
        sys.path.insert(0,str(HERE.parent/'tools'))
        import export_private_numeric_only as ex
        for x in (True,{},'private/file.jpg',b'PNG',float('nan'),-1e-9,1.1,float('inf')):
            with self.assertRaises(ValueError):ex.check_tree([[],[x]])
        d=[1e-7]*106+[0.]*3182
        self.assertEqual(ex.differences(d),[1e-7]*106)
        self.assertEqual(ex.differences([[x,0.] for x in d]),[1e-7]*106)
        for rows in (d[:-1],d+[1.],d[1:]+[0.],[[0.,1.]]+d[1:]):
            with self.assertRaises(ValueError):ex.differences(rows)
        panels=[[[] for _ in ex.READERS] for _ in ex.PANELS]
        scores=[[[0.]*20+[cut]*40,[1.]*40] for cut in (0.8693748584397717,0.9018063934947688)]
        self.assertEqual(ex.validate([scores,d[:106],panels]),0)
        scores[1][0][20]=.9
        with self.assertRaises(ValueError):ex.validate([scores,d[:106],panels])

    def test_s35_protocol(self):
        from sequential import orders,POLICIES
        from live_checks import summarize
        self.assertEqual(orders(),orders())
        self.assertEqual(len(orders()),3)
        for order in orders():
            self.assertCountEqual(order,POLICIES)
        self.assertEqual(summarize([1,9,2]),[2,1,9])
        for obs in [[1,2],[1,0,2],[1,2,np.nan]]:
            with self.assertRaises(AssertionError):summarize(obs)

    def test_s35_reject_tamper(self):
        from live_checks import benchmark
        host=read(HERE/'serial_host.json')
        runs=read(HERE/'serial_runs.json')
        with self.assertRaises(AssertionError):benchmark(host,runs[:-1])
        with self.assertRaises(AssertionError):benchmark(dict(host,lanes=2),runs)
        runs[0]['weights'][0]+=.01
        with self.assertRaises(AssertionError):benchmark(host,runs)
        runs[0]['calls'][1]-=1
        runs[0]['weights'][0]-=.01
        with self.assertRaises(AssertionError):benchmark(host,runs)

    def test_t2_coverage(self):
        from live_checks import depth_report
        small=read(HERE/'small_depth.json')
        data=depth_report(small)
        self.assertEqual(len(small),476)
        self.assertTrue(all(0<=v['ap']<=1 for v in data['scores']['5S'].values()))
        with self.assertRaises(AssertionError):depth_report(small[::-1])


if __name__=='__main__':unittest.main()
