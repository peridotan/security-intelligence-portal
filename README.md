# Security Intelligence Portal v0.2.0-rc1 (release candidate)

既存3サイトの公開情報をまとめる入口。Suite Integration Contract v1.0を利用し、既存ツールの機能・データ・承認フローを変更しません。

## データ更新
毎日11:00 JST（予定）にGitHub Actionsで公開Pagesのみを取得し、軽量なsnapshot JSONとHTMLを生成して公開する構成。APIキー不要。SILの公開ホームの重要テーマ6件、最新月次/四半期、公開Context Index v1.1、VIDのKEV/非KEV候補別件数、TIDのATT&CK収録数・生成日時を取得します。件数は母集団を合算せず、脅威やリスクの順位とは扱いません。

- 公開済みポータルのsnapshotを先に取得し検証。HTTP 404のみ初回と扱う。その他の取得/検証エラーでは公開中止。
- 上流の取得/解析に失敗した場合、前回検証済みデータとその取得日時を保持し、失敗を表示。初回で保持データがない場合は公開しない。
- `attempted_at` はポータル更新試行時刻、`checked_at` は上流取得成功時刻、`generated_at` は上流生成時刻。成功を鮮度や健全性の保証とはみなさない。
- 関連CVE/ATT&CKは明示された公開Context Indexのみ使用。複数Techniqueから勝手に調査対象を選択しない。ナビゲーション情報は攻撃根拠ではない。
- 内部資産、Watchlist、未承認候補、Draft、内部レビューや個別利用者の情報は取得しない。

## ローカル検証
```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -p 'test_*.py'
python scripts/build.py --output site
python -m http.server 8000 --directory site
```
`template.html` は初期画面確認用（SILは2026-11-30リポジトリ抜粋、VID/TIDは未取得）。本番データを取得できない環境ではこのファイルを開く。`--fixture` はテスト専用で、本番CIでは使用しない。

## 公開前の確認
1. 本番の3サイトの公開URL、SIL HTMLセレクタ、Context IndexのURL・schema、VID/TID JSON schemaと時刻を確認する。
2. 新規リポジトリ `peridotan/security-intelligence-portal` を作成し、PagesのSourceをGitHub Actionsに設定する。初回は手動実行する。
3. Workflow成功と公開ページを確認。取得失敗時の保持表示、モバイル・PC、各リンクとCVE/ATT&CK引渡しを実ブラウザーで確認する。
4. MITライセンス案（LICENSE、Copyright (c) 2026 peridotan）と第三者情報の注意書きを同梱。正式公開前に所有者がライセンス・上流データ条件を確認する。まだ正式公開や本番疎通確認はしていない。

## 出典
- https://peridotan.github.io/security-intelligence-library/
- https://peridotan.github.io/vulnerability-intelligence-dashboard/
- https://peridotan.github.io/threat-investigation-dashboard/
- https://github.com/peridotan/security-intelligence-library/blob/main/SUITE_INTEGRATION_CONTRACT.md
- MITRE ATT&CK®: https://attack.mitre.org/ ; https://attack.mitre.org/resources/terms-of-use/

MITRE ATT&CK is a registered trademark of The MITRE Corporation. This portal is not endorsed by MITRE. 上流データには各提供元の条件が適用されます。

## 初回セットアップ（公開承認後）
GitHubで空のPublicリポジトリを作成し、Settings > Pages > SourceをGitHub Actionsに設定する。ZIPの内容を展開し、隠しディレクトリ `.github` を含む全ファイルを1コミットでpushする。mainへのpushによるworkflowを確認し、必要な場合だけ手動実行する。初回取得エラーの場合は公開を保留し、Actionsログを調べる。
