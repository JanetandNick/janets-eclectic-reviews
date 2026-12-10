import zipfile,sys
from xml.etree import ElementTree as ET
ns={'t':'urn:oasis:names:tc:opendocument:xmlns:text:1.0','d':'urn:oasis:names:tc:opendocument:xmlns:drawing:1.0','x':'http://www.w3.org/1999/xlink','o':'urn:oasis:names:tc:opendocument:xmlns:office:1.0'}
def txt(el):
    out=el.text or ''
    for c in el:
        tag=c.tag.split('}')[1]
        if tag=='s': out+=' '*int(c.get('{%s}c'%ns['t'],1))
        elif tag=='tab': out+='\t'
        elif tag=='line-break': out+='\n'
        elif tag=='frame':
            im=c.find('d:image',ns); out+='[IMG %s]'%(im.get('{%s}href'%ns['x']) if im is not None else c.get('{%s}name'%ns['d']))
        elif tag=='a': out+='[LINK %s|%s]'%(c.get('{%s}href'%ns['x']),txt(c))
        elif tag in('note','annotation'): pass
        else: out+=txt(c)
        out+=c.tail or ''
    return out
def paras(path):
    z=zipfile.ZipFile(path); root=ET.fromstring(z.read('content.xml'))
    body=root.find('o:body/o:text',ns); out=[]
    def walk(el):
        for c in el:
            tag=c.tag.split('}')[1]
            if tag in('p','h'): out.append((tag,txt(c)))
            elif tag in('list','list-item','section','table','table-row','table-cell'): walk(c)
    walk(body); return out, [n for n in z.namelist() if n.startswith('Pictures')]
if __name__=='__main__':
    ps,pics=paras(sys.argv[1]); print('PICS',pics)
    for i,(tag,t) in enumerate(ps):
        if t.strip(): print(f'{i}{"H" if tag=="h" else ""}| {t}')
