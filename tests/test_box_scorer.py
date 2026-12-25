"""Note des boîtes candidates (segmentation PyTorch) : fenêtres, réseau et combinaison avec le SVM."""

import numpy as np
import torch

from ml.segmentation import box_scorer as bs


def test_windows_center_box_and_mark_mask() -> None:
    plate = np.tile(np.arange(100, dtype=np.uint8), (20, 1))
    small, scale = bs.resize_plate(plate, 10)
    out = bs.windows(small, scale, np.array([[40, 0, 60, 20]]), 24)
    assert out.shape == (1, 2, 10, 24)
    mask = out[0, 1]
    columns = np.flatnonzero(mask.any(axis=0))
    assert mask.max() == 1.0 and abs((columns.min() + columns.max()) / 2 - 12) <= 1


def test_network_outputs_one_logit_per_window() -> None:
    model = bs.BoxScorerNet((8, 16)).eval()
    with torch.no_grad():
        assert model(torch.zeros(3, 2, 32, 96)).shape == (3,)


def test_combine_keeps_distribution_and_moves_mass_to_reject() -> None:
    probabilities = np.array([[0.7, 0.2, 0.1], [0.7, 0.2, 0.1]])
    out = bs.combine(probabilities, np.array([1.0, 0.1]), reject_index=2, power=1.0)
    assert np.allclose(out.sum(axis=1), 1.0)
    assert np.allclose(out[0], probabilities[0])
    assert out[1, 2] > 0.9 and np.isclose(out[1, 0] / out[1, 1], 3.5)


def test_pipeline_box_scorer_checks_weights_and_adjusts(tmp_path) -> None:
    import hashlib

    import pytest

    from src.pipeline.box_scorer import BoxScorer

    weights = tmp_path / "scorer.pt"
    torch.save(bs.BoxScorerNet((4, 8)).state_dict(), weights)
    settings = {"weights_path": "scorer.pt", "weights_sha256": hashlib.sha256(weights.read_bytes()).hexdigest(),
                "power": 1.0, "plate_height": 16, "window_width": 32, "channels": [4, 8]}
    scorer = BoxScorer(settings, tmp_path)
    prepared = np.full((40, 120), 128, dtype=np.uint8)
    probabilities = np.array([[0.6, 0.3, 0.1], [0.2, 0.2, 0.6]])
    out = scorer.adjust(prepared, [[10, 5, 20, 35], [50, 5, 60, 35]], probabilities, ["1", "2", "reject"])
    assert out.shape == probabilities.shape and np.allclose(out.sum(axis=1), 1.0)
    assert np.all(out[:, 2] >= probabilities[:, 2] - 1e-9)
    with pytest.raises(ValueError):
        BoxScorer({**settings, "weights_sha256": "0" * 64}, tmp_path)
