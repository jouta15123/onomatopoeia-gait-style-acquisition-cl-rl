# Study-01: Contrastive Learning

## Contents

- `code/hoyo_v1_1/models/`: 学習・モデル実装
- `code/hoyo_v1_1/viz/`: 評価・可視化スクリプト
- `code/hoyo_v1_1/data/`: HOYO 入力データ
- `code/hoyo_v1_1/joint_training_results/`: 学習成果物（ローカル実体へのリンク可）

## Entry Points

- `code/hoyo_v1_1/models/train_motionclip_joint.py`
- `code/hoyo_v1_1/models/optuna_motionclip.py`
- `code/hoyo_v1_1/viz/evaluate_retrieval.py`
- `code/hoyo_v1_1/viz/plot_latent_spaces.py`

## Notes

- `data/` は archive 側に配置しています。
- `joint_training_results/` は容量が大きいため、ローカル実体への symlink 運用を許容しています。
