"""读取校验过的 MNIST 训练集，保留原始 uint8 像素。"""

import gzip
import hashlib
from urllib.request import urlopen
import numpy as np
from script import ASSETS


def read_idx(name, digest, offset):
    path = ASSETS / "mnist" / name
    if path.exists():
        data = path.read_bytes()
    else:
        mirrors = (
            "https://ossci-datasets.s3.amazonaws.com/mnist/",
            "https://storage.googleapis.com/cvdf-datasets/mnist/",
        )
        for mirror in mirrors:
            try:
                with urlopen(mirror + name, timeout=60) as source:
                    data = source.read()
                break
            except OSError as exc:
                error = exc
        else:
            raise RuntimeError(f"无法下载 MNIST，请手动放置 {path}") from error
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"MNIST 校验失败，请重新下载 {path}")
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return np.frombuffer(gzip.decompress(data), np.uint8, offset=offset)


def load_train():
    x = read_idx(
        "train-images-idx3-ubyte.gz",
        "440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609",
        16,
    )
    y = read_idx(
        "train-labels-idx1-ubyte.gz",
        "3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c",
        8,
    )
    return x.reshape(60000, 1, 28, 28), y.reshape(60000)
