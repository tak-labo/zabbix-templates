# zabbix-templates

Zabbix で利用する template 集です。

## 目的

- 監視用途ごとに再利用しやすい template をまとめる
- import してすぐに使えるサンプルを管理する
- 今後 template を追加しやすい構成にする

## ディレクトリ構成

```text
templates/
└── basic/
    └── template_icmp_ping_simple.yaml
```

## 収録 template

| 分類 | ファイル | 内容 |
| --- | --- | --- |
| basic | `templates/basic/template_icmp_ping_simple.yaml` | ICMP Ping による到達監視用 template |

## 使い方

1. Zabbix の **データ収集 > テンプレート** を開く
2. **インポート** を選択する
3. `templates/basic/template_icmp_ping_simple.yaml` を指定する
4. 監視対象ホストへ template をリンクする

## 今後の追加方針

- `templates/` 配下に用途ごとのディレクトリを追加する
- template 名とファイル名は内容が分かる名前に統一する
- 1 template につき 1 ファイルで管理する