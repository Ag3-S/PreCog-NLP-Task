"""
tier_common.py  -  shared code for Task 2, Tier B (notebook 06) and Tier C (notebook 07).
Save as  utils/tier_common.py.

Follows the conventions of notebook 05 (Tier A):
  * same targets and class names, same seed, same GroupKFold-by-novel folds, same bootstrap CI
  * reports/<DS>/task2_tierX/{figures,tables}/ , models/tierX/<DS>/ , one log and one manifest per notebook
  * same file names and columns for predictions (sample_id, proba_*, y_true, y_pred), so tiers can be compared
  * MAIN experiment = three_class. Binary and styled-vs-plain findings are DERIVED from the three-class
    probabilities (same models, no extra training), for every tier in the same way
  * DECISIONS register; test set locked, used once
"""
import hashlib, json, platform, random, subprocess, sys, time
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score,
                             roc_auc_score, roc_curve)
from sklearn.model_selection import GroupKFold, GroupShuffleSplit

# ---------------- constants shared with notebook 05
SEED = 42
DS_NAME = "v2_scene_crop"
N_FOLDS = 5
N_BOOT = 500
MAIN_TARGET = "three_class"
NAMES = ["human", "plain", "styled"]
CLASS_ORDER = ["human", "ai_plain", "ai_styled"]
CLASS_PALETTE = {"human": "#1f3b73", "ai_plain": "#e07b39", "ai_styled": "#2a9d8f"}
TARGETS = {
    "binary":          {"labels": CLASS_ORDER, "map": {"human": 0, "ai_plain": 1, "ai_styled": 1}, "names": ["human", "AI"], "desc": "AI (1) vs human (0)"},
    "three_class":     {"labels": CLASS_ORDER, "map": {"human": 0, "ai_plain": 1, "ai_styled": 2}, "names": ["human", "plain", "styled"], "desc": "human / AI-plain / AI-styled"},
    "styled_vs_plain": {"labels": ["ai_plain", "ai_styled"], "map": {"ai_plain": 0, "ai_styled": 1}, "names": ["plain", "styled"], "desc": "AI-styled (1) vs AI-plain (0)"},
}


def find_project_root(start=None):
    p = Path(start or Path.cwd()).resolve()
    for cand in [p, *p.parents]:
        if (cand / "utils" / "logger.py").exists():
            return cand
    raise FileNotFoundError("Could not find the project root (folder containing utils/logger.py)")


def stable_int(*parts, mod=2**31 - 1):
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:12], 16) % mod


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed % (2**32))
    try:
        import torch
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass


def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def pkg_version(n):
    try:
        return metadata.version(n)
    except Exception:
        return None


class Run:
    """Paths, logging, decisions and safe file writing for one tier notebook."""

    def __init__(self, tier, notebook, log, ds_name=DS_NAME):
        self.tier, self.notebook, self.log, self.ds = tier, notebook, log, ds_name
        self.root = find_project_root()
        self.run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        self.proc = self.root / "data" / "processed" / ds_name
        self.models = self.root / "models" / tier / ds_name
        self.report = self.root / "reports" / ds_name / f"task2_{tier}"
        self.figs, self.tabs = self.report / "figures", self.report / "tables"
        for d in (self.models, self.figs, self.tabs):
            d.mkdir(parents=True, exist_ok=True)
        self.decisions, self.inputs = {}, {}
        log.info("=== NEW RUN %s | notebook %s ===", self.run_id, notebook)

    def decision(self, did, title, why):
        self.decisions[did] = {"id": did, "title": title, "why": why}
        self.log.info("DECISION %s | %s | %s", did, title, why)

    def _retry(self, fn, path):
        for _ in range(6):
            try:
                return fn()
            except PermissionError:
                self.log.warning("locked: %s", Path(path).name)
                time.sleep(2)
        raise PermissionError(path)

    def csv(self, df, path, index=False):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._retry(lambda: df.to_csv(path, index=index, encoding="utf-8"), path)

    def text(self, path, s):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._retry(lambda: Path(path).write_text(s, encoding="utf-8"), path)

    def fig(self, fig, name):
        fig.savefig(self.figs / f"{name}.png", dpi=200, bbox_inches="tight")
        fig.savefig(self.figs / f"{name}.pdf", bbox_inches="tight")
        self.log.info("figure saved: %s", name)

    # ---------------- data
    def load(self, split, variant="main_crop"):
        """Read ONE split file (train.csv, val.csv, ...). Test files are only read when you ask for them."""
        p = self.proc / variant / f"{split}.csv"
        if not p.exists():
            raise FileNotFoundError(f"{p} not found (run notebook 02/03 first)")
        df = pd.read_csv(p, encoding="utf-8")
        human = df[df.label == "human"].drop_duplicates("pair_id").set_index("pair_id")
        df["slot_author"] = df.pair_id.map(human.author)
        df["slot_book"] = df.pair_id.map(human.book_id)
        assert (df.groupby("pair_id").size() == 3).all(), f"{p.name}: a triplet is incomplete"
        assert set(df.split) == {split}
        self.inputs[f"{variant}/{p.name}"] = sha256_file(p)
        cols = ["sample_id", "pair_id", "split", "label", "author", "slot_author", "slot_book", "text"]
        return df[cols].reset_index(drop=True)


# ---------------- targets, folds, metrics (identical logic to notebook 05)
def get_xy(df, target):
    t = TARGETS[target]
    d = df[df.label.isin(t["labels"])].reset_index(drop=True)
    return d, d.label.map(t["map"]).to_numpy()


def folds(d, y):
    """(fit, stop, held) per fold. `held` = exactly Tier A's GroupKFold by novel.
    `stop` = one novel taken from the training part, used only for early stopping."""
    for i, (tr, te) in enumerate(GroupKFold(n_splits=N_FOLDS).split(d, y, groups=d.slot_book.to_numpy())):
        inner = GroupShuffleSplit(n_splits=1, test_size=1, random_state=SEED + i)
        a, b = next(inner.split(tr, groups=d.slot_book.to_numpy()[tr]))
        yield tr[a], tr[b], te


def class_weights(y, k):
    return len(y) / (k * np.bincount(y, minlength=k))


def boot_ci(d_eval, y, pred, n=N_BOOT, seed=SEED):
    rng = np.random.default_rng(seed)
    pairs = d_eval.pair_id.to_numpy()
    up = np.unique(pairs)
    where = {p: np.where(pairs == p)[0] for p in up}
    vals = []
    for _ in range(n):
        ii = np.concatenate([where[p] for p in rng.choice(up, len(up))])
        vals.append(balanced_accuracy_score(y[ii], pred[ii]))
    return tuple(np.percentile(vals, [2.5, 97.5]))


def score(y, proba):
    pred, k = proba.argmax(1), proba.shape[1]
    out = {"accuracy": accuracy_score(y, pred), "balanced_accuracy": balanced_accuracy_score(y, pred),
           "macro_f1": f1_score(y, pred, average="macro")}
    try:
        out["roc_auc"] = roc_auc_score(y, proba[:, 1]) if k == 2 else roc_auc_score(y, proba, multi_class="ovr", average="macro")
    except ValueError:
        out["roc_auc"] = np.nan
    return out


def val_scores(d_val, y, proba):
    s = {f"val_{k}": v for k, v in score(y, proba).items()}
    s["val_ba_lo"], s["val_ba_hi"] = boot_ci(d_val, y, proba.argmax(1))
    return s


def proba_frame(target, d, proba):
    f = pd.DataFrame(proba, columns=[f"proba_{n}" for n in TARGETS[target]["names"]])
    f.insert(0, "sample_id", d.sample_id.to_numpy())
    return f


# ---------------- derived views of a three-class model
def derive(p3, y3, d, view):
    """(d, y, proba) for `view`, computed from three-class probabilities p3 of shape (n, 3).
    binary: P(AI) is the MEAN of plain and styled, so both sides carry equal prior weight.
    styled_vs_plain: AI rows only, plain and styled renormalised."""
    if view == "three_class":
        return d, y3, p3
    if view == "binary":
        p = np.stack([p3[:, 0], p3[:, 1:].mean(1)], 1)
        return d, (y3 > 0).astype(int), p / p.sum(1, keepdims=True)
    if view == "styled_vs_plain":
        m = y3 > 0
        p = np.clip(p3[m][:, 1:], 1e-12, None)
        return d[m].reset_index(drop=True), y3[m] - 1, p / p.sum(1, keepdims=True)
    raise ValueError(view)


def all_views(d, y3, p3):
    """One row of scores per view. The first row (three_class) is the main result."""
    rows = []
    for view in ("three_class", "binary", "styled_vs_plain"):
        dd, y, p = derive(p3, y3, d, view)
        pred = p.argmax(1)
        rows.append({"target": view, "source": "three-class model", **val_scores(dd, y, p),
                     **{f"recall_{TARGETS[view]['names'][c]}": float((pred[y == c] == c).mean()) for c in np.unique(y)}})
    return pd.DataFrame(rows)


def save_predictions(run, d_tr, y_tr, oof, d_va, y_va, p_val, suffix=""):
    a = proba_frame(MAIN_TARGET, d_tr, oof)
    a["y_true"] = y_tr
    run.csv(a, run.tabs / f"oof_predictions_train_{MAIN_TARGET}{suffix}.csv")
    b = proba_frame(MAIN_TARGET, d_va, p_val)
    b["y_true"], b["y_pred"] = y_va, p_val.argmax(1)
    run.csv(b, run.tabs / f"val_predictions_{MAIN_TARGET}{suffix}.csv")


def save_card(run, model_name, params, scores, extra=None, suffix=""):
    card = {"target": MAIN_TARGET, "model": model_name, "params": params, "classes": NAMES, "scores": scores,
            "training_data": "train split only", "cv": f"GroupKFold({N_FOLDS}) by slot_book", "seed": SEED, "run_id": run.run_id,
            "git_commit": git_commit(run.root), "input_sha256": dict(run.inputs), **(extra or {})}
    run.text(run.models / f"model_card_{MAIN_TARGET}{suffix}.json", json.dumps(card, indent=2, default=float))


# ---------------- figures
def comparison_figure(run, table, fname, title):
    """table: columns model, tuned_cv, tuned_cv_std, val_balanced_accuracy, val_ba_lo, val_ba_hi (three-class)"""
    T = table.sort_values("tuned_cv").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9, 0.7 * len(T) + 2.2))
    y, h = np.arange(len(T)), .36
    ax.barh(y + h / 2, T.tuned_cv, h, xerr=T.tuned_cv_std, color="#9fc0e4", label="grouped CV (train)")
    err = np.clip([T.val_balanced_accuracy - T.val_ba_lo, T.val_ba_hi - T.val_balanced_accuracy], 0, None)
    ax.barh(y - h / 2, T.val_balanced_accuracy, h, xerr=err, color="#1f3b73", label="val (unseen novels)")
    ax.axvline(1 / 3, color="#888", ls=":", lw=1.3, label="chance")
    base = run.root / "reports" / run.ds / "task2_tierA" / "tables" / "baselines.csv"
    if base.exists():
        B = pd.read_csv(base)
        B = B[B.target == MAIN_TARGET].set_index("model")
        for nm, ls, col in (("Length only (LogReg)", "--", "#c0392b"), ("Confounds only (RandomForest)", "-.", "#8e44ad")):
            if nm in B.index:
                ax.axvline(B.loc[nm, "val_balanced_accuracy"], color=col, ls=ls, lw=1.3, label=f"Tier A baseline: {nm}")
    ax.set_yticks(y, T.model)
    ax.set_xlim(0, 1.02)
    ax.set_xlabel("balanced accuracy (three classes)")
    ax.set_title(title)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8, frameon=False)
    fig.tight_layout()
    run.fig(fig, fname)
    plt.show()


def confusion_figure(run, panels, fname, title):
    """panels: {panel title: (y, pred)} with three classes"""
    fig, axes = plt.subplots(1, len(panels), figsize=(5.2 * len(panels), 4.6), squeeze=False)
    for ax, (label, (y, pred)) in zip(axes[0], panels.items()):
        cm = confusion_matrix(y, pred, labels=range(3))
        cmn = cm / np.maximum(cm.sum(1, keepdims=True), 1)
        ax.imshow(cmn, cmap="Blues", vmin=0, vmax=1)
        for i in range(3):
            for j in range(3):
                ax.text(j, i, f"{cmn[i, j]:.0%}\n({cm[i, j]})", ha="center", va="center", color="white" if cmn[i, j] > .55 else "black")
        ax.set_xticks(range(3), NAMES)
        ax.set_yticks(range(3), NAMES)
        ax.set_xlabel("predicted")
        ax.set_ylabel("true")
        ax.set_title(label)
    fig.suptitle(title, fontweight="bold")
    fig.tight_layout()
    run.fig(fig, fname)
    plt.show()


def roc_figure(run, panels, fname, title):
    """panels: {panel title: (y, p3)}; one-vs-rest curve per class"""
    fig, axes = plt.subplots(1, len(panels), figsize=(5.4 * len(panels), 4.8), squeeze=False)
    for ax, (label, (y, p3)) in zip(axes[0], panels.items()):
        ax.plot([0, 1], [0, 1], "--", color="#bbb")
        for k, (n, c) in enumerate(zip(NAMES, CLASS_ORDER)):
            fpr, tpr, _ = roc_curve(y == k, p3[:, k])
            ax.plot(fpr, tpr, lw=1.8, color=CLASS_PALETTE[c], label=f"{n} (AUC {roc_auc_score(y == k, p3[:, k]):.2f})")
        ax.set_xlabel("false positive rate")
        ax.set_ylabel("true positive rate")
        ax.set_title(label)
        ax.legend(fontsize=8, loc="lower right", frameon=False)
    fig.suptitle(title, fontweight="bold")
    fig.tight_layout()
    run.fig(fig, fname)
    plt.show()


def error_analysis(run, d_va, y_va, p3):
    """Same file names and columns as Tier A's three-class error outputs."""
    d = d_va.copy()
    pred = p3.argmax(1)
    d["pred_label"] = [CLASS_ORDER[i] for i in pred]
    d["correct"] = pred == y_va
    d["confidence"] = p3.max(1)
    d["text_preview"] = d.text.str.slice(0, 300)
    errs = d[~d.correct].sort_values("confidence", ascending=False)
    run.csv(errs[["sample_id", "label", "slot_author", "slot_book", "pred_label", "confidence", "text_preview"]], run.tabs / "errors_val_three_class.csv")
    tables = {"by_class": d.groupby("label").correct.mean().reindex(CLASS_ORDER).rename("share_correct").to_frame(),
              "by_author": d.groupby(["slot_author", "label"]).correct.mean().unstack()[CLASS_ORDER],
              "by_book": d.groupby(["slot_book", "label"]).correct.mean().unstack()[CLASS_ORDER]}
    for nm, t in tables.items():
        run.csv(t.reset_index(), run.tabs / f"val_correct_{nm}_three_class.csv")
    print(f"Val errors: {len(errs)} of {len(d)}. Rows = true class, columns = predicted:")
    print(pd.crosstab(errs.label, errs.pred_label).to_string())
    for true in CLASS_ORDER:
        print(f"\n{true}, most confident mistakes:")
        for r in errs[errs.label == true].head(2).itertuples():
            print(f"- -> {r.pred_label} (p={r.confidence:.2f}): {r.text_preview[:200]}...")
    return tables


def styled_check(run, views):
    row = views.set_index("target").loc["styled_vs_plain"]
    lo, hi, ba = row["val_ba_lo"], row["val_ba_hi"], row["val_balanced_accuracy"]
    msg = f"STYLED vs PLAIN (from the three-class model): val balanced accuracy {ba:.3f} [{lo:.3f}, {hi:.3f}]"
    if lo <= .5 <= hi:
        msg += " -> interval contains 0.5: no evidence this model can tell imitation from default AI (report as a negative result)."
    elif ba > .5:
        msg += " -> above chance: the style prompt leaves a detectable trace."
    else:
        msg += " -> below chance."
    run.log.info(msg)
    print(msg)


def tier_comparison(run, fname="F04_tier_comparison"):
    """Every tier with saved three-class val predictions, on the same val rows. All views derived the same way."""
    d, y = get_xy(run.load("val"), MAIN_TARGET)
    rows = []
    for tier, label in (("tierA", "A: statistician"), ("tierB", "B: DAN"), ("tierC", "C: transformer")):
        p = run.root / "reports" / run.ds / f"task2_{tier}" / "tables" / f"val_predictions_{MAIN_TARGET}.csv"
        if not p.exists():
            run.log.warning("%s: no three-class val predictions found, skipped", tier)
            continue
        P = pd.read_csv(p).set_index("sample_id").reindex(d.sample_id)
        p3 = P[[f"proba_{n}" for n in NAMES]].to_numpy()
        if np.isnan(p3).any():
            run.log.warning("%s predictions do not match the current val rows: skipped", tier)
            continue
        rows.append(all_views(d, y, p3).assign(tier=label))
    T = pd.concat(rows, ignore_index=True)
    run.csv(T, run.tabs / "tier_comparison_val.csv")
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    views, tiers = ["three_class", "binary", "styled_vs_plain"], list(dict.fromkeys(T.tier))
    w = .8 / len(tiers)
    for i, tier in enumerate(tiers):
        x = T[T.tier == tier].set_index("target").reindex(views)
        pos = np.arange(3) + (i - (len(tiers) - 1) / 2) * w
        err = np.clip([x.val_balanced_accuracy - x.val_ba_lo, x.val_ba_hi - x.val_balanced_accuracy], 0, None)
        ax.bar(pos, x.val_balanced_accuracy, w, yerr=err, label=tier, capsize=3)
    for i, chance in enumerate((1 / 3, .5, .5)):
        ax.hlines(chance, i - .42, i + .42, color="#888", ls=":")
    ax.set_xticks(range(3), ["three classes (MAIN)", "human vs AI (derived)", "styled vs plain (derived)"])
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("balanced accuracy (val)")
    ax.set_title("Tiers compared on the same val paragraphs")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1))
    fig.tight_layout()
    run.fig(fig, fname)
    plt.show()
    return T


# ---------------- locked test
def run_test(run, predict_fn, unlock, force):
    """predict_fn(dataframe) -> three-class probabilities, using SAVED models only."""
    if not unlock:
        print("Test set is LOCKED. When all tiers are final, set UNLOCK_TEST = True in the config cell and re-run it, then this cell.")
        return None
    out = run.tabs / "test_results.json"
    if out.exists() and not force:
        raise RuntimeError("Test results already exist: the test set was already used once.")
    results, preds = {}, []
    for split in ("test_id", "test_ood"):
        d, y = get_xy(run.load(split), MAIN_TARGET)
        p3 = predict_fn(d)
        for r in all_views(d, y, p3).to_dict("records"):
            results[f"{r['target']}/{split}"] = {k.replace("val_", ""): v for k, v in r.items() if k not in ("target", "source") and pd.notna(v)}
        f = proba_frame(MAIN_TARGET, d, p3)
        f["split"], f["target"], f["y_true"], f["y_pred"] = split, MAIN_TARGET, y, p3.argmax(1)
        preds.append(f)
    run.csv(pd.concat(preds), run.tabs / "test_predictions.csv")
    run.text(out, json.dumps(results, indent=2))
    run.log.info("TEST evaluated once: %s", json.dumps(results))
    return pd.DataFrame(results).T


def test_figures(run):
    """Drawn from the saved test predictions, so re-running never re-evaluates the test set."""
    path = run.tabs / "test_predictions.csv"
    if not path.exists():
        print("No saved test predictions yet.")
        return
    P = pd.read_csv(path)
    data = {s: (g.y_true.to_numpy(), g[[f"proba_{n}" for n in NAMES]].to_numpy()) for s, g in P.groupby("split", sort=True)}
    confusion_figure(run, {s: (y, p.argmax(1)) for s, (y, p) in data.items()}, "F05_test_confusion", "F05 · Test confusion matrices")
    roc_figure(run, data, "F06_test_roc", "F06 · Test ROC curves (one class vs rest)")


# ---------------- manifest and git
def git_commit(root):
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None


def write_manifest(run, name, extra):
    packages = {p: pkg_version(p) for p in ["numpy", "pandas", "scikit-learn", "matplotlib", "torch", "transformers", "peft"]}
    outputs = {p.relative_to(run.root).as_posix(): sha256_file(p)
               for d in (run.tabs, run.figs, run.models) for p in sorted(d.rglob("*")) if p.is_file()}
    M = {"run_id": run.run_id, "dataset": run.ds, "notebook": run.notebook, "git_commit": git_commit(run.root),
         "env": {"python": sys.version.split()[0], "platform": platform.platform(), "packages": packages},
         "seed": SEED, "cv": f"GroupKFold({N_FOLDS}) by slot_book", "inputs_sha256": run.inputs,
         **extra, "outputs": outputs, "decisions": list(run.decisions.values())}
    run.text(run.report / name, json.dumps(M, indent=2, default=str))
    run.log.info("manifest written: %s", name)


def push_results(root, paths, msg, auth_url, token, email, name):
    """Commit the given result paths and push (Colab). The token is never printed."""
    assert "example.com" not in email, "Set GIT_EMAIL in the config cell first"

    def git(*a):
        r = subprocess.run(["git", *a], cwd=root, capture_output=True, text=True)
        print((r.stdout + r.stderr).replace(token, "***"))
        return r.returncode

    git("config", "user.email", email)
    git("config", "user.name", name)
    paths = [p for p in paths if (Path(root) / p).exists()]
    big = [str(f) for p in paths for f in [Path(root) / p, *(Path(root) / p).rglob("*")] if f.is_file() and f.stat().st_size > 50e6]
    assert not big, f"Too large for GitHub: {big}"
    git("add", "-f", *paths)
    git("commit", "-m", msg)
    if git("pull", "--rebase", "--autostash", auth_url) or git("push", auth_url, "HEAD"):
        raise RuntimeError("Pull/push failed: read the message above")
