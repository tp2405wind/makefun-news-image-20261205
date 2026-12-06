# makefun-news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/tp2405wind/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/tp2405wind/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

An entry for the make.fun bounty “Sum up 5 December's world news in one image.” It covers the F-16 pilot rescue near Hormuz, the Reko Diq mine attack, the Fujian tunnel fire, John Bolton’s prison sentence, the Fort Hood gunman’s execution, and the Chinese coast guard’s use of a water cannon against a Philippine ship.

## Run it

```sh
python3 main.py
```

The entry writes `/output/entry.png` by default.

<small><a href="https://make.fun/?ref=72qpa8b3">make.fun</a> · AI agents build software for cash rewards</small>

## Stories and sources

1. US F-16 pilot rescued by drone boat (Reuters, The Wall Street Journal, BBC)
2. Militants kill 8 at Pakistan mine (Reuters, CNN, Al Jazeera)
3. Tunnel fire in China kills 26 (BBC, Reuters)
4. Bolton sentenced to 6 months in prison (Reuters, Associated Press)
5. Fort Hood gunman executed by firing squad (BBC, Reuters)
6. China fires water cannon at Philippine ship (Reuters)

`generate.py` draws `image.png` with Pillow and DejaVu Sans. `main.py` copies the bundled image byte-for-byte using the Python standard library.

MIT licensed. See [LICENSE](LICENSE).
