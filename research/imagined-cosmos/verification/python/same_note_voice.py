"""Render the original narration locally with the public-domain LJ Speech voice in Piper."""

from pathlib import Path
import json, sys, wave
from piper import PiperVoice
from piper.config import SynthesisConfig
from same_note_story import SCENES


def voices(folder):
    import onnxruntime as ort

    opts = ort.SessionOptions()
    opts.inter_op_num_threads = 1
    opts.intra_op_num_threads = 3
    model = next(folder.glob("*.onnx"))
    from piper.config import PiperConfig

    voice = PiperVoice(
        ort.InferenceSession(
            str(model), sess_options=opts, providers=["CPUExecutionProvider"]
        ),
        PiperConfig.from_dict(json.loads(model.with_suffix(".onnx.json").read_text())),
    )
    cfg = SynthesisConfig(length_scale=1.0, noise_scale=0.4, noise_w_scale=0.62)
    for i, s in enumerate(SCENES):
        for j, (_, words) in enumerate(s.lines):
            f = folder / f"{i:02d}-{j}.wav"
            with wave.open(str(f), "wb") as wf:
                voice.synthesize_wav(words, wf, syn_config=cfg)
            with wave.open(str(f)) as wf:
                print(f.name, round(wf.getnframes() / wf.getframerate(), 2), flush=True)


if __name__ == "__main__":
    voices(Path(sys.argv[1]))
