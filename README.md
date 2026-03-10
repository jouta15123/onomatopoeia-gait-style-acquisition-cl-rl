# オノマトペの歩容スタイルの獲得 Archive

このブランチ（`archive/research-20260304`）は、研究アーカイブ用途に再編した軽量構成です。
開発用の大容量生成物（`logs/`, `eval_results/`, `wandb/` など）は含めていません。

## 主要ディレクトリ

- `Thesis/`: 卒論・概要資料（TeX/図/最終PDF）
- `Paper/`: 論文メモ・下書き
- `Data/`: 最小再現セット（対照学習/RL/共通設定）
- `Others/`: 研究運用ドキュメント

## 参照マップ

旧パスから新パスへの対応は [`MIGRATION_MAP.md`](./MIGRATION_MAP.md) を参照してください。

## 最小再現の入口

- Contrastive: `Data/Study-01-Contrastive/README.md`
- RL: `Data/Study-02-RL/README.md`
- 共通設定: `Data/Common/README.md`

## 互換パス

再編後の `Data/Study-*` 構成を正としつつ、既存の研究メモやコマンドが参照していた旧パスも使えるように互換レイヤーを残しています。

- `hoyo_v1_1` -> `Data/Study-01-Contrastive/code/hoyo_v1_1`
- `legged-loco` -> `Data/Study-02-RL/code/legged-loco`
- `configs` -> `Data/Common/configs`
- `scripts/experiments` -> `Data/Common/scripts/experiments`

また、実行に必要なソースコードとして以下をアーカイブ内に保持しています。

- `MotionCLIP/`
- `isaaclab_exts/omni.isaac.leggedloco/`
- `isaaclab_exts/omni.isaac.vlnce/`
- `isaaclab_exts/omni.isaac.matterport/`
- `scripts/rsl_rl/`

## データの扱い

実行性より先に「必要なデータが見えること」を優先し、データは次の 2 段構成にしています。

- 同梱: `hoyo_v1_1/data`
  - HOYO の入力データ本体。archive 内に配置しています。
- ローカル実体へのリンク: `hoyo_v1_1/joint_training_results`, `logs`, `eval_results`
  - 容量が大きいため archive 内には重複コピーせず、同一マシン上の元実体を参照します。

目安サイズ:

- `hoyo_v1_1/data`: 約 19MB
- `hoyo_v1_1/joint_training_results`: 約 371GB
- `logs`: 約 5.4GB
- `eval_results`: 約 2.0GB

## Docker で環境構築

このブランチには、元の研究環境構築手順を維持した `Dockerfile` を含めています。
（ディレクトリ再編に合わせた互換パスのみ追加）

### 1. イメージ作成

```bash
docker build -t onomatopoeia-archive:isaac .
```

### 2. コンテナ起動

GPU を使う場合:

```bash
docker run --rm -it --gpus all \
  --entrypoint /bin/bash \
  --network host \
  -e ACCEPT_EULA=Y -e PRIVACY_CONSENT=Y \
  -e TORCHDYNAMO_DISABLE=1 \
  -e HF_HOME=/home/jouta/.cache/huggingface \
  -e HUGGINGFACE_HUB_CACHE=/home/jouta/.cache/huggingface/hub \
  -e TRANSFORMERS_CACHE=/home/jouta/.cache/huggingface/hub \
  -v /home/jouta:/home/jouta \
  -v $(pwd):/workspace/onomatopoeia-gait-style-acquisition-cl-rl \
  -w /workspace/onomatopoeia-gait-style-acquisition-cl-rl \
  onomatopoeia-archive:isaac
```

GPU なしの場合:

```bash
docker run --rm -it \
  -v $(pwd):/workspace/onomatopoeia-gait-style-acquisition-cl-rl \
  -w /workspace/onomatopoeia-gait-style-acquisition-cl-rl \
  onomatopoeia-archive:isaac
```

### 3. 動作確認例

論文ビルド（pLaTeX 系）:

```bash
cd Thesis/BachelorThesis_2025
latexmk main.tex
```

対照学習側スクリプトのヘルプ確認:

```bash
cd /workspace/onomatopoeia-gait-style-acquisition-cl-rl
python Data/Study-01-Contrastive/code/hoyo_v1_1/models/train_motionclip_joint.py --help
```

互換パス経由でも同じスクリプトを起動できます:

```bash
cd /workspace/onomatopoeia-gait-style-acquisition-cl-rl
python hoyo_v1_1/models/train_motionclip_joint.py --help
```

### 4. 注意点

- このアーカイブは `logs/`, `eval_results/`, `wandb/`, 学習済みチェックポイントを含みません。
- ただし、ローカル運用用に `logs`, `eval_results`, `hoyo_v1_1/joint_training_results` は symlink で参照する構成にできます。
- `isaaclab_exts/omni.isaac.vlnce/assets/` は容量削減のため空です。必要データを別途配置してください。
- RL の本実行（IsaacLab / IsaacSim 連携）には、GPU・NVIDIA Container Toolkit・`isaacsim` を含む関連資産が必要です。
- `--help` だけでも RL スクリプトは `isaaclab.app.AppLauncher` を import するため、IsaacSim 側の Python 実行環境が必要です。
- RTX 5090 では host 側の IsaacLab (`torch 2.5.1+cu118`) は非推奨です。Docker 側の `torch 2.10+cu128` と `TORCHDYNAMO_DISABLE=1` を使う前提で確認しています。
- 5090 向けの実行コマンドと smoke run は [Others/Docs/command.md](/home/jouta/onomatopoeia-gait-style-acquisition-cl-rl/Others/Docs/command.md) を参照してください。

## 含めていないもの

以下は容量削減のためこのブランチには含めていません。

- `logs/`, `eval_results/`, `wandb/`
- `hoyo_v1_1/joint_training_results/`, `hoyo_v1_1/log/`, `hoyo_v1_1/proto_training_results/`
- `legged-loco/logs/`, `legged-loco/wandb/`, `legged-loco/eval_results/`
- `isaaclab_exts/omni.isaac.vlnce/assets/`, `_extracted/`

必要な生成物は外部バックアップ（ローカル保管・共有ストレージ）から復元してください。

# onomatopoeia-gait-style-acquisition-cl-rl
