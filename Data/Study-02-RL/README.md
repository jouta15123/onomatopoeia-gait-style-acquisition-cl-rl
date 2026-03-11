# Study-02: RL

## Contents

- `code/legged-loco/scripts/`: 学習・評価・可視化スクリプト
- `code/legged-loco/src/`: 付随リソース

## Entry Points

- `code/legged-loco/scripts/train.py`
- `code/legged-loco/scripts/eval_motion.py`
- `code/legged-loco/scripts/eval_style_per_onomatopoeia.py`

互換パス経由でも以下で起動できます。

- `legged-loco/scripts/train.py`
- `legged-loco/scripts/eval_motion.py`
- `legged-loco/scripts/eval_style_per_onomatopoeia.py`

## Notes

- `logs/`, `wandb/`, `eval_results/` は本アーカイブに含めていません。
- 実行には IsaacLab / IsaacSim 側の実行環境が別途必要です。
- ルート `Dockerfile` は元環境を維持しつつ、再編後ディレクトリ用の互換パスを追加しています。
- ローカル依存コードとして `isaaclab_exts/omni.isaac.leggedloco` と `scripts/rsl_rl` を同梱しています。
- 新配置の `code/legged-loco/scripts/*.py` から起動しても、archive ルートの `hoyo_v1_1`, `configs`, `isaaclab_exts`, `scripts/rsl_rl` を解決できるようにしています。
- RTX 5090 では host 側の IsaacLab より、ルート `Dockerfile` から作成した `onomatopoeia-archive:isaac` を推奨します。
- 5090 向けに有効だった条件は `TORCHDYNAMO_DISABLE=1` と Hugging Face cache mount です。
- 10 iteration の smoke run と本学習コマンドは [command.md](/home/jouta/onomatopoeia-gait-style-acquisition-cl-rl/Docs/command.md) を参照してください。
