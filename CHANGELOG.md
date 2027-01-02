# 変更履歴

## 2027-01-02　4部門の成果を追加

- [全体まとめ](docs/results/README.md)と、[ツツジ](docs/results/tsutsuji/README.md)、[メイメイ](docs/results/meimei/README.md)、[アリサエマ](docs/results/arisaema/README.md)、[Live2D風エンジン](docs/results/engine/README.md)のまとめを追加。原画、比較画像、動く見本は作者の指定で掲載した。画像は[CC0の対象外](RIGHTS.md)。
- 一部のPNGは表示用にWebPへ変換した。既存の研究記録と数値は変更していない。

## 2027-01-02　メイメイとアリサエマの制作事例

- [症状別の比較](docs/live2d/cases/README.md)と、[メイメイ12章](docs/live2d/cases/meimei.md)、[アリサエマ14章](docs/live2d/cases/arisaema.md)を追加。2Dの143記録と共通技術の7記録から、各章へ戻れるようにした。
- アリサエマ69件、メイメイ18件の確認手順を版別資料で補い、51件の記録に計測条件・結果・考察を追記。両集計には重複あり。出典113件と比較元を含む数値189項目を追加した。試験の新規実行は含まない。
- [事例データの更新手順](data/README.md)と自動検査を追加。人物・章・指標・課題の取り違え、重複、参照漏れを検出する。

## 2027-01-02　ツツジの直近3版を再生成

- [第94〜96版の依存関係と再生成検査](docs/3d/experiments/TSU-VRM-REBUILD.md)に、旧連番なしで保存版と一致した入力構成と、第96版の実行時に不足したモジュールを記録した。

## 2027-01-02　ツツジの一時出力を再検査

- [頭部回転の補間画像](docs/3d/experiments/TSU-TURN-QA.md)の転記先を追跡し、区間ごとの一時出力と、停止表示や後続の補間に必要な連番を区別した。

## 2027-01-02　制作データの復元性を検査

- [3D保全検査](docs/3d/experiments/VRM-RESTORE-01.md)で本体、開封結果、外部依存を再照合し、既存の問題を記録した。

- [世代管理と調査手順](docs/common/automation/storage.md)を追加。[ZIP全体の復元検査](docs/common/experiments/X-ZIP-RECOVERY.md)では素材照合と圧縮後の一致を別々に記録した。

- [メイメイのP2D](docs/live2d/experiments/P2D-AUDIT-MEIMEI.md)で高精細な格納画像を検出。[読込検査](tools/live2d/p2d_audit.py)を追加。
- [カガチ v1〜14](docs/3d/evaluation/kagachi-v01-14.md)を再確認。同容量でも内容の異なる版を識別した。
- ツツジの[初期短編](docs/3d/experiments/TSU-FILM-BASE.md)、[V8](docs/3d/experiments/TSU-FILM-08.md)、[V9](docs/3d/experiments/TSU-FILM-09.md)で既存媒体を復号。生成処理だけでは埋まらない区間と、保持する旧版の依存を記録した。

## 2027-01-02　版ごとの目的と判断根拠を追補

- 制作時の会話、メモ、検証記録、公開コミットを照合し、[3Dの版別履歴](docs/3d/characters/README.md)と[共通実験](docs/common/experiments/README.md)の計215件に目的や背景、実装、改善・失敗の理由を補足。初回集約時の数値・判定と研究IDを維持した。
- 人の所見と測定値を分け、ツツジの[表示側の補正](docs/3d/experiments/TSU-94.md)から[VRM単体の修正](docs/3d/experiments/TSU-96.md)へ移った理由を記載した。
- [台帳の自動テスト](tools/common/test_catalog.py)に、人物IDの参照切れ、測定条件の欠落、指標の紐付け違い、自己参照を追加した。

## 2027-01-02　初回集約

- [3D制作とVRMの手引き](docs/3d/README.md)、[共通技術の計測手順](docs/common/README.md)、独立検査用のツールを収録。
- 分割PSDの審査工程、H系列の保存済み試験、E1〜E52とその後のキャラクター別ラボを[2D研究](docs/live2d/README.md)から参照可能にした。
- [6台帳](data/README.md)とSchemaを導入。実験の版、条件付き指標、失敗、未収集の原本を分離。新旧の判断を関連IDでつないだ。
- 既存の[定期調査](docs/research/INDEX.md)、[ツツジ手順書](VRM_TSUTSUJI_AI_MANUAL.md)、[演出手順書](ACT_SHOWCASE_AI_MANUAL.md)、動画を元の位置に維持。

過去の調査日と今回の登録日は異なる。個別の検証日が不明な場合はファイル日時から推定しない。
