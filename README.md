# after

コマンドを実行する前後でディレクトリを比較し、追加・更新・削除されたファイルと容量の変化を表示します。Git で追跡していない生成物も対象です。

## インストール

Apple Silicon 搭載の macOS 15 以降に対応しています。ビルドには Xcode Command Line Tools が必要です。

```sh
brew install ai1411/tap/after
brew test ai1411/tap/after
```

Homebrew が Python 3.13 を管理し、Blood 0.0.26 はビルド時だけ使用します。例として `after -- echo hello` を実行できます。

<details>
<summary>ソースから開発する場合</summary>

Blood 0.0.26 と Python 3.13 を用意し、リポジトリ直下で実行します。

```sh
make check
```

</details>

## 拡張機能

`./after snapshot ../before.json` で対象外に新規保存し、複数の操作後に同じディレクトリから `./after diff ../before.json` で比較します。既存ファイルには上書きしません。

## ビルドが書き換えたファイルを調べる

```sh
after -- npm run build
```

```text
+ dist/app.81c2.js      340 KiB
~ dist/index.html         2 KiB → 3 KiB
- dist/app.29fa.js      300 KiB

1 added   1 modified   1 deleted
Net change  +41 KiB
Exit code   0
```

`--` 以降が実行するコマンドです。この例では古いバンドルが削除され、新しいバンドルと更新された HTML を合わせて 41 KiB 増えています。

## 差分の読み方

比較対象は実行前と終了後の2時点です。途中で作成されて消えたファイルは残らず、同じ場所で別のプロセスが行った変更も差分に含まれます。コマンドの実行を隔離したり、変更を自動で取り消したりする機能はありません。

## 開発計画

- [x] ファイルの内容とサイズを比較し、追加・更新・削除を分類する
- [x] コマンドが失敗した場合も差分を出力し、終了コードを引き継ぐ
- [x] `after snapshot` と `after diff` で、複数の操作をまとめて比較できるようにする

## 設計と実装タスク

[要件定義](docs/requirements.md) · [詳細設計](docs/design.md) · [Issue 一覧](https://github.com/AI1411/after/issues)

P0 は初版、P1 は追加機能です。

<a name="tasks"></a>

| 優先度 | 要件 | タスク | 先行要件 |
| --- | --- | --- | --- |
| P0 | [R01](docs/requirements.md#r01) | [#1 作業ツリーのスナップショットを採取する](https://github.com/AI1411/after/issues/1) | なし |
| P0 | [R02](docs/requirements.md#r02) | [#2 追加・更新・削除と正味の容量差を計算する](https://github.com/AI1411/after/issues/2) | R01 |
| P0 | [R03](docs/requirements.md#r03) | [#3 子コマンドの起動と終了状態を管理する](https://github.com/AI1411/after/issues/3) | R01 |
| P0 | [R04](docs/requirements.md#r04) | [#4 失敗時も差分を表示する実行フローを完成させる](https://github.com/AI1411/after/issues/4) | R02、R03 |
| P1 | [R05](docs/requirements.md#r05) | [#5 保存したスナップショットと現在の状態を比較する](https://github.com/AI1411/after/issues/5) | R02 |

## 操作例

### ヘルプに実行・保存・比較の3つの使い方を載せる

```sh
after --help
```

直接実行、snapshot、diff の例と保存先を対象外に置く理由を表示し、正常終了する。

### 変更件数と容量差だけを表示するモードを追加する

```sh
after --summary -- npm install
```

追加・変更・削除件数、正味容量差、終了コードを残し、ファイルごとの行を省略する。

### 表示対象をパスのパターンで絞る

```sh
after --include 'src/**' -- npm run build
```

一致した相対パスの変更だけを表示し、対象内の件数と全体件数を区別する。

### 容量差を読みやすい単位と増減の符号で表示する

```sh
after --human -- npm run build
```

各ファイルの前後サイズと合計差を B、KiB、MiB、GiB から選んで表示する。

### スナップショットを使えない理由と復旧方法を案内する

```sh
after diff ../before.json
```

ファイルなし・形式非対応・ルート不一致を区別し、それぞれに確認手順を示す。
