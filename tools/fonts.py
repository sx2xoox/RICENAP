"""글꼴 파일 다시 만들기: 이 폴더에서
  npm i @fontsource/bagel-fat-one pretendard && pip install fonttools brotli && python3 fonts.py
"""
import re,subprocess,glob,os,shutil,sys
from fontTools.ttLib import TTFont
R='../'; F=R+'assets/fonts/'
txt=open(R+'index.html').read()+open(R+'main.js').read(); used=set(c for c in txt if ord(c)>126)|set(chr(i) for i in range(32,127))|set('…·→“”‘’')
rng=lambda s: ','.join('U+%X'%ord(c) for c in sorted(s))
css=['/* 화면에 쓰인 글자만 담은 core 파일을 먼저 쓰고, 문구를 바꿔 새 글자가 나오면 전체 파일을 받는다. 다시 만들 때: tools/fonts.py */']
V='node_modules/pretendard/dist/web/variable/woff2/PretendardVariable.woff2'
open('u.txt','w').write(''.join(sorted(used)))
subprocess.run(['pyftsubset',V,'--text-file=u.txt','--flavor=woff2','--layout-features=*','--output-file='+F+'body-core.woff2'],check=True)
shutil.copy(V,F+'body-full.woff2')
css.append("@font-face{font-family:'Pretendard Variable';font-weight:45 920;font-display:swap;src:url(body-full.woff2) format('woff2')}")
css.append("@font-face{font-family:'Pretendard Variable';font-weight:45 920;font-display:swap;src:url(body-core.woff2) format('woff2');unicode-range:%s}"%rng(used))
# Bagel Fat One: fontsource split files, keep their unicode-range
src=open('node_modules/@fontsource/bagel-fat-one/400.css').read(); 
for m in re.finditer(r'@font-face\s*{(.*?)}',src,re.S):
    b=m.group(1); fn=re.search(r'files/([\w\-]+\.woff2)',b).group(1); ur=re.search(r'unicode-range:\s*([^;]+)',b).group(1).strip()
    shutil.copy('node_modules/@fontsource/bagel-fat-one/files/'+fn,F+'head-'+fn.replace('bagel-fat-one-','').replace('-400-normal','')); 
    css.append("@font-face{font-family:'Bagel Fat One';font-display:swap;src:url(head-%s) format('woff2');unicode-range:%s}"%(fn.replace('bagel-fat-one-','').replace('-400-normal',''),ur.replace(' ','')))
open(F+'fonts.css','w').write('\n'.join(css)+'\n')
