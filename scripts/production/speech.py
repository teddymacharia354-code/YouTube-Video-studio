"""Isolated CPU speech process. One short, directed take per invocation."""

import argparse
import json
import wave
from pathlib import Path

import onnxruntime as ort


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("models", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("text")
    parser.add_argument("--voice", default="af_bella")
    parser.add_argument("--speed", type=float, default=1)
    parser.add_argument("--compare-piper", action="store_true")
    args = parser.parse_args()
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = opts.inter_op_num_threads = 1
    opts.enable_cpu_mem_arena = False
    opts.enable_mem_pattern = False
    opts.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
    model = "lessac.onnx" if args.compare_piper else "kokoro-v1.0.int8.onnx"
    session = ort.InferenceSession(
        str(args.models / model), opts, providers=["CPUExecutionProvider"]
    )
    if args.compare_piper:
        from piper.voice import PiperConfig, PiperVoice

        config = json.loads((args.models / "lessac.onnx.json").read_text())
        with wave.open(str(args.out), "wb") as audio:
            PiperVoice(session, PiperConfig.from_dict(config)).synthesize_wav(
                args.text, audio
            )
        return
    from kokoro_onnx import Kokoro

    actor = Kokoro.from_session(session, str(args.models / "voices-v1.0.bin"))
    samples, rate = actor.create(args.text, voice=args.voice, speed=args.speed)
    with wave.open(str(args.out), "wb") as audio:
        audio.setparams((1, 2, rate, 0, "NONE", ""))
        audio.writeframes((samples.clip(-1, 1) * 31800).astype("<i2").tobytes())


if __name__ == "__main__":
    main()
