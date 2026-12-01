# Security Intelligence Portal QA記録（履歴）

実施日: 2026-11-30

## 検証済み
- Python unittest: 7/7 pass（成功、部分取得失敗時保持、初回失敗停止、placeholder拒否、SIL schema変化、外部URL拒否、HTMLへの安全なJSON埋込）
- Chromium/Playwright（模擬データ）: 6テーマ表示、KEV部分失敗時の前回値保持、Emerging/ATT&CK件数、複数Techniqueの連携、1280×720/1366×768/1920×1080/390×844/360×780の横スクロールなし、テーマ・文字サイズ切替、再取得失敗時の保持、JavaScript例外0。

## 未検証・公開前のゲート
- 実環境では peridotan.github.io のDNS解決不可。本番HTML/JSONスキーマ、公開Context Index、実際のデータ生成日時は未取得。
- GitHub Actionsの実行・Pagesデプロイ・本番サイトへの遷移は未実施。公開前に実環境で確認する。
- v0.2.0の本番データによる1366×768一画面表示は未確認（模擬データでは横スクロールなしを確認）。
- 初回の前回値なし・上流取得失敗はビルド停止。既存公開snapshotの取得/検証失敗も停止。保持値は現在の健全性を示さない。
- ライセンスと第三者データの表示要件は公開承認時に確認。

## rc1 再検証
- GitHub接続で対象ポータルリポジトリは404。未作成または接続から取得不可。
- 本番ビルド再試行はDNS解決エラー。公開停止は設計通り。
- MITライセンス案と第三者情報の注意書きを追加。上流データの実物・条件の最終確認は公開前に必要。
- 単体テスト7/7、Chromium模擬データ操作テスト再実行。

## 初回本番ビルド後の修正
- Run 46341657226: 単体テスト7件成功、本番SIL解析でカテゴリ紹介カードにメタデータが存在せず失敗。初回のため保持データなし、公開停止は設計どおり。
- SILのカテゴリナビゲーションカードを解析対象外とし、カテゴリ混在・重要カードのメタデータ欠落を検出する回帰テスト2件を追加。本修正後のCI・本番取得・最終操作QAは未確認。

## v0.2.0 初回デプロイ結果
- Run 46344141008: 単体テスト9/9成功、SIL/KEV/Emerging/TIDすべてfetched、Pagesデプロイ成功。所有者提供の実画面で主要指標を確認したが縦スクロールが必要だった。
## v0.2.1 修正・追加検証
- ヘッダー、ナビゲーション、記事カード、左右パネルの余白を縮小。標準デスクトップでは概要を1行（高い画面は2行）にする。拡大文字・モバイルでは縦スクロール許容。
- VIDの同一状態・同一取得/生成時刻は統合表示し、異なる場合は個別表示する。Prototype表記を除去し、表示版番号を統一。
- 本番snapshotを用いたChromium検査をpush/手動実行時のデプロイ前ゲートに追加。実行結果はActionsログで確認。現時点では修正後のテスト・公開画面は未確認。

## v0.2.1 本番結果（確認済み）
- Run 46350433442: 単体テスト9/9、4ソースfetched、模擬データブラウザー検査PASS、生成済み本番snapshotの5ビューポート検査PASS、Pagesデプロイ成功。
- 所有者提供の公開ページ画面で主要6テーマ、月次・四半期、VID/TID、検索欄、フッターの一画面表示を確認。
- 遷移先での実操作は当時未検証。旧Node.js Actionsの警告あり。

## v1.0.0-rc1 リリースゲート
- Node.js 24対応Actionsへ更新。公式action.ymlおよび公開リリースを確認済み。
- 生成した公開データでのブラウザーQA、公開済み兄弟サイトへのリンクおよび実際のCVE/ATT&CK連携操作をCIゲートに追加。
- CI成功、候補版公開ページ表示、所有者のライセンス・公開承認が必要。現時点では候補版CIの結果未確認。正式タグ未作成。

## v1.0.0-rc1 最終結果（確認済み）
- Run 46352291677 / commit 20db5a32ea1bae1fa66b4cabc13593a709b7c0d9: build・deploy成功。
- 単体テスト9/9、SIL/KEV/Emerging/TIDすべてfetched、ブラウザーQA PASS、1280×720・1366×768・1920×1080・390×844・360×780 PASS。
- 実際の3サイト遷移、SIL記事・レビュー・アーカイブ10リンク、VID実在CVE検索・絞り込み、TID Actor/Technique/Software調査、複数Technique引き渡し PASS。JavaScript例外なし。旧Node.js非推奨警告なし。
- 根拠: https://github.com/peridotan/security-intelligence-portal/actions/runs/46352291677

## v1.0.0 正式公開
- 2026-11-30、所有者からMITライセンスでの正式公開、バージョン更新、最終CI、タグ・GitHub Releaseの作成を明示承認。
- 画面表示・テストの期待版番号・文書をv1.0.0へ更新。既存3サイト、データ仕様、機能は変更しない。
- 正式版の最終CI結果とReleaseの成立はActions・GitHub Releaseの実績で確認する。上流条件の法的適合性を保証するものではない。

## v1.0.1 — SIL連携変更
- SIL PR #74 / Publish run 46376876848: 本番デプロイ、概要JSONスキーマ・8リンク、追加5テスト、公開HTML/JSON照合133件成功。
- SIPは公開概要JSONへ取得先を変更。旧snapshotのsource・取得日時を保持して移行互換性を確保。新規の異常系と旧方式との一致テストを追加。
- 移行コミット専用の本番比較ゲートで、旧HTMLと新JSONの8レコード・Context ID一致、新JSONから生成したsnapshotの一致を検証する。通常の更新はHTMLを取得しない。
- CI結果・公開後の実績はActionsで確認。SILトップページの変更はSIP移行成功後に別途実施。

## v1.0.3 — UI rollout PR
- Owner-reviewed Suite UI prototypeを基準に共通トークンとヘッダーを導入。SIL正規CSSの同梱元コミット 008bb7b08ef19e9ee97b6e33088dbf14fd3f0d66。
- 既存の単体・本番データ・一画面表示・実連携QAに加え、ライト/ダーク×3文字サイズ×6画面幅と同一オリジンでの設定保存/再読込を検証する。実際の結果はPR CIで確認する。

- Initial PR run 46562113885: smoke test and five standard viewports passed; expanded layout QA stopped due to selector collision between html[data-font-size] and the actual buttons. Restrict both UI handlers and QA selectors to buttons, then rerun all gates.
