"""Stream RGB frames directly into FFmpeg. No intermediary frame sequence."""

import subprocess
import sys
from pathlib import Path
from time import perf_counter

from film import poster, scene
from graphics import FPS, HEIGHT, WIDTH, Canvas
from timing import LENGTH


def render():
    dest = sys.argv[1]
    tall = "--portrait" in sys.argv
    if tall:
        from portrait import tall_poster, vertical

        paint_frame, w, h = vertical, HEIGHT, WIDTH
    else:
        paint_frame, w, h = scene, WIDTH, HEIGHT
    canvas = Canvas(w, h)
    cover = "ZenTao-CLI-vertical-cover.png" if tall else "ZenTao-CLI-cover.png"
    (tall_poster if tall else poster)(canvas)
    canvas.save(Path(dest).parent / cover)
    command = [
        "ffmpeg",
        "-hide_banner",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgba",
        "-video_size",
        f"{w}x{h}",
        "-framerate",
        str(FPS),
        "-i",
        "pipe:0",
        "-an",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p",
        "-vcodec",
        "libx264",
        "-threads",
        "6",
        "-profile:v",
        "high",
        "-level:v",
        "4.2",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-x264-params",
        "colorprim=bt709:transfer=bt709:colormatrix=bt709",
        "-crf",
        "15",
        "-preset",
        "medium",
        "-g",
        "120",
        "-movflags",
        "+faststart",
        dest,
    ]
    t0 = perf_counter()
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for i in range(round(FPS * LENGTH)):
            t = i / FPS
            paint_frame(canvas, t)
            if i < 90 or i % 30 == 0:
                assert canvas.data[:, :, 3].min() == 255, f"Transparent pixels at frame {i}"
            if i % 240 == 0:
                print(f"{i:4d} / {round(FPS * LENGTH)}, {perf_counter() - t0:.1f}s", flush=True)
            encoder.stdin.write(memoryview(canvas.data))
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("H.264 encode failed")
    print(f"Encoded {round(FPS * LENGTH)} frames in {perf_counter() - t0:.1f}s")


if __name__ == "__main__":
    render()
