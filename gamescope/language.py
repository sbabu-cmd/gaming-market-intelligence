"""Bounded, local ONNX inference. No remote code or review submissions."""

from functools import lru_cache
import numpy as np
from .acquire import RAW


@lru_cache(maxsize=2)
def model(name):
    import onnxruntime as ort
    from tokenizers import Tokenizer

    tok = Tokenizer.from_file(str(RAW / (name + ".json")))
    tok.enable_padding(pad_id=0, pad_token="[PAD]")
    tok.enable_truncation(max_length=80)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 3
    session = ort.InferenceSession(
        str(RAW / (name + ".onnx")),
        sess_options=options,
        providers=["CPUExecutionProvider"],
    )
    return tok, session


def encode(texts, pairs=False):
    tokenizer, session = model("cross-encoder" if pairs else "sentence-transformers")
    outputs = []
    for start in range(0, len(texts), 32):
        entries = tokenizer.encode_batch(texts[start : start + 32])
        feed = {
            key: np.array([getattr(e, attr) for e in entries], dtype=np.int64)
            for key, attr in [
                ("input_ids", "ids"),
                ("attention_mask", "attention_mask"),
                ("token_type_ids", "type_ids"),
            ]
        }
        values = session.run(
            None, {k.name: feed[k.name] for k in session.get_inputs()}
        )[0]
        if pairs:
            outputs.append(values.ravel())
        else:
            pooled = (values * feed["attention_mask"][:, :, None]).sum(axis=1)
            outputs.append(
                (
                    pooled
                    / np.maximum(1e-8, np.linalg.norm(pooled, axis=1, keepdims=True))
                ).astype("float32")
            )
    return np.concatenate(outputs)
