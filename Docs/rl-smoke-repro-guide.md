# RL Smoke Repro Guide

このドキュメントは、「対照学習済みモデルから RL に進めるか」をこのリポジトリで丁寧に確認するための実行手順書です。

対象は次のユースケースです。

- 既存の contrastive run を `STYLE_RUN_NAME` で差し替えたい
- Docker 前提で RL の smoke run を安全に通したい
- 途中で失敗したときに、どこで止まっているかを切り分けたい

短いコマンド集だけ欲しい場合は [command.md](/home/jouta/onomatopoeia-gait-style-acquisition-cl-rl/Docs/command.md) を参照してください。ここでは、実行順、確認ポイント、期待される出力まで含めて説明します。

## 1. 何が揃っていれば良いか

この repo で RL smoke run を通すには、次の 4 つが必要です。

1. Docker で Isaac Sim / IsaacLab が起動できること
2. RL の base policy checkpoint が見つかること
3. contrastive run の成果物が見つかること
4. `STYLE_RUN_NAME` が期待どおり task の fallback を上書きしていること

今回の検証では、次の条件で動作確認済みです。

- GPU: `NVIDIA GeForce RTX 5090`
- Docker image: `onomatopoeia-archive:isaac`
- smoke task: `h1_vision_without_speedinput_exp_c_fixed03_res08_newenc`
- 検証した contrastive run:
  - `20260127_contrastive_vae_fine_lambda_vae_sarashina_fine_lv0.12_temp0.05_lc2.0_lv0.12_s43_f2000_full8000_full`

## 2. 実行前に知っておくこと

- host 側の IsaacLab 直実行は非推奨です。
  - この環境では `warp` や Torch/CUDA 相性で先に止まりやすく、Docker のほうが再現しやすいです。
- `STYLE_RUN_NAME` は RL で使う style encoder run を決める正式入口です。
  - task `h1_vision_without_speedinput_exp_c_fixed03_res08_newenc` を使っていても、最終的に使われる run 名は `STYLE_RUN_NAME` が優先されます。
- contrastive run を切り替えても、base policy checkpoint は別物です。
  - style encoder の成果物と、RL base policy checkpoint の両方が必要です。

## 3. まずやる最短ルート

最短で確認したい場合は、次の順で進めてください。

1. host 側 preflight
2. Docker コンテナ起動
3. `--preflight_only`
4. 10 iteration smoke run
5. `RUN.md` と `train.log` の確認

以下で順番に説明します。

## 4. host 側 preflight

repo root に移動します。

```bash
cd /home/jouta/onomatopoeia-gait-style-acquisition-cl-rl
```

まず Docker と GPU を確認します。

```bash
docker image ls onomatopoeia-archive:isaac
docker info | grep -i nvidia
nvidia-smi
```

次に、今回使う contrastive run を決めます。

```bash
export STYLE_RUN_NAME=20260127_contrastive_vae_fine_lambda_vae_sarashina_fine_lv0.12_temp0.05_lc2.0_lv0.12_s43_f2000_full8000_full
```

Hugging Face cache と contrastive 成果物、base policy checkpoint を確認します。

```bash
test -d /home/jouta/.cache/huggingface/hub

test -d /home/jouta/NaVILA-Bench/hoyo_v1_1/joint_training_results/"${STYLE_RUN_NAME}"
test -f /home/jouta/NaVILA-Bench/hoyo_v1_1/joint_training_results/"${STYLE_RUN_NAME}"/checkpoints/motionclip_full_joint_best.pth
test -f /home/jouta/NaVILA-Bench/hoyo_v1_1/joint_training_results/"${STYLE_RUN_NAME}"/checkpoints/sem_proj_joint_best.pth
test -f /home/jouta/NaVILA-Bench/hoyo_v1_1/joint_training_results/"${STYLE_RUN_NAME}"/latent_snapshot_final.npz
test -f /home/jouta/NaVILA-Bench/hoyo_v1_1/joint_training_results/"${STYLE_RUN_NAME}"/normalization_stats.json

test -f /home/jouta/NaVILA-Bench/logs/rsl_rl/h1_vision_rough/2024-11-03_15-08-09_height_scan_obst/model_4999_pad877_256.pt
```

この段階で `test` が失敗するなら、Docker に入る前にファイル配置を直します。

## 5. Docker コンテナを起動する

```bash
cd /home/jouta/onomatopoeia-gait-style-acquisition-cl-rl

docker run --rm -it --gpus all \
  --entrypoint /bin/bash \
  --network host \
  -e ACCEPT_EULA=Y \
  -e PRIVACY_CONSENT=Y \
  -e TORCHDYNAMO_DISABLE=1 \
  -e HF_HOME=/home/jouta/.cache/huggingface \
  -e HUGGINGFACE_HUB_CACHE=/home/jouta/.cache/huggingface/hub \
  -e TRANSFORMERS_CACHE=/home/jouta/.cache/huggingface/hub \
  -v /home/jouta:/home/jouta \
  -v "$(pwd)":/workspace/onomatopoeia-gait-style-acquisition-cl-rl \
  -w /workspace/onomatopoeia-gait-style-acquisition-cl-rl \
  onomatopoeia-archive:isaac
```

コンテナに入ったら、毎回この環境変数を入れます。

```bash
export REPO_ROOT=/workspace/onomatopoeia-gait-style-acquisition-cl-rl
export ISAACLAB_ROOT=/home/jouta/IsaacLab
export ISAACLAB_SH="${ISAACLAB_ROOT}/isaaclab.sh"
export ONOMATOPOEIA_GAIT_ROOT="${REPO_ROOT}"

export STYLE_RUN_NAME=20260127_contrastive_vae_fine_lambda_vae_sarashina_fine_lv0.12_temp0.05_lc2.0_lv0.12_s43_f2000_full8000_full
export STYLE_CENTROID_MODE=centroid
```

## 6. コンテナ内 preflight

最初に学習を走らせず、preflight だけ実行します。

```bash
"${ISAACLAB_SH}" -p "${REPO_ROOT}/legged-loco/scripts/train.py" \
  --task h1_vision_without_speedinput_exp_c_fixed03_res08_newenc \
  --num_envs 2 \
  --max_iterations 10 \
  --history_length 9 \
  --seed 42 \
  --terrain flat \
  --headless \
  --preflight_only
```

期待する出力は次のような形です。

```text
[PREFLIGHT] PASS
[PREFLIGHT] style_run_name: <STYLE_RUN_NAME>
[PREFLIGHT] style_run_dir: <.../hoyo_v1_1/joint_training_results/...>
[PREFLIGHT] base_policy_checkpoint: <.../model_4999_pad877_256.pt>
[PREFLIGHT][INFO] STYLE_RUN_NAME override active: ...
[PREFLIGHT][INFO] CUDA available: NVIDIA GeForce RTX 5090
[PREFLIGHT][INFO] Hugging Face cache: ...
[PREFLIGHT][INFO] Docker runtime detected.
```

もし `PREFLIGHT FAIL` が出たら、まだ学習前で止まっています。まずそこを直してください。

## 7. `PREFLIGHT FAIL` の見方

よくある失敗は次の 3 つです。

### 1. style run が存在しない

```text
[PREFLIGHT][ERROR] Style run directory not found: ...
```

対処:

- `STYLE_RUN_NAME` の typo を疑う
- `hoyo_v1_1/joint_training_results/<STYLE_RUN_NAME>` の存在を確認する

### 2. 成果物が足りない

```text
[PREFLIGHT][ERROR] Missing style artifact: .../motionclip_full_joint_best.pth
```

対処:

- 対象 run が本当に完成済みか確認する
- 必須なのは次の 4 つ
  - `checkpoints/motionclip_full_joint_best.pth`
  - `checkpoints/sem_proj_joint_best.pth`
  - `latent_snapshot_final.npz`
  - `normalization_stats.json`

### 3. base policy checkpoint が無い

```text
[PREFLIGHT][ERROR] Base policy checkpoint not found: ...
```

対処:

- `logs/rsl_rl/h1_vision_rough/.../model_4999_pad877_256.pt` の存在を確認する
- 外部 symlink が切れていないか確認する

## 8. smoke run を実行する

preflight が通ったら、そのまま smoke run に進みます。

```bash
"${ISAACLAB_SH}" -p "${REPO_ROOT}/legged-loco/scripts/train.py" \
  --task h1_vision_without_speedinput_exp_c_fixed03_res08_newenc \
  --num_envs 2 \
  --max_iterations 10 \
  --save_interval 20 \
  --history_length 9 \
  --run_name smoke_style_override_20260318 \
  --seed 42 \
  --terrain flat \
  --headless \
  --logger tensorboard \
  --style_reward_mode hardneg \
  --style_neg_weight 0.3 \
  --style_neg_margin 0.05 \
  --style_weight 6.0 \
  --style_beta_text 0.0 \
  --style_beta_teacher_motion 1.0
```

この task は baseline に固定し、encoder run だけ `STYLE_RUN_NAME` で差し替える運用にします。

## 9. smoke run が通ったか確認する

出力ディレクトリを特定します。

```bash
RUN_DIR=$(find "${REPO_ROOT}/logs/rsl_rl/h1_vision_rough_res08_newenc" -maxdepth 1 -type d | sort | tail -n 1)
echo "${RUN_DIR}"
```

最低限、次があれば smoke run は成立です。

- `RUN.md`
- `train.log`
- `params/env.yaml`
- `params/agent.yaml`
- `model_0.pt`
- 最終 checkpoint 例: `model_9.pt`

確認コマンド:

```bash
ls -1 "${RUN_DIR}"
sed -n '1,160p' "${RUN_DIR}/RUN.md"
tail -n 120 "${RUN_DIR}/train.log"
```

今回こちらで確認できた run では、`RUN.md` に次の情報が残りました。

- Task
- Seed
- effective `STYLE_RUN_NAME`
- style run directory
- base policy checkpoint
- last checkpoint path

## 10. 成功時の見え方

smoke run が進んでいれば、`train.log` に次のような流れが出ます。

1. `PREFLIGHT PASS`
2. Observation / Reward / Command manager の一覧
3. base policy checkpoint の load
4. `Learning iteration 0/10`
5. `Learning iteration 1/10`
6. ...
7. `model_9.pt` の生成

完全な性能評価はこの段階では不要です。まずは「対照学習済みモデルを使った RL が起動し、数 iteration 回る」ことを確認します。

## 11. 本学習へ進むときの基本方針

smoke run が通ったら、基本的には次の差分だけです。

- `--num_envs 2` → `2048`
- `--max_iterations 10` → `3000`
- `--logger tensorboard` → `wandb`
- `--run_name` を本番用に変更

本学習コマンド自体は [command.md](/home/jouta/onomatopoeia-gait-style-acquisition-cl-rl/Docs/command.md) にまとめています。

## 12. よくある詰まりどころ

### host 側で止まる

症状:

- `warp` が無い
- Torch/CUDA で落ちる

対処:

- host 直実行をやめて Docker に切り替える

### 起動に時間がかかる

症状:

- Isaac Sim startup に数分かかる
- Hugging Face 周りで初回待ちが長い

対処:

- `HF_HOME` / `HUGGINGFACE_HUB_CACHE` を mount してキャッシュを使う
- まずは `--preflight_only` で失敗を早める

### preflight は通るが学習が進まない

対処:

- `RUN.md` と `train.log` を確認する
- まずは `model_0.pt` が出ているかを見る
- `model_9.pt` まで出ていれば smoke run は成立とみなしてよい

## 13. まずコピペするならこれ

コンテナ起動後に、最初にこの 2 本を実行すれば大丈夫です。

```bash
export REPO_ROOT=/workspace/onomatopoeia-gait-style-acquisition-cl-rl
export ISAACLAB_ROOT=/home/jouta/IsaacLab
export ISAACLAB_SH="${ISAACLAB_ROOT}/isaaclab.sh"
export ONOMATOPOEIA_GAIT_ROOT="${REPO_ROOT}"
export STYLE_RUN_NAME=20260127_contrastive_vae_fine_lambda_vae_sarashina_fine_lv0.12_temp0.05_lc2.0_lv0.12_s43_f2000_full8000_full
export STYLE_CENTROID_MODE=centroid
```

```bash
"${ISAACLAB_SH}" -p "${REPO_ROOT}/legged-loco/scripts/train.py" \
  --task h1_vision_without_speedinput_exp_c_fixed03_res08_newenc \
  --num_envs 2 \
  --max_iterations 10 \
  --history_length 9 \
  --seed 42 \
  --terrain flat \
  --headless \
  --preflight_only
```

```bash
"${ISAACLAB_SH}" -p "${REPO_ROOT}/legged-loco/scripts/train.py" \
  --task h1_vision_without_speedinput_exp_c_fixed03_res08_newenc \
  --num_envs 2 \
  --max_iterations 10 \
  --save_interval 20 \
  --history_length 9 \
  --run_name smoke_style_override_20260318 \
  --seed 42 \
  --terrain flat \
  --headless \
  --logger tensorboard \
  --style_reward_mode hardneg \
  --style_neg_weight 0.3 \
  --style_neg_margin 0.05 \
  --style_weight 6.0 \
  --style_beta_text 0.0 \
  --style_beta_teacher_motion 1.0
```
