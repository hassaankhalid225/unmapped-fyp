import sys


def main() -> None:
    cmds = {
        "discover": "unmapped_ml.pipeline",
        "train-ner": "unmapped_ml.ner.train",
        "train-credibility": "unmapped_ml.credibility.train",
        "train-travel-time": "unmapped_ml.travel_time.train",
    }
    if len(sys.argv) < 2 or sys.argv[1] not in cmds:
        print("usage: unmapped-ml {" + ",".join(cmds) + "} [args]")
        raise SystemExit(1)
    import runpy

    sys.argv = [cmds[sys.argv[1]], *sys.argv[2:]]
    runpy.run_module(cmds[sys.argv[0]], run_name="__main__")
