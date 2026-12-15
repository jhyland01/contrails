# Google Research — Identify Contrails to Reduce Global Warming

Semantic segmentation of aircraft condensation trails (contrails) in GOES-16 false-colour geostationary satellite imagery using PyTorch Lightning, `segmentation_models_pytorch` (U-Net & FPN), FLAIR-1 remote-sensing transfer learning, and 4-fold cross-validation.

## Architecture

![Contrails Semantic Segmentation Pipeline with U-Net and FLAIR-1 Transfer Learning](docs/diagrams/contrails_unet_architecture.svg)

*Generated from standalone vector script [`docs/generate_diagrams.py`](docs/generate_diagrams.py).*

## Key Technical Highlights

- **GOES-16 Ash False-Colour Pipeline (`notebooks/4fold_flair.ipynb`, `notebooks/4fold.ipynb`)**: Loads preprocessed `256 × 256 × 3` satellite ash composites paired with binary pixel-level contrail masks, applying ImageNet channel normalisation and D4 geometric augmentations (`VerticalFlip`, `HorizontalFlip`, `RandomRotate90` via Albumentations).
- **FLAIR-1 Remote-Sensing Domain Pretraining (`notebooks/flair.ipynb` → `notebooks/4fold_flair.ipynb`)**: Pretrains a `timm-resnest26d` U-Net (`24.0M` parameters) on 13-class aerial land-cover segmentation from the FLAIR-1 challenge (`rasterio` multi-band inputs, smooth `DiceLoss`), then transfers those domain-adapted weights (`strict=False`) into the binary contrail segmentation models.
- **Multi-Scale Encoder–Decoder Exploration (`notebooks/baseline.ipynb`, `notebooks/efficientnet-b1.ipynb`)**: Evaluates `smp.Unet` with `timm-resnest26d` alongside `smp.FPN` with an ImageNet-pretrained `efficientnet-b1` encoder, leveraging multi-scale skip connections to recover fine linear contrail structures.
- **Direct Dice Optimisation & 4-Fold K-Fold CV**: Trained with PyTorch Lightning using custom smooth soft `DiceLoss` (`smooth=1.0`), `AdamW` optimisation, `CosineAnnealingLR` (and `ReduceLROnPlateau` option), early stopping, and validation IoU / loss checkpointing across 4 K-Fold splits.
- **Submission Encoding (`notebooks/utils.py`)**: Implements Fortran-order (column-major) run-length encoding (`rle_encode`, `list_to_string`, `rle_decode`) formatting empty masks as `'-'` for Kaggle Global Dice evaluation.

## Repository Structure

| Path | Description |
| :--- | :--- |
| `notebooks/flair.ipynb` | Stage 1 domain pretraining of `Unet + timm-resnest26d` on the 13-class FLAIR-1 aerial segmentation dataset |
| `notebooks/4fold_flair.ipynb` | 4-fold K-Fold CV contrails fine-tuning initialised from FLAIR-1 weights with D4 Albumentations and smooth `DiceLoss` |
| `notebooks/baseline_flair.ipynb` | Single-split contrails fine-tuning experiment from FLAIR-1 pretrained weights |
| `notebooks/4fold.ipynb` | 4-fold K-Fold CV training pipeline using ImageNet-initialised `Unet + timm-resnest26d` |
| `notebooks/baseline.ipynb` | Baseline single-split `Unet + timm-resnest26d` PyTorch Lightning training and `val_iou` tracking |
| `notebooks/efficientnet-b1.ipynb` | Architectural comparison using `smp.FPN` with an `efficientnet-b1` backbone |
| `notebooks/utils.py` | Fortran-order RLE encoder, decoder, and Kaggle string formatting helpers |
| `docs/generate_diagrams.py` | Standalone zero-dependency script that regenerates the SVG architecture diagram |
| `docs/diagrams/contrails_unet_architecture.svg` | Vector architecture diagram |
