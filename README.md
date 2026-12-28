# RICENAP

RICENAP 브랜드 홍보 웹사이트입니다. 스크롤하면 밥, 김, 계란이 삼각김밥으로 뭉쳐지고 RICENAP 캐릭터가 됩니다.

빌드 과정이 없는 정적 사이트입니다. `index.html`을 브라우저로 열면 바로 볼 수 있습니다. 다만 파일로 바로 열면 사이 장면을 이어 그리는 기능이 꺼져 조금 끊겨 보입니다. 제대로 보려면 `python3 -m http.server`로 띄우세요.

## 구성

| 위치 | 내용 |
| --- | --- |
| `index.html` | 화면 구조와 모든 문구 |
| `style.css` | 색, 글자, 배치. 브랜드 색은 맨 위 `:root`에 모여 있습니다 |
| `main.js` | 스크롤 장면(속도는 `PACE`), 장면 버튼, 돌려 보기, 김 벗기기, 캐릭터 누르기(말풍선 문구는 `lines`), 메뉴 |
| `assets/scene/d`, `m` | 첫 장면 176장. `d`는 컴퓨터용 1000px, `m`은 휴대폰용 640px |
| `assets/spin` | 돌려 보기 48장(7.5도 간격) |
| `assets/flow` | 장면 사이를 이어 그리는 데 쓰는 움직임 지도(`tools/scene/flow.py`) |
| `assets/stills` | 재료 확대 사진, 잠든 모습, 캐릭터 시트에서 잘라 낸 그림 |
| `tools/scene` | 장면을 만든 3D 스크립트(Blender) |

## 문구 바꾸기

문구는 `index.html`에서 바로 고치면 됩니다. 지금 문구는 임시로 쓴 것입니다.
글꼴은 화면에 쓰인 글자만 담은 작은 파일을 먼저 쓰고, 새 글자가 나오면 전체 글꼴 파일을 자동으로 받습니다.

## 장면 다시 만들기

`tools/scene/README.md`를 참고하세요.

## 글꼴

Bagel Fat One, Pretendard. 둘 다 SIL Open Font License 1.1이며 원문은 `assets/fonts`에 있습니다.
