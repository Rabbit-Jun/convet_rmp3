"""mp4tomp3 — MP4(또는 다른 영상) 파일에서 오디오를 추출해 MP3로 변환합니다.

ffmpeg는 시스템에 따로 설치할 필요 없이, imageio-ffmpeg 패키지에 들어 있는
ffmpeg 바이너리를 사용합니다(이 가상환경 안에서만 동작).

사용 예시:
    uv run main.py sample.mp4                 # sample.mp3 생성
    uv run main.py a.mp4 b.mp4 c.mp4          # 여러 개 한꺼번에
    uv run main.py ./videos                   # 폴더 안 영상 전부 변환
    uv run main.py sample.mp4 -o out.mp3      # 출력 파일명 지정
    uv run main.py sample.mp4 -b 320k         # 비트레이트(음질) 지정
    uv run main.py ./videos -d ./mp3 -f       # 출력 폴더 지정 + 기존 파일 덮어쓰기
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg

# 폴더를 입력으로 줬을 때 변환 대상으로 삼을 영상 확장자들
VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".avi", ".m4v", ".webm", ".flv", ".wmv"}


def get_ffmpeg() -> str:
    """imageio-ffmpeg에 번들된 ffmpeg 실행 파일 경로를 돌려준다."""
    return imageio_ffmpeg.get_ffmpeg_exe()


def collect_inputs(paths: list[str]) -> list[Path]:
    """입력으로 받은 경로들(파일/폴더)을 실제 변환할 파일 목록으로 펼친다."""
    files: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if not p.exists():
            print(f"⚠️  경로를 찾을 수 없어요: {p}", file=sys.stderr)
            continue
        if p.is_dir():
            matched = sorted(
                f for f in p.iterdir()
                if f.is_file() and f.suffix.lower() in VIDEO_EXTENSIONS
            )
            if not matched:
                print(f"⚠️  폴더에 변환할 영상이 없어요: {p}", file=sys.stderr)
            files.extend(matched)
        else:
            files.append(p)
    # 중복 제거(순서 유지)
    seen: set[Path] = set()
    unique: list[Path] = []
    for f in files:
        rp = f.resolve()
        if rp not in seen:
            seen.add(rp)
            unique.append(f)
    return unique


def output_path_for(src: Path, out: str | None, outdir: str | None) -> Path:
    """입력 파일에 대응하는 출력 mp3 경로를 결정한다."""
    if out is not None:
        return Path(out)
    name = src.with_suffix(".mp3").name
    if outdir is not None:
        return Path(outdir) / name
    return src.with_suffix(".mp3")


def convert_one(
    ffmpeg: str,
    src: Path,
    dst: Path,
    bitrate: str,
    overwrite: bool,
) -> bool:
    """영상 한 개를 mp3로 변환. 성공하면 True."""
    if dst.exists() and not overwrite:
        print(f"⏭️  건너뜀(이미 있음): {dst.name}  — 덮어쓰려면 -f 옵션을 쓰세요.")
        return False

    dst.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        ffmpeg,
        "-y" if overwrite else "-n",
        "-i", str(src),
        "-vn",                      # 영상 트랙 제거(오디오만)
        "-acodec", "libmp3lame",    # mp3 인코더
        "-b:a", bitrate,            # 오디오 비트레이트(음질)
        str(dst),
    ]

    print(f"🎵  변환 중: {src.name}  →  {dst.name}  ({bitrate})")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"❌  실패: {src.name}", file=sys.stderr)
        # ffmpeg의 마지막 에러 줄들만 보여줘서 원인 파악을 돕는다
        tail = "\n".join(result.stderr.strip().splitlines()[-4:])
        if tail:
            print(tail, file=sys.stderr)
        return False

    print(f"✅  완료: {dst}")
    return True


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="mp4tomp3",
        description="MP4 등 영상 파일에서 오디오를 뽑아 MP3로 변환합니다.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "inputs",
        nargs="+",
        help="변환할 영상 파일 또는 폴더(여러 개 가능)",
    )
    parser.add_argument(
        "-o", "--output",
        help="출력 파일 경로(입력이 1개일 때만 의미 있음)",
    )
    parser.add_argument(
        "-d", "--outdir",
        help="출력 폴더(여러 파일을 한 폴더에 모을 때)",
    )
    parser.add_argument(
        "-b", "--bitrate",
        default="192k",
        help="오디오 비트레이트(음질). 예: 128k, 192k(기본), 320k",
    )
    parser.add_argument(
        "-f", "--force",
        action="store_true",
        help="같은 이름의 mp3가 있어도 덮어쓰기",
    )
    args = parser.parse_args(argv)

    if args.output and len(args.inputs) > 1:
        parser.error("-o/--output 은 입력이 1개일 때만 쓸 수 있어요. 여러 개라면 -d/--outdir 를 쓰세요.")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    files = collect_inputs(args.inputs)
    if not files:
        print("변환할 파일이 없어요.", file=sys.stderr)
        return 1

    ffmpeg = get_ffmpeg()

    # -o 는 입력 1개 전용이라 위에서 검증됨
    single_output = args.output if len(files) == 1 else None

    success = 0
    for src in files:
        dst = output_path_for(src, single_output, args.outdir)
        if convert_one(ffmpeg, src, dst, args.bitrate, args.force):
            success += 1

    print(f"\n총 {len(files)}개 중 {success}개 변환 완료.")
    return 0 if success == len(files) else 1


if __name__ == "__main__":
    raise SystemExit(main())
