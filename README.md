[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/markcc830-creator/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/markcc830-creator/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# news-image-20261206 — The World in One Page

Entry for the make.fun bounty
[news-image-20261206](https://make.fun/bounty/news-image-20261206):
one image summing up the world's news of **Sunday 6 December 2026**.

## The image

A 1024×1024 newspaper front page, drawn from scratch by `main.py`:

- **Lead — Bitcoin rout rolls into Sunday.** Bitcoin near $43,935 at 05:19
  UTC, down 24.5% in five sessions; Saturday's low of $40,833 was the
  lowest since January 2024. A log-scale chart plots the slide from the
  $126,200 record (Oct 6, 2025) through Friday's $45,500 close and
  Saturday's low to Sunday's price.
- **Grid 01–04:** five tankers ablaze east of the Strait of Hormuz; a US
  F-16 down over Hormuz with friendly fire being probed; the Fort Hood
  execution (Sat Dec 5, first US military execution in 65 years); a tunnel
  fire in eastern China that killed 26.
- **Footer strip:** Trump tariff warning, 23-hour US stock trading, Nvidia's
  delayed 10-Q, Gaza bracing for a new storm.
- Every story carries its source and date on the page; older events are
  labelled with their date.

## How it is built

`main.py` is pure Python 3 standard library — no network, no files read.
It contains a hand-built 5×7 bitmap font, a small canvas library
(rectangles, lines, triangles, circles), a from-scratch PNG encoder
(zlib + CRC), and the page layout. Run it twice and `entry.png` is
byte-identical.

```sh
python3 main.py            # writes entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
```

## Referral

make.fun referral code: `b3znz7g0`

## License

MIT — see `LICENSE`.
