# ai

지산스퀘어 매물 홍보 영상 작업 모음

- `videos/G0000130/`: 매물 G0000130 영상. **최종본은 `G0000130_reels_v5.mp4`**, 표지는 `G0000130_cover.png`
  - `G0000130_reels.mp4`, `G0000130_reels_v2.mp4`, `G0000130_reels_v3.mp4`, `G0000130_reels_v4.mp4`, `watermark_sample.mp4`는 이전 버전
- `videos/G0000133/`: 매물 G0000133 영상, 표지, 인스타 본문(`instagram.txt`)
- `videos/G0000127/`: 매물 G0000127 영상, 표지, 4:5 피드 이미지, 인스타 본문
- `listings/`: 매물별 자막, 장면, 정보 설정과 중개사무소 정보(`office.json`)
- `assets/`: 로고 (컬러, 워터마크용, 심볼 하얀 배경, 심볼 투명 배경)
- `scripts/make_reels.py`: 최종 영상과 표지를 다시 만드는 스크립트 (자막과 매물 정보는 `listings/`에서 수정)

```bash
python3 scripts/make_reels.py listings/매물번호.json 원본영상.mp4 Pretendard폰트폴더 결과폴더
```

원본 촬영 영상과 폰트는 저장소에 없습니다. 폰트는 npm 패키지 `pretendard`의 `dist/public/static`에 있습니다.
