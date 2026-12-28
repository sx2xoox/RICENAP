# 가장 빠르게 움직이는 구간의 1/4 지점 장면. main.js의 beats와 같아야 한다
QUARTERS=[a+.5*k for a,n in ((15.75,16),(48.75,4),(56.75,2),(58.75,2),(60.25,4)) for k in range(n)]
def quarter(f): return '%03d%s'%(int(f),{.25:'d',.75:'q'}[f%1])   # 이름순: 012, 012d, 012h, 012q
