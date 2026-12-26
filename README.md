# スーパードンキーコングGB フルカラー化

ゲームボーイ『スーパードンキーコングGB』をゲームボーイカラー用にフルカラー化するパッチのソースです。
色と追加機能は Donkey Kong Land: New Colors Mode v1.01 をもとにしています。ROM と元パッチは入っていません。

## 組み立て方
1. 必要なもの：Python 3、Pillow、[RGBDS](https://github.com/gbdev/rgbds) 0.9.4（`rgbasm` と `rgblink`）
2. `python3 prepare.py 海外版.gb 日本版.gb DKL_v1.01.ips`
3. `python3 build.py` → `jpdx.gbc` ができます
4. `python3 tools/ips.py` → IPS パッチができます

## ファイル
- `build.py` … もとのパッチのプログラムを、日本版の番地に直して組みこむ
- `maps/` … 海外版と日本版の番地の対応表（`tools/al.c` で作成）
- `jpfix.py` … 起動画面・タイトルの色・ステージ名・メニューの日本語化
- `speed.py`, `asm/sync.asm` … 倍速モード化（処理落ちと色の書きもらしをなくす）
- `bugfix.py`, `asm/bugfix.asm` … もとのゲームにあったバグの修正（しゃがみのしぐさ・相棒がいるのにミス・高い所からの落下・ネッキーの弾）
- `menu.py`, `asm/menu.asm` … 追加メニューの修正（BGMが遅くなる・止まる、ボタンがききすぎる、Bで閉じると面に入る）
- `color.py`, `asm/color.asm` … 背景が白っぽい面で見えにくいノーティーと転がる岩の色を変える
- `tools/menu/` … 追加メニューの検査（音の回数・でたらめ操作・スタックの深さ）
- `tools/sweep.py` … 全ステージを端から端まで回って、色と処理落ちを調べる検査（SameBoy を使う）
- `tools/fly.py` … 敵がいる状態で面の中を回り、色と処理落ちを調べる検査
- `tools/play/` … ボタン操作だけで面を最初からゴールまで通す検査（libretro 版 Gambatte を使う）
  - `play.c` … ゴールまでの操作をさがす（`boss.c` と `boss_krool.c` はボス用）
  - `keys/` … 見つけた操作の記録（全34面。1バイト＝4画面ぶん）
  - `replay.c` … 記録を最初から再生して、色・処理落ち・クリア後を調べる。結果は `result.txt`
  - `fuzz.c`, `fall.py`, `necky.c` … でたらめ操作・落下・ネッキーの弾の検査
  - 面15の記録だけは、開始時に2画面待ち、音による画面飛ばしを止めた Gambatte で再生する
- `misaki.ttf` … 美咲ゴシック（門真なむ氏。自由に使えるフリーフォント）
