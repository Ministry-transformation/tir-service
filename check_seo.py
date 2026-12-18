from pathlib import Path
import json,re,tempfile
from prepare_search_release import prepare
from reading import BASE,plain
from collections import Counter

def audit():
    pages=list(Path('.').rglob('index.html'))
    titles,heads,descs=set(),set(),set()
    counts=Counter()
    for path in pages:
        s=path.read_text('utf8')
        assert s.count('application/ld+json')==s.count('rel="canonical"')==1,path
        assert 'noindex' in s
        data=json.loads(re.search('application/ld\\+json">(.*?)</script>',s)[1])['@graph'][-1]
        assert data['url']==BASE+path.as_posix().removesuffix('index.html')
        assert data['headline']==plain(re.search('<h1>(.*?)</h1>',s)[1])
        assert data['name']==plain(re.search('<title>(.*?)</title>',s)[1])
        titles.add(data['name'])
        descs.add(data['description'])
        heads.add(data['headline'])
        counts[data['@type']]+=1
        if data.get('image'):
            assert Path(data['image'].removeprefix(BASE)).is_file()
        if 'mainEntity' in data and isinstance(data['mainEntity'],dict):
            counts[data['mainEntity']['@type']]+=1
        questions=data['mainEntity'] if data['@type']=='FAQPage' else data.get('hasPart',{}).get('mainEntity',[])
        for q in questions:
            answer=q['acceptedAnswer']['text']
            assert answer and answer in plain(s.split('<main')[-1]),path
        counts['answers']+=len(questions)
    assert len(pages)==len(titles)==len(heads)==len(descs)
    print(counts)
    with tempfile.TemporaryDirectory() as test:
        root=Path(test)
        for path in pages:
            target=root/path
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(path.read_bytes())
        prepare(root,dict(base_url='https://example.org',approved_routes=['/','/blog/']))
        for path in pages:
            s=(root/path).read_text('utf8')
            assert BASE not in s and s.count('rel="canonical"')==int(path.as_posix() in ['index.html','blog/index.html'])
if __name__=='__main__':
    audit()
