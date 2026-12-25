"""CRNN second lecteur : formes, décodage CTC glouton et entraînement minimal."""

import numpy as np
import torch

from ml.ocr import crnn

VOCAB = ["0", "1", "2", "a"]


def test_prepare_keeps_height_and_pads_width() -> None:
    out = crnn.prepare(np.full((56, 200), 120, dtype=np.uint8), 32, 224)
    assert out.shape == (1, 32, 224) and out.dtype == np.float32


def test_network_outputs_one_distribution_per_column() -> None:
    model = crnn.CRNN(len(VOCAB), (8, 16, 16, 16), 16).eval()
    with torch.no_grad():
        out = model(torch.zeros(2, 1, 32, 64))
    assert out.shape == (16, 2, len(VOCAB) + 1)
    assert torch.allclose(out.exp().sum(2), torch.ones(16, 2), atol=1e-5)


def test_greedy_decode_collapses_repeats_and_blanks() -> None:
    frames = [1, 1, 0, 1, 2, 2, 0, 0, 4]  # "0", blanc, "0", "1", "a"
    probs = np.full((len(frames), len(VOCAB) + 1), 0.01)
    probs[np.arange(len(frames)), frames] = 0.9
    codes, confidences = crnn.greedy_decode(np.log(probs), VOCAB)
    assert codes == ["0", "0", "1", "a"] and len(confidences) == 4


def test_augment_keeps_image_readable_size() -> None:
    gray = np.random.default_rng(0).integers(0, 255, (56, 200), dtype=np.uint8)
    out = crnn.augment(gray, np.random.default_rng(1))
    assert out.dtype == np.uint8 and out.shape[0] > 40 and out.shape[1] > 170


def test_training_runs_on_tiny_set() -> None:
    rng = np.random.default_rng(0)
    items = [{"gray": rng.integers(0, 255, (40, 120), dtype=np.uint8), "codes": ["1", "a", "2"]} for _ in range(4)]
    settings = {"height": 32, "width": 64, "epochs": 1, "batch_size": 2, "learning_rate": 1e-3,
                "channels": [8, 16, 16, 16], "hidden": 16}
    model = crnn.train(items, VOCAB, settings, seed=0, target=torch.device("cpu"))
    assert len(crnn.read(model, [items[0]["gray"]], VOCAB, settings)) == 1


def test_recognizer_accepts_only_when_second_reader_agrees(tmp_path) -> None:
    """Avec un second lecteur, l'accord exact décide ; sans accord, la plaque reste à relire."""
    from pathlib import Path
    from types import SimpleNamespace

    import yaml

    from src.core.types import Status
    from src.pipeline.svm_recognizer import SVMRecognizer

    config = yaml.safe_load(Path("configs/recognition_lattice_frozen.yaml").read_text(encoding="utf-8"))
    path = tmp_path / "recognition.yaml"
    path.write_text(yaml.safe_dump(config), encoding="utf-8")
    candidate = SimpleNamespace(bbox=(0, 0, 5, 10))
    decoded = SimpleNamespace(labels=["1", "a", "2"], indices=[0, 0, 0], probabilities=[0.99, 0.99, 0.99])
    svm = SimpleNamespace(classes_=["1", "2", "a", "reject"], predict_proba=lambda x: np.tile([0.97, 0.01, 0.01, 0.01], (len(x), 1)))
    validator = SimpleNamespace(validate=lambda segments, labels: SimpleNamespace(is_valid=True, text="1a2", status=Status.COMPLETED))

    def recognizer(codes, rule="agree"):
        return SVMRecognizer(
            segmenter=None, extractor=SimpleNamespace(extract_candidate=lambda c, h: np.zeros(3)), svm=svm, validator=validator,
            config_path=path, candidate_segmenter=SimpleNamespace(propose=lambda prepared: [candidate]),
            lattice_decoder=SimpleNamespace(decode=lambda *a: decoded), second_reader=SimpleNamespace(read=lambda prepared: (codes, 0.9), rule=rule))

    prepared = np.zeros((20, 60), dtype=np.uint8)
    assert recognizer(["1", "a", "2"]).recognize_prepared_lattice(prepared).status == Status.COMPLETED
    assert recognizer(["1", "a", "7"]).recognize_prepared_lattice(prepared).status == Status.LOW_CONFIDENCE
    # agree_or_primary : désaccord, mais lecteur principal assez sûr (cote 0,99 ≥ seuil v1 0,83)
    assert recognizer(["1", "a", "7"], "agree_or_primary").recognize_prepared_lattice(prepared).status == Status.COMPLETED


def test_wider_network_doubles_output_columns_and_ensemble_reads() -> None:
    narrow = crnn.CRNN(len(VOCAB), (8, 16, 16, 16), 16, width_downsample=4).eval()
    wide = crnn.CRNN(len(VOCAB), (8, 16, 16, 16), 16, width_downsample=2).eval()
    with torch.no_grad():
        assert wide(torch.zeros(1, 1, 32, 64)).shape[0] == 2 * narrow(torch.zeros(1, 1, 32, 64)).shape[0]
    settings = {"height": 32, "width": 64}
    gray = np.full((40, 120), 128, dtype=np.uint8)
    assert len(crnn.read_ensemble([wide, wide], [gray, gray], VOCAB, settings)) == 2


def test_ensemble_vote_needs_a_majority(monkeypatch) -> None:
    answers = iter([[(["1", "a", "2"], 0.9)], [(["1", "a", "2"], 0.8)], [(["7", "a", "2"], 0.99)]])
    monkeypatch.setattr(crnn, "read", lambda *args, **kwargs: next(answers))
    assert crnn.read_ensemble([None, None, None], [None], VOCAB, {}) == [(["1", "a", "2"], 0.8)]
    answers = iter([[(["1"], 0.9)], [(["2"], 0.9)], [(["a"], 0.9)]])
    assert crnn.read_ensemble([None, None, None], [None], VOCAB, {}) == [([], 0.0)]
