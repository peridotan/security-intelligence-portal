# Changelog

## v1.0.3
- Suite UI v1.0の共通配色・コンパクトヘッダー・3段階文字サイズ・ローカルテーマ設定を導入。
- 既存データ処理・調査導線を維持し、表示設定の保存とレスポンシブQAを拡充。

## v1.0.2
- Four-site global navigation with active SIP tab, replacing duplicate route cards.

## v1.0.1 — 2026-11-30
- SILの公開概要JSON v1.0を参照し、SILの画面構造への本番依存を解消。
- 旧snapshotとの互換性・取得失敗時の取得元保持を追加。
- 移行時に旧HTMLとの8レコード・Context ID一致を検証するCIゲートを追加。
- 既存の画面構成・調査導線は維持。v1.0.0の正式Releaseは変更しない。

## v1.0.0 — 2026-11-30
- 所有者の正式公開承認を受け、MITライセンスの初回正式リリース用に版番号・文書を更新。
- 候補版で検証済みの一画面表示、自動更新、既存3サイト連携、障害時の前回値保持を維持。
- 最終CI・デプロイ成功を条件に正式タグとGitHub Releaseを作成する。

## v1.0.0-rc1 — 2026-11-30
- 正式リリース候補。既存UI、公開データ取得、前回値保持、Suite Integration Contract v1.0を維持。
- GitHub公式ActionsのNode.js 24対応版へ更新。
- 公開済み兄弟サイトへの実ブラウザー連携QAを追加。
- 最終CI (Run 46352291677) 成功。候補版としての検証を完了。

## v0.2.1 — 2026-11-30
- デスクトップ一画面向けのレイアウト、文字拡大時の省略解除。
- VID同一状態・同一時刻の統合表示。
- 本番snapshotを用いた5画面サイズのブラウザーQAをCIに追加。

## v0.2.0 — 2026-11-30
- 公開データ収集・検証・GitHub Pagesデプロイの実装。
- 初回本番SILカード解析の修正、回帰テスト2件追加。
- 初回Pages公開成功。

## v0.1.0
- 3サイトへのナビゲーション、Current Intelligence、VID/TID概要の試作。

## v1.0.4
- Add direct Environment Profile settings entry, align Emerging / Loaded sample label and Integration Contract v1.1 link, update live context regression to distinguish Portal from article. No snapshot or environment storage changes.
