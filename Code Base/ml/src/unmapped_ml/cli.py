"""`unmapped-ml <command> [args]` — one entry point for every data/training job."""

import sys

COMMANDS: dict[str, tuple[str, str]] = {
    # data
    "synthetic": ("unmapped_ml.data.synthetic", "generate the synthetic annotated corpus"),
    "build-datasets": ("unmapped_ml.data.build", "gold + weak + synthetic -> NER/M2 train/dev/test"),
    "labelstudio": ("unmapped_ml.data.labelstudio", "LS export -> annotated jsonl | raw posts -> LS tasks"),
    "agreement": ("unmapped_ml.data.agreement", "inter-annotator kappa from an LS export"),
    "gps-legs": ("unmapped_ml.travel_time.traces", "GPX traces -> M4 legs.csv"),
    # training
    "train-ner": ("unmapped_ml.ner.train", "M1 XLM-R + CRF (GPU)"),
    "eval-ner-rules": ("unmapped_ml.ner.evaluate", "M1 rule baseline on a test file"),
    "train-ner-bilstm": ("unmapped_ml.ner.bilstm", "M1 BiLSTM-CRF baseline (CPU)"),
    "eval-ner-llm": ("unmapped_ml.ner.llm", "M1 zero-shot / few-shot LLM baseline"),
    "export-ner": ("unmapped_ml.ner.export", "M1 -> ONNX (+int8)"),
    "train-m2-baseline": ("unmapped_ml.classifier.baseline", "M2 TF-IDF + LR (CPU)"),
    "train-m2": ("unmapped_ml.classifier.train", "M2 XLM-R + tabular multi-task (GPU)"),
    "train-credibility": ("unmapped_ml.credibility.train", "M3 LightGBM credibility"),
    "train-safety": ("unmapped_ml.credibility.safety", "M3b LightGBM safety tier"),
    "train-travel-time": ("unmapped_ml.travel_time.train", "M4 LightGBM travel-time correction"),
    "train-visit-duration": ("unmapped_ml.visit_duration.train", "M5 LightGBM visit duration"),
    "merge-registry": ("unmapped_ml.registry", "merge registry.json files from several Kaggle runs"),
    # inference
    "discover": ("unmapped_ml.pipeline", "posts -> hidden-spot candidates for moderation"),
}


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print("usage: unmapped-ml <command> [args]\n")
        for name, (_, desc) in COMMANDS.items():
            print(f"  {name:22s} {desc}")
        raise SystemExit(1)
    import runpy

    module = COMMANDS[sys.argv[1]][0]
    sys.argv = [module, *sys.argv[2:]]
    runpy.run_module(module, run_name="__main__")
