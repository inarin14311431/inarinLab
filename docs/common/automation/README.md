# 再検査コマンド

[容量調査と復元の手順](storage.md) ／ [ZIPの再構成試験](../experiments/X-ZIP-RECOVERY.md)

リポジトリのルートで実行する。入力は手元の研究用コピーを使う。原本を公開フォルダへ置く必要はない。

```sh
python -B -m unittest discover -s tools/common -p test_pose_residual.py
python tools/common/pose_residual.py カンナ_残差.csv
python tools/live2d/psd_audit.py --help
node tools/common/engine-replay.cjs /path/to/udonarium_lily
```

- **投影の補正量**　Python 3.10以上、標準ライブラリ。UTF-8 CSVの列は yaw、pitch、group、id、residual_x_px、residual_y_px。空入力、重複点、非有限値を拒否する。姿勢ごとに測点が異なれば same_point_set が false になる。全体の集計は点数で重み付けする。
- **PSDの構造**　[手順と判定](../evaluation/psd-audit.md)を参照。元のPSDと関連表を読み、親、位置、表示、格納データを検査する。圧縮だけでもハッシュは変わり得る。画質と残像は別途レンダーして調べる。
- **毛束の応答**　[実装と依存先](../2d-3d-conversion/engine.md)を参照。指定したチェックアウトのソースを実行するので、内容を確認した研究用の版を使う。フレーム率による毛先の位置差と根元の固定、区間長を比較する。

各検査は対象と基準を固定してから走らせ、現行版の手直し後も元の測定ファイルを残す。数値で合格しても、原画らしさや表情の印象は別途レビューする。
