"""Build offline 4x mattes and textures from composited tactical frames."""

import hashlib
from pathlib import Path

import numpy as np
import torch
from scipy import ndimage as nd
from spandrel import ModelLoader

torch.set_num_threads(2)


def network(file, digest):
    if hashlib.sha256(Path(file).read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected checkpoint: {file}")
    return ModelLoader().load_from_file(file).eval()


video = network(
    "realesr-animevideov3.pth",
    "b8a8376811077954d82ca3fcf476f1ac3da3e8a68a4f4d71363008000a18b75d",
)
illustration = network(
    "RealESRGAN_x4plus_anime_6B.pth",
    "f872d837d3c90ed2e05227bed711af5671a6fd1c9f7d7e91c911a61f155e99da",
)


@torch.inference_mode()
def predict(model, images):
    x = torch.from_numpy(images).permute(0, 3, 1, 2).float() / 255
    return model(x).permute(0, 2, 3, 1).numpy()


def restore(batch):
    # Render the same cutout over two backgrounds to estimate subpixel
    # coverage without keying away dark outlines or metallic highlights.
    rgb, alpha = batch[..., :3], batch[..., 3:]
    dark = np.where(alpha, rgb, 0)
    light = np.where(alpha, rgb, 255)
    black, white = np.split(predict(video, np.concatenate([dark, light])), 2)
    matte = np.clip(1 - np.median(white - black, axis=3), 0, 1)
    neutral = np.where(alpha, rgb, 64)
    detail = predict(illustration, neutral)
    color = 0.56 * detail + 0.44 * (black + white - (1 - matte[..., None])) * 0.5
    for frame, coverage, original in zip(color, matte, alpha):
        # Constrain neural edges to a narrow band around the real silhouette.
        prior = nd.zoom(
            original[:, :, 0].astype("f") / 255,
            4,
            order=1,
            grid_mode=True,
            mode="nearest",
        )
        coverage = 0.68 * coverage + 0.32 * prior
        solid = coverage > 0.65
        near = nd.distance_transform_edt(
            ~solid, return_distances=False, return_indices=True
        )
        yield np.dstack((frame[tuple(near)], coverage))


def upscale(cells):
    # Padding isolates facings and keeps convolution boundaries off the art.
    y, x = np.where(cells[:, :, :, 3].any(axis=0))
    top, left = max(0, y.min() - 6), max(0, x.min() - 6)
    bottom, right = y.max() + 7, x.max() + 7
    crop = cells[:, top:bottom, left:right]
    frames = []
    for group in np.array_split(
        crop, max(1, int(np.ceil(crop[:, :, :, 0].size / 60000)))
    ):
        frames.extend(restore(group))
    result = (np.clip(np.hstack(frames), 0, 1) * 255).round().astype("u1")
    tiles = []
    for tile in np.hsplit(result, len(cells)):
        size = cells.shape[1] * 4
        full = np.zeros((size, size, 4), "u1")
        full[4 * top : 4 * bottom, 4 * left : 4 * right] = tile
        tiles.append(full)
    return np.hstack(tiles)
