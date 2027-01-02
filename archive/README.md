# 以前の結論と再検証の条件

旧版を削除せず、判断が変わった箇所をここから参照する。原本の複製は置かない。

| 旧案 | 観察 | 次に採った方針・再開条件 |
|---|---|---|
| [マルベリH4](../docs/live2d/experiments/L2-MUL-H04.md) | 下地の欠損が減る一方、原画誤差が増えた | [H4β](../docs/live2d/experiments/L2-MUL-H04B.md)・[γ](../docs/live2d/experiments/L2-MUL-H04G.md)で顔の塗りと輪郭を別に見直す |
| [ライラR28](../docs/live2d/experiments/L2-LYR-R28.md) | 角度差分を増やすほど見かけの向きが逆行する箇所が生じた | 対応点と光沢を共通化し、正面1枚の小角度補正と比べる |
| [E41・41b](../docs/live2d/experiments/L2-E41.md) | 頭の弧や目鼻だけを動かすと輪郭上で顔が泳ぐ | [E45](../docs/live2d/experiments/L2-E45.md)と[E46](../docs/live2d/experiments/L2-E46.md)も不採用。輪郭と襟の固定点を増やすまで広角試験を凍結 |
| [メイメイM41](../docs/live2d/experiments/L2-M41.md) | 毛先の対応は改善したが、耳前の長さを合わせすぎると形が崩れる | 問題があった補正だけを外す。版全体の否定とは区別する |
| [アリサエマA33](../docs/live2d/experiments/L2-A33.md) | 簡略化で本人らしさが薄れた | 目元を戻しても横顔が平面的だったため[A35の三面図](../docs/live2d/experiments/L2-A35.md)で構図を再確認 |
| [A71](../docs/live2d/experiments/L2-A71.md) | 頭骨のガイドも髪と一緒に動き、過圧縮を見落とす | [A72](../docs/live2d/experiments/L2-A72.md)は頭骨を固定。A66を2D比較用に維持 |
| [ツツジ94](../docs/3d/experiments/TSU-94.md) | 視点依存の補正が必要 | [95](../docs/3d/experiments/TSU-95.md)以降は通常のVRMで成立する形状へ。専用表示も使う検証では94を対照にする |
| [シブキの襟B](../docs/3d/experiments/SHI-COLLAR.md) | 背面の白線が枝分かれ | 初稿から帯を引き直したCで静止状態を再確認。挙腕と肩は継続検査 |
