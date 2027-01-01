name: News previews
on:
  schedule:
    - cron: '*/5 * * * *'
  workflow_dispatch:
permissions:
  contents: write
  pages: write
concurrency: previews
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: python3 scripts/make_previews.py
      - name: Save and publish
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          git add -A n
          git diff --cached --quiet && exit 0
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git commit -m "Update news previews"
          git pull --rebase
          git push
          gh api -X POST "repos/$GITHUB_REPOSITORY/pages/builds" || echo "Pages build not requested"
