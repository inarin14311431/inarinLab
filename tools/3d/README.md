# VRM・VRMA の構造計測

`vrm_inventory.py` は Python 3 の標準ライブラリだけを使い、GLB 2.0 の先頭 JSON チャンクを読み取る。対象ファイルは読み取り専用で開く。外部リソースやモデル内の URL は参照しない。コードとこの文書を `tools/3d/` に置いた状態で、リポジトリのルートから次のように実行する。

```sh
python tools/3d/vrm_inventory.py sample.vrm
python tools/3d/vrm_inventory.py first.vrm second.vrm motion.vrma > inventory.json
```

入力はファイル単位。絶対パスも指定可能。JSON の `files` は引数順で、`input_index` は1から始まる。ファイル名、絶対パス、作者、キャラクター名、ライセンス文、URI、ボーン名、例外の原文は出力しない。出典との対応は手元で順序を記録する。ファイル内容に基づく判別なので、拡張子だけを変えた GLB は VRM とみなさない。

出力の `file_count` は指定数、`errors` は失敗数。読み出せなければ `unreadable`、規格外の構造・未対応形式・JSON が64 MiBを超える場合などは `invalid_or_unsupported` として次に進む。終了値は全件読取成功で0、失敗を含む場合1、引数なしで2。

## VRM の集計条件

| JSON 項目 | 単位と意味 |
|---|---|
| spec_version | 拡張内の既知の版。未認識の表記は拡張により 0.x または 1.x にまとめる |
| meshes | メッシュ定義数。同一メッシュを使うノード数は加算しない |
| triangles | 各メッシュの各プリミティブのうち TRIANGLES（mode が4または省略）を集計。索引ありは indices、非索引は POSITION のアクセサ count を3で割った面数 |
| skipped_primitives | TRIANGLES 以外の個数。帯・扇形などは三角形に展開しない |
| human_bones | humanoid.humanBones の定義数。補助骨を含む全ノード数とは区別する |
| expressions | 1系は expressions 内の preset と custom のキー数の和。0系は blendShapeGroups の件数 |
| spring_groups | 1系は VRMC_springBone.springs、0系は secondaryAnimation.boneGroups の件数 |
| spring_joint_entries | 1系の全 springs の joints 要素の延べ数。重複除外や末端の省略なし。0系は null |
| colliders | 1系の VRMC_springBone.colliders の要素数。0系は null |

## VRMA の集計条件

`animations` はアニメーション総数。`human_bones` は VRMC_vrm_animation の人型ボーン定義数。`expression_nodes` は preset と custom に指定された表情ノード番号の重複を除いた件数。次の3項目は先頭のアニメーションを対象とする。

- `channels` はチャンネル数。同じ骨に複数のチャンネルが対応する場合がある。
- `tracked_expression_nodes` は表情ノードとチャンネル対象ノードの積集合の大きさ。キーの値が変化したかは判断しない。
- `last_input_s` は全サンプラーの入力アクセサに記録された最大時刻の最大値（秒）。省略があれば null。開始時刻を引いていない。

## 照合範囲と限界

初回の棚卸しでローカルの VRM 30ファイルと VRMA 12ファイルを処理した。VRM はメッシュ、三角形、人型ボーン、表情、揺れ物グループの5項目を元の集計と照合した。VRMA は共通素材8本でチャンネル数、演技4本で表情対象ノード数を照合した。いずれも一致した。非GLBと存在しないファイルを同時に指定しても次の有効入力を処理できることも確認した。

これらは保存された定義の検査である。バイナリの頂点位置、モーフ形状、実機上の揺れや再生品質、利用許諾は別途確認する。入力ファイルや対応表の公開可否は個別に判断する。
