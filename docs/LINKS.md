# 公開前の参照検査　2027-01-02

[検査の実行方法](../data/README.md) ／ [公開出典と未収集資料](REFERENCES.md) ／ [3D参考資料の内訳](3d/manuals/sources.md)

外部参照は初回集約時のURL文字列を重複除外した。既存の週次調査本文のリンクも対象に含む。この表は初回検査時点の記録であり、追加登録後は `python tools/common/catalog.py --urls` で再抽出する。

| 確認方法 | 件数 | 結果と限界 |
|---|---:|---|
| 公開Git履歴 | 107 | udonarium_lilyの取得済みコミット、ツリー、固定版のファイルを照合。URLの行番号は別途範囲を点検 |
| HTTP 200 | 60 | 応答を確認。提供内容・権利・今後の継続性は保証しない |
| HTTP 203 | 6 | PubMedの介在応答。全文読了と区別する |
| HTTP 403 | 3 | 自動照会に制限。下記の経路で再確認 |
| Xの公開投稿 | 57 | URL形式と過去資料の対応まで。本文や添付動画の到達性は未確認。再現結果に含めない |

403のうち[コーネル大学の解説](https://academy.allaboutbirds.org/feathers-article/)と[OpenCV公式リファレンス](https://docs.opencv.org/4.x/d7/d1b/group__imgproc__misc.html)は別経路で表示を確認。[垂直跳び研究の機関ページ](https://research.vu.nl/en/publications/coordination-in-vertical-jumping/)は再取得できず、[PubMedの書誌・抄録](https://pubmed.ncbi.nlm.nih.gov/3379084/)を照合した。参照先の原文未確認と、制作時に何を検討したかは分けて記録している。

リポジトリ内部は6台帳の参照先・ID・数値の所属・相対リンク・自動生成の一致を検査する。非公開資料の名称を相対リンクとして扱わない。既存の調査原文をリンク検査のために編集しない。
