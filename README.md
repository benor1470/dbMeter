Benchmark results kept in git, on the `benchmark-results` branch of this repository.

    python ci/results_branch.py checkout DIR            worktree of the branch (created empty if it does not exist)
    python ci/results_branch.py record ARTIFACTS DIR    copy one run's decisions and summaries to DIR/runs/<date>-<run>/
    python ci/results_branch.py publish DIR MESSAGE     commit DIR and push, rebasing on concurrent pushes

Layout of the branch:
    runs/<YYYY-MM-DD>-<run id>/   the gate decisions and summaries of one workflow run, plus manifest.json
    history.csv                   one line per recorded run
    cacheproof/<engine>/<key>.json   per-engine cache-proof results, reused while the key does not change
    cacheproof/latest.{json,md}   the latest cache-proof comparison
Only small summary files are kept; raw reports stay in the Actions artifacts.
