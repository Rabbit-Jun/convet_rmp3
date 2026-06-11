# mp4tomp3

MP4(및 mov, mkv, avi 등) 영상에서 오디오를 추출해 **MP3로 변환**하는 간단한 CLI 도구입니다.

`ffmpeg`를 시스템에 따로 설치할 필요가 없습니다. [`imageio-ffmpeg`](https://pypi.org/project/imageio-ffmpeg/)
패키지가 ffmpeg 바이너리를 가상환경 안에 함께 설치해 주기 때문입니다.

## 설치

```bash
uv sync
```

## 사용법

```bash
# 단일 파일 변환 → sample.mp3 생성
uv run main.py sample.mp4

# 여러 파일 한꺼번에
uv run main.py a.mp4 b.mp4 c.mp4

# 폴더 안의 모든 영상 변환
uv run main.py ./videos

# 출력 파일명 지정 (입력이 1개일 때)
uv run main.py sample.mp4 -o 결과.mp3

# 출력 폴더 지정 (여러 파일을 한곳에)
uv run main.py ./videos -d ./mp3out

# 음질(비트레이트) 지정 — 128k / 192k(기본) / 320k
uv run main.py sample.mp4 -b 320k

# 같은 이름의 mp3가 이미 있어도 덮어쓰기
uv run main.py sample.mp4 -f
```

## 옵션

| 옵션 | 설명 |
|------|------|
| `inputs` | 변환할 영상 파일 또는 폴더(여러 개 가능) |
| `-o, --output` | 출력 파일 경로(입력이 1개일 때만) |
| `-d, --outdir` | 출력 폴더(여러 파일을 한곳에 모을 때) |
| `-b, --bitrate` | 오디오 비트레이트(기본 `192k`) |
| `-f, --force` | 기존 mp3 덮어쓰기 |

지원 입력 확장자: `.mp4 .mov .mkv .avi .m4v .webm .flv .wmv`
