"""글꼴 파일 다시 만들기: 이 폴더에서
  npm i @fontsource/bagel-fat-one pretendard && pip install fonttools brotli && python3 fonts.py
"""
import re,subprocess,glob,os,shutil,sys
from fontTools.ttLib import TTFont
def head_core(F, used):
    from fontTools import subset, merge
    import tempfile
    parts, tmp, got = [], tempfile.mkdtemp(), set()
    for f in sorted(glob.glob(F + 'head-*.woff2')):
        if 'core' in f: continue
        ft = TTFont(f); has = {c for c in used if ord(c) in ft.getBestCmap()} - got
        if not has: continue
        got |= has; s = subset.Subsetter(subset.Options(layout_features=[], hinting=False)); s.populate(text=''.join(has)); s.subset(ft); ft.flavor = None
        parts.append(f'{tmp}/{len(parts)}.ttf'); ft.save(parts[-1])
    m = merge.Merger().merge(parts); m.flavor = 'woff2'; m.save(F + 'head-core.woff2')
    css = [l for l in open(F + 'fonts.css').read().strip().split('\n') if 'head-core' not in l]
    css.append("@font-face{font-family:'Bagel Fat One';font-display:swap;src:url(head-core.woff2) format('woff2');unicode-range:%s}" % ','.join('U+%X' % ord(c) for c in sorted(got)))
    open(F + 'fonts.css', 'w').write('\n'.join(css) + '\n'); print('head-core', len(got), os.path.getsize(F + 'head-core.woff2'))
R='../'; F=R+'assets/fonts/'
txt=''.join(open(R+f).read() for f in ('index.html','main.js','combo.js','lounge.js')); used=set(c for c in txt if ord(c)>126)|set(chr(i) for i in range(32,127))|set('…·→“”‘’\u00a0')
rng=lambda s: ','.join('U+%X'%ord(c) for c in sorted(s))
css=['/* 화면에 쓰인 글자만 담은 core 파일을 먼저 쓰고, 문구를 바꿔 새 글자가 나오면 전체 파일을 받는다. 다시 만들 때: tools/fonts.py */']
V='node_modules/pretendard/dist/web/variable/woff2/PretendardVariable.woff2'
open('u.txt','w').write(''.join(sorted(used)))
subprocess.run(['pyftsubset',V,'--text-file=u.txt','--flavor=woff2','--layout-features=*','--output-file='+F+'body-core.woff2'],check=True)
shutil.copy(V,F+'body-full.woff2')
css.append("@font-face{font-family:'Pretendard Variable';font-weight:45 920;font-display:swap;src:url(body-full.woff2) format('woff2')}")
css.append("@font-face{font-family:'Pretendard Variable';font-weight:45 920;font-display:swap;src:url(body-core.woff2) format('woff2');unicode-range:%s}"%rng(used))
# 방문자가 직접 쓴 글에는 이 이름을 쓴다. 없는 글자는 2MB를 받지 않고 기기 글꼴로 나온다
css.append("@font-face{font-family:'Pretendard Core';font-weight:45 920;font-display:swap;src:url(body-core.woff2) format('woff2');unicode-range:%s}"%rng(used))
# Bagel Fat One: fontsource split files, keep their unicode-range
src=open('node_modules/@fontsource/bagel-fat-one/400.css').read(); 
for m in re.finditer(r'@font-face\s*{(.*?)}',src,re.S):
    b=m.group(1); fn=re.search(r'files/([\w\-]+\.woff2)',b).group(1); ur=re.search(r'unicode-range:\s*([^;]+)',b).group(1).strip()
    shutil.copy('node_modules/@fontsource/bagel-fat-one/files/'+fn,F+'head-'+fn.replace('bagel-fat-one-','').replace('-400-normal','')); 
    css.append("@font-face{font-family:'Bagel Fat One';font-display:swap;src:url(head-%s) format('woff2');unicode-range:%s}"%(fn.replace('bagel-fat-one-','').replace('-400-normal',''),ur.replace(' ','')))
open(F+'fonts.css','w').write('\n'.join(css)+'\n')
# 화면에 쓰인 제목 글자는 조각 여러 개 대신 파일 하나(head-core)로 받는다
head_core(F, used)
