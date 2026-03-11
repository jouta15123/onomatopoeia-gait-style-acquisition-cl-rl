# Command Reference

H1 ロボットの style-aware RL を Docker で回すための実行コマンド集です。

## 前提

- repo root: `/home/jouta/onomatopoeia-gait-style-acquisition-cl-rl`
- Docker image 名: `onomatopoeia-archive:isaac`
- RTX 5090 系では `TORCHDYNAMO_DISABLE=1` を付ける前提
- Hugging Face の初回ダウンロード待ちが長いので cache mount を推奨

## 1. Docker image を作る

```bash
cd /home/jouta/onomatopoeia-gait-style-acquisition-cl-rl
docker build -t onomatopoeia-archive:isaac .
```

## 2. GPU 付きでコンテナを起動する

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

## 3. コンテナ内の基本環境変数

```bash
export REPO_ROOT=/workspace/onomatopoeia-gait-style-acquisition-cl-rl
export ISAACLAB_ROOT=/home/jouta/IsaacLab
export ISAACLAB_SH="${ISAACLAB_ROOT}/isaaclab.sh"
export ONOMATOPOEIA_GAIT_ROOT="${REPO_ROOT}"

export WANDB_ENTITY=jouta15123-osaka-univercity
export STYLE_RUN_NAME=20260109_optuna_trial1_full
export STYLE_CENTROID_MODE=centroid
```

`STYLE_RUN_NAME` は RL で使う MotionCLIP 側 run 名です。新しい encoder を使う場合はここを差し替えます。

## 4. RL smoke run

2026-03-10 に実行確認した 10 iteration の smoke run です。

```bash
cd "${REPO_ROOT}"

"${ISAACLAB_SH}" -p "${REPO_ROOT}/legged-loco/scripts/train.py" \
  --task h1_vision_without_speedinput_exp_c_fixed03_res08_newenc \
  --num_envs 2 \
  --max_iterations 10 \
  --save_interval 20 \
  --history_length 9 \
  --run_name smoke_10iter_hfcache_20260310_131426 \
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

出力先の例:

```bash
${REPO_ROOT}/legged-loco/logs_local/rsl_rl/h1_vision_rough_res08_newenc/
```

## 5. 本学習: residual RL

style encoder を固定した residual 学習です。

```bash
cd "${REPO_ROOT}"

"${ISAACLAB_SH}" -p "${REPO_ROOT}/legged-loco/scripts/train.py" \
  --task h1_vision_without_speedinput_exp_c_fixed03_res08_newenc \
  --num_envs 2048 \
  --max_iterations 3000 \
  --save_interval 200 \
  --history_length 9 \
  --run_name 2026-03-10_res08_newenc_seed42 \
  --seed 42 \
  --terrain flat \
  --headless \
  --logger wandb \
  --log_project_name StyleWalker_RL_fixed \
  --style_reward_mode hardneg \
  --style_neg_weight 0.3 \
  --style_neg_margin 0.05 \
  --style_weight 6.0 \
  --style_beta_text 0.0 \
  --style_beta_teacher_motion 1.0
```

legacy 報酬比較:

```bash
"${ISAACLAB_SH}" -p "${REPO_ROOT}/legged-loco/scripts/train.py" \
  --task h1_vision_without_speedinput_exp_c_fixed03_res08_newenc \
  --num_envs 2048 \
  --max_iterations 3000 \
  --save_interval 200 \
  --history_length 9 \
  --run_name 2026-03-10_res08_newenc_legacy_seed42 \
  --seed 42 \
  --terrain flat \
  --headless \
  --logger wandb \
  --log_project_name StyleWalker_RL_fixed \
  --style_reward_mode legacy \
  --style_weight 6.0 \
  --style_beta_text 0.0 \
  --style_beta_teacher_motion 1.0
```

full fine-tune 比較:

```bash
"${ISAACLAB_SH}" -p "${REPO_ROOT}/legged-loco/scripts/train.py" \
  --task h1_vision_without_speedinput_exp_c_fixed03_fullft_newenc \
  --num_envs 2048 \
  --max_iterations 3000 \
  --save_interval 200 \
  --history_length 9 \
  --run_name 2026-03-10_fullft_newenc_seed42 \
  --seed 42 \
  --terrain flat \
  --headless \
  --logger wandb \
  --log_project_name StyleWalker_RL_fixed \
  --style_reward_mode hardneg \
  --style_neg_weight 0.3 \
  --style_neg_margin 0.05 \
  --style_weight 6.0 \
  --style_beta_text 0.0 \
  --style_beta_teacher_motion 1.0
```

## 6. 評価

smoke run や本学習の run を評価する例です。

```bash
cd "${REPO_ROOT}"

"${ISAACLAB_SH}" -p "${REPO_ROOT}/legged-loco/scripts/eval_motion.py" \
  --task h1_vision_without_speedinput_exp_c_fixed03_res08_newenc \
  --load_run 2026-03-10_res08_newenc_seed42 \
  --checkpoint model_2999.pt \
  --num_envs 16 \
  --eval_steps 500 \
  --terrain flat \
  --history_length 9 \
  --lin_vel_x 0.3 \
  --lin_vel_y 0.0 \
  --ang_vel_z 0.0 \
  --output_dir eval_results/motion/h1_vision_res08_newenc/model_2999 \
  --headless
```

onomatopoeia ごとの style 評価を回す場合:

```bash
"${ISAACLAB_SH}" -p "${REPO_ROOT}/legged-loco/scripts/eval_style_per_onomatopoeia.py" \
  --task h1_vision_without_speedinput_exp_c_fixed03_res08_newenc \
  --load_run 2026-03-10_res08_newenc_seed42 \
  --checkpoint model_2999.pt \
  --num_envs 16 \
  --terrain flat \
  --history_length 9 \
  --headless
```

## 7. stage 実験の補助スクリプト

`Data/Common/scripts/experiments/run_h1_style_separation.sh` で armA/armB/armC の preflight, stage1, stage2 をまとめて回せます。

```bash
cd "${REPO_ROOT}"

export REPO_ROOT="${REPO_ROOT}"
export ISAACLAB_SH="${ISAACLAB_SH}"
export STYLE_CENTROID_MODE=centroid
export LOG_PROJECT_NAME=StyleWalker_RL_fixed

bash Data/Common/scripts/experiments/run_h1_style_separation.sh preflight
bash Data/Common/scripts/experiments/run_h1_style_separation.sh stage1-train
bash Data/Common/scripts/experiments/run_h1_style_separation.sh stage1-eval
STAGE2_ARMS=armB,armC bash Data/Common/scripts/experiments/run_h1_style_separation.sh stage2-train
STAGE2_ARMS=armB,armC bash Data/Common/scripts/experiments/run_h1_style_separation.sh stage2-eval
```

## 8. よく使う出力先

```bash
${REPO_ROOT}/legged-loco/logs_local/rsl_rl/
${REPO_ROOT}/eval_results/
${REPO_ROOT}/hoyo_v1_1/joint_training_results/
```

## 9. 注意

- `legged-loco/scripts/train.py --help` だけでも `isaaclab.app.AppLauncher` を通るので、IsaacSim なしの素の Python では起動しません。
- 5090 では host 側の `torch 2.5.1+cu118` より、Docker 側の `torch 2.10+cu128` 前提が安全です。
- 初回は Hugging Face 側のモデル取得で時間がかかります。
