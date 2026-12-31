# 장면 만드는 스크립트

첫 장면과 돌려 보기 그림은 Blender를 파이썬 모듈로 불러서 렌더링합니다. 외부 3D 파일이나 사진은 쓰지 않습니다.

```
python3 -m venv v && v/bin/pip install bpy pillow scipy opencv-python-headless
v/bin/python batch.py          # final/f*.png 198장, r*.png 48장 (4코어에서 약 2시간)
v/bin/python batch_food.py 0 1 # 음식 구간만 다시 (4코어에서 약 2시간)
v/bin/python batch_egg.py      # 계란만 바꿨을 때: 계란 둘레만 다시 뽑아 eggf/에 저장 (약 15분)
v/bin/python combo.py          # 조합기 파츠 c-*.png 13장
EYES=0 v/bin/python extras.py sleep   # 눈 감은 모습. EYES=0이면 눈동자 자리까지 털을 채운다
v/bin/python ricepile.py       # 재료 확대 "밥": 밥알을 실제로 떨어뜨려 쌓는다
v/bin/python extras.py egg
v/bin/python extras.py gim     # 재료 확대
v/bin/python build.py          # 그림자를 다듬고 assets 폴더에 webp로 저장
v/bin/python flow.py           # 장면 사이 움직임 지도(assets/flow). 장면이 바뀌면 꼭 다시 만들기
```

- `rn.py` 몸 모양(밥더미, 삼각형, 인형), 털, 재질 도구
- `scene.py` 밥알과 김, `scene2.py` 계란, 팔다리, 얼굴
- `main.py` 빛, 카메라, 시간표(`pose` 함수에서 각 동작이 시작하고 끝나는 때를 정합니다)
- `cut.py` 캐릭터 시트에서 김 벗기기용 그림 잘라 내기(`full.png`, `bare.png` 필요)
