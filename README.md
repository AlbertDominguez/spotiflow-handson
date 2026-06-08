# Spotiflow 3D hands-on

Materials for the 3D [Spotiflow](https://github.com/weigertlab/spotiflow) hands-on session. Spotiflow is a deep-learning method for accurate, subpixel spot detection in 2D and 3D fluorescence microscopy images (see [the paper](https://www.nature.com/articles/s41592-025-02662-x)).

## Setup

The environment for this session is managed with [pixi](https://pixi.sh). If you don't have it yet, install it with:

```bash
curl -fsSL https://pixi.sh/install.sh | bash
```

(see the [pixi docs](https://pixi.sh/latest/#installation) for Windows / alternative methods).

Then, from the repository root, install the environment:

```bash
pixi install
```

and run the setup

```bash
pixi run setup
```

This pulls in `spotiflow`, the `napari-spotiflow` plugin, `napari`, and the readers for
Imaris (`.ims`) and TIFF (`.tif`) files and installs the kernel so that you can use Notebooks. Run any command below inside the environment by
prefixing it with `pixi run`, or drop into an activated shell with `pixi shell`.

## Pretrained 3D models

Two pretrained 3D models are available and will be downloaded automatically on first use:

- `synth_3d` — trained on synthetic 3D data.
- `smfish_3d` — trained on 3D smFISH data.

## Running predictions

### Imaris / zarr (CLI)

For `.ims` or `.zarr` files, use the `spotiflow-predict` CLI:

```bash
pixi run spotiflow-predict /YOUR/INPUT/FILE \
    -pm synth_3d \
    --channels 1 \
    --zarr-component 0 \
    --zarr-component-lowres 3 \
    --verbose \
    --out-dir /YOUR/OUTPUT/DIR
```

Key flags:

- `-pm/--pretrained-model` — which pretrained model to use (`synth_3d` or `smfish_3d`).
- `--channels` — channel index to predict on (0-based). Omit to use all channels. Note that the models were trained on single-channel data. In order to predict on more than one channel, the command needs to be run separately for each channel.
- `--zarr-component` — resolution component to run detection on (defaults to highest resolution available).
- `--zarr-component-lowres` — lower-resolution component used only to estimate the normalization percentiles, which massively speeds up that step.
- `--out-dir` — where the per-channel CSVs of detected spots are written.

Results files are written as `<image_stem>.csv`, with one row per spot
(`z, y, x` coordinates). Run `pixi run spotiflow-predict --help` for the full list of
options (probability threshold, etc.).

### TIFF files (napari)

For `.tif` images, the easiest route is the interactive `napari-spotiflow` plugin:

```bash
pixi run napari
```

Then open your image and launch the Spotiflow widget from
`Plugins -> spotiflow`. Pick a 3D pretrained model, choose the channel, and run detection
directly on the loaded image.

## Visualizing results

`visualize.py` overlays detected spots on the original image in napari. It reads the CSVs
produced above (matched by file name) and supports both `.ims` and `.tif` inputs:

```bash
pixi run python visualize.py \
    -if /path/to/image.ims \
    -sd /path/to/spots_dir \
    --channel 1
```

- `-if/--image-file` — the image to display (`.ims` or `.tif`).
- `-sd/--spots-dir` — directory containing the `<stem>_channel<idx>.csv` files.
- `--channel` — channel to display (must match the channel you predicted on).

## Training your own model

Training from scratch a model (without downsampled prediction, `--grid` argument):
```bash
pixi run spotiflow-train --crop-size 64 --crop-size-z 64 --is-3d true --smart-crop true --logger wandb --seed 42 -o /PATH/TO/OUTPUT --grid 1 --sigma 3
```

Fine-tuning an existing model:
```bash
pixi run spotiflow-train --crop-size 64 --crop-size-z 64 --is-3d true --smart-crop true --logger wandb --seed 42 -o /PATH/TO/OUTPUT --sigma 3 --finetune-from synth_3d
```

Note that fine-tuning does not allow changing the `--grid` argument, which is fixed to the value used for training the pretrained model (2 for all the currently available ones).