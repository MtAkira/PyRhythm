## 概要
pythonとpygameで作成した、シンプルな4レーンの音楽ゲームです。
midiファイルを元に譜面を生成しています。

## 実行方法

本ゲームは Python 3 と以下の外部ライブラリを使用しています。

- pygame
- mido

事前に以下のコマンドで必要なライブラリをインストールしてください。

```bash
pip3 install pygame mido
```

インストール後、以下のコマンドを実行してください
```
python3 main.py
```
## 操作方法
ゲームは以下の方法で操作できます
### タイトル画面
上矢印キー、下矢印キーでボタンを選択し、エンターで実行します
### 選曲画面
上矢印キー、下矢印キーで曲を選択し、エンターで曲を開始します
### 演奏画面
d,f,j,kキーがそれぞれ、左から1レーン目、2レーン目、3レーン目、4レーン目に対応しています。
上から降ってくる棒が、下の線に触れたタイミングで、対応するキーを押してください。
タイミングが合っているほど、高得点になります。
### リザルト画面
エンターキーでタイトル画面に戻ります

## 工夫した点
- 叩くオブジェクトが多くなっても処理できるように、時間軸でソートして効率化
- 複数解像度への対応
- スプライトという概念の実装を使用して、スプライトを追加しやすくする

## 苦労した点
- 譜面の生成
- UIの生成

## できなかった点
- lizardのリファクタリング
- midiファイルをそのまま再生する

## License

Some of the MIDI files in this repository were obtained from the Mutopia Project:
https://www.mutopiaproject.org/

Each Mutopia Project piece is licensed according to the original contributor’s choice
(e.g., Creative Commons licenses such as CC BY-SA, or Public Domain).  
Please check the original Mutopia Project page for each piece to see its exact license.

Any MIDI files created by the repository author are licensed under Creative Commons
Attribution-ShareAlike 4.0 International (CC BY-SA 4.0).
https://creativecommons.org/licenses/by-sa/4.0/
