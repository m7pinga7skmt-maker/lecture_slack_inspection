## 最終課題での取り組み

### 取り組んだ課題と内容

Slack投稿の違反検知を、OpenAI APIからAmazon Bedrock（Nova Lite）に差し替え、言語による精度差と誤検知を減らす改善を行った。提供された架空投稿354件（6言語）で、ベースライン測定から改善までを1変数ずつ測って進めた。

開発と評価はローカルPCに環境を構築して行い、判定はAWS Bedrock、提出はGitHubへpushする形とした。Codespacesの無料枠を使い切ったことがきっかけだったが、結果として繰り返し評価を回しやすくなった。

### 判定方式の変更点

- Bedrock判定モードを追加（既存モードは残した）
- 投稿を英語に翻訳してから判定する前処理を追加
- 違反の報告・ルール質問・引用と、違反行為そのものを区別する方針を追加
- 方針プロンプトと条文ガイドを英語化
- 条文選択の候補にキーワードと例を追加
- 判定を操作する指示文を取り除く対策を追加
- Bedrock呼び出し失敗時に1秒待って1回再試行

### 評価の実行手順

1. AWS SSOでログインし、`AWS_PROFILE`を設定する
2. `evals/promptfoo/datasets/`に評価データCSVを置く
3. `python load_dataset.py datasets/eval_posts.csv`でテストケースを作る
4. `npx promptfoo eval --no-cache -o output/results.json`で評価する
5. `python summarize-by-provider.py output/results.json`で集計する

### 結果

|  | 取りこぼし | 誤検知 | 再現率 | 適合率 | 条文の一致 |
|---|---:|---:|---:|---:|---:|
| ベースライン | 10 | 17 | 0.935 | 0.894 | 124/143 |
| 改善後 | 3 | 14 | 0.980 | 0.915 | 126/150 |

費用は1件あたり約$0.00025でほぼ同じ、判定時間の中央値は1.07秒から2.24秒になった。テストは173件合格。

### 特に評価してほしいポイント

- 1変数ずつ変えて測り、悪化した実験は巻き戻した進め方
- 言語差の解消（スワヒリ語の取りこぼし5件→1件）
- 失敗した実験も記録に残したこと

---

## ディレクトリ構成

```
lecture_slack_inspection/
├── .github/               # GitHub Actions ワークフロー
├── contracts/             # API仕様・スキーマ・テストデータ
│   ├── specs/             # Markdown仕様書
│   ├── schemas/           # JSONスキーマ
│   └── fixtures/          # テスト用JSONフィクスチャ
├── evals/                 # プロンプト評価（promptfoo）
│   └── promptfoo/         # 評価設定・テストケース
├── infra/                 # AWS CDK インフラ定義
│   ├── stacks/            # CDKスタック
│   └── tests/             # インフラテスト
├── lambda/                # Lambda アプリケーション
│   ├── app_alert/         # 警告通知（承認ボタン）
│   ├── app_batch/         # バッチ処理（定期スキャン）
│   ├── app_inspect/       # 投稿検査（Events API）
│   ├── app_oauth/         # OAuth認証
│   ├── app_remind/        # リマインダー通知
│   ├── common/            # 共通モジュール
│   └── Dockerfile         # Lambdaコンテナ定義
├── prompt_engineering/    # プロンプトエンジニアリング
├── tests/                 # テストコード
│   ├── conftest.py        # pytest設定
│   ├── unit/              # ユニットテスト
│   └── integration/       # 統合テスト
├── requirements.txt       # 共通依存
└── README.md              # 本ファイル
```

---

## Lambda アプリケーション一覧

| Lambda | 役割 | トリガー |
|--------|------|----------|
| `app_inspect` | 投稿検査・違反判定 | Slack Events API |
| `app_alert` | 警告通知（承認ボタン） | Slack Interactive |
| `app_remind` | リマインダー送信 | スケジュール |
| `app_batch` | 一括スキャン処理 | スケジュール |
| `app_oauth` | ワークスペース認証 | Slack OAuth |

---

## 詳細ディレクトリ

### `contracts/`
API仕様・スキーマ・テストデータを管理。

| ディレクトリ | 説明 |
|-------------|------|
| `specs/` | Markdown仕様書（Block Kit、Lambda入力） |
| `schemas/` | JSONスキーマ（データ検証） |
| `fixtures/` | テスト用JSONデータ |

### `evals/`
プロンプト評価・改善。

- `promptfoo/`: 評価設定とテストケース
- 評価対象: `lambda/app_inspect/services/data/prompts/`

### `infra/`
AWSインフラ（CDK）。

- `stacks/`: API Gateway、Lambda、IAM定義
- `tests/`: CDKユニットテスト

### `lambda/`
アプリケーションコード（Bot本体）。

#### `app_inspect/` - 投稿検査
| ファイル | 説明 |
|----------|------|
| `handler.py` | Lambdaエントリーポイント |
| `services/inspection_flow.py` | 検出フロー制御 |
| `services/violation_detector.py` | 違反検出 |
| `services/moderation.py` | モデレーション処理 |
| `services/violation_transition.py` | 状態遷移 |
| `components/slack_builder.py` | Slackメッセージ構築 |
| `components/slack_event_parser.py` | イベント解析 |

#### `app_alert/` - 警告通知
| ファイル | 説明 |
|----------|------|
| `handler.py` | Lambdaエントリーポイント |
| `services/actions.py` | ボタンアクション処理 |

#### `app_remind/` - リマインダー
| ファイル | 説明 |
|----------|------|
| `handler.py` | Lambdaエントリーポイント |
| `services/reminder.py` | リマインダーロジック |

#### `app_batch/` - バッチ処理
| ファイル | 説明 |
|----------|------|
| `handler.py` | Lambdaエントリーポイント |
| `services/scanner.py` | スキャンロジック |

#### `app_oauth/` - OAuth認証
| ファイル | 説明 |
|----------|------|
| `handler.py` | Lambdaエントリーポイント |

#### `common/` - 共通モジュール
| ファイル | 説明 |
|----------|------|
| `notion_client.py` | Notion APIクライアント |
| `slack_utils.py` | Slackユーティリティ |
| `template_manager.py` | テンプレート管理 |
| `secret_manager.py` | シークレット管理 |
| `observability.py` | ログ・メトリクス |
| `health.py` | ヘルスチェック |

### `tests/`
テストコード。

| ディレクトリ | 説明 |
|-------------|------|
| `conftest.py` | pytest設定・フィクスチャー |
| `unit/` | ユニットテスト |
| `integration/` | 連携テスト・契約検証 |

---

### プロンプト更新
- 本番: `lambda/app_inspect/services/data/prompts/`
- 評価: `evals/promptfoo/`

### テスト追加
- ユニット: `tests/unit/test_<app>.py`
- 統合: `tests/integration/`
- 契約: `tests/integration/test_a_to_b_flow_contract.py`

### ログ確認
- `lambda/common/observability.py`で構造化ログ
- CloudWatch Logsで参照