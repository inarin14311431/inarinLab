# 研究台帳 v1

台帳のうち、独自の研究成果・検証方法・測定データは CC0 1.0 です。キャラクターの創作的な表現、参照先の制作素材や第三者の資料などは含みません。[利用条件と適用範囲](../RIGHTS.md)をご確認ください。

UTF-8のJSON配列を正本とする。全ファイルのIDは共通の名前空間にあり、パスはリポジトリのルート基準。Sitesなどの読込先では、まず各配列をIDで辞書にして相互参照を解決する。公開データだけで読み取れる。今回Sitesの変更は行っていない。

| ファイル | 主な項目・用途 |
|---|---|
| [characters.json](characters.json) | 別名 `aliases`、対象分野 `fields` と版別ID。複数分野なら `field` は common |
| [experiments.json](experiments.json) | 目的、背景、方法、環境、実装、結果、改善、悪化、考察、採否、課題、次手、根拠、媒体名 |
| [metrics.json](metrics.json) | `experimentId` ごとの `value`、`unit`、`condition`。推定値はタグを確認。目標や設定だけの数値は実装・方法に置く |
| [issues.json](issues.json) | 現在優先する問題、範囲 `scope`、次の検証 `next`。P1を先に、P2は条件整備後、P3は保留。P0は緊急時用 |
| [references.json](references.json) | 出典名、区分 `category`、公開・参照のみ・未収集を表す `access`。未収集にURLがあっても原文の確認は未了 |
| [manuals.json](manuals.json) | 適用範囲 `application` と判定の根拠になった研究 |
| [schema.json](schema.json) | JSON Schema Draft 2020-12。`$defs` は各ファイル名と同名の行定義。検査時はファイルごとに行型を固定 |

共通列は `id`、`kind`、`field`、`title`、`summary`、`characterId`、`version`、`status`、`createdAt`、`updatedAt`、`researchDate`、`result`、`metricIds`、`priority`、`relatedResearchIds`、`paths`、`urls`、`tags`、`pending`、`recheck`、`sourceIds`。登録日・更新日と実験日を区別し、時刻から実験日を推測しない。汎用技術の人物IDはnull。記録のない配列は空。更新時は更新日も記入する。`paths` は公開済みの実在ファイル、`media` と資料のタイトルは照合用の名称。

## 検証状態の読み方

複数選択。判断の対象は `decision` と `result` を併読する。人物・資料・手引き自体に研究判定がない場合は空配列。

| 分類 | 読み方 |
|---|---|
| 実測結果 | 測定記録あり。今回の再測定、過去報告の再録、計測からの推定の区別は方法・条件とタグに記載 |
| 実装済み | コード、試作、制作物で存在を確認。見た目の合格は含意しない |
| 検証済み | 記録された条件で動作または品質を確認。全条件への適用は未確認 |
| 採用済み | 記載した版・環境で採用。試験ラボの既定と本番実装を分ける |
| 暫定採用 | 特定のカメラ、試作版などの範囲で採用 |
| 不採用 | 確認した方式を見送った。部分的に戻した版も対象箇所を記録 |
| 仮説 | 手順案や期待効果で、適用実績は別に確認 |
| 外部研究 | 外部の発表・参考候補。原文の確認区分は `access` を参照 |
| 未解決 | 研究当時に残った問題。現在の優先事項は課題台帳を確認 |

## 制作事例の更新

[事例のJSON](live2d/cases.json) と [専用Schema](live2d/cases.schema.json) は、既存の研究IDを章にまとめる追加の索引。研究・測定の件数には加算しない。[比較と版別の解説](../docs/live2d/cases/README.md)を総合索引と同じコマンドで生成する。

1. `cases[].chapters[]` に版の範囲、症状、変更、分かったこと、次の確認を記録する。`MEI-04` は章IDで、版別記録の `L2-M04` とは独立している。章IDは並べ替えても保持する。
2. `researchIds` は章で扱う記録。共通分野も含めて `asOf` までに登録した対象者の全記録を一度ずつ割り当てる。以降に登録した記録は人物ページ末尾に自動で出る。章に組み込んだら `asOf` を更新する。
3. `observations` は制作時の人による所見の要約。各項目は研究IDと出典IDを持つ。`metricIds` は章内の代表値。数値は `metrics.json` の参照先だけに登録する。`comparisons` は同じ症状について各人物の章と次の確認を結ぶ。`measurements` は同じ研究・同じ単位の測定を版順に並べる。姿勢、解像度、背景、集計窓、母数の一致と比較順は原典で確認する。
4. `issueIds` は次の検査に関係する課題。本人の左右と画面の左右、人の所見と機械計測、実装の確認と結果の確認を区別する。GitHubの再生成では公開サイトの写しは更新されない。

## 編集と検査

Python 3.10以上。リポジトリ直下で実行する。

```sh
python -m pip install -r tools/common/requirements.txt
python tools/common/catalog.py --write
python tools/common/catalog.py
python -B -m unittest discover -s tools/common
```

1. 類似する研究を探し、研究IDを新しく採番する。既存の測定は消さず、再試験は新IDから元IDに関連付ける。必要に応じて出典・手引き・課題も追加する。
2. 研究の `paths[0]` は `docs/<field>/experiments/<id>.md` とする。キャラクターの `relatedResearchIds` に新IDを入れる。指標は研究の `metricIds` と指標側の `experimentId` の両方を設定する。
3. 生成対象はルートINDEX、3分野の実験一覧・個別記録、2Dと3Dの人物履歴、課題・手引き・公開出典表。手書きファイルと定期調査は独立。検査はJSONの型、重複、参照方向、実在パス、相対リンク、生成物の古さを検出する。
4. `--urls` で外部リンクの一覧を表示する。通常検査はオフラインでURLの書式を判定するため、外部到達性は[公開前の検査記録](../docs/LINKS.md)と分けて確認する。

初回の版別記録は不明な項目を「未確認」「未測定」「記録なし」とした。たとえば [A72](../docs/live2d/experiments/L2-A72.md) から関連する3D長の再検証を開ける。
