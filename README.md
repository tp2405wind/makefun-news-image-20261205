# makefun-news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/tp2405wind/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/tp2405wind/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

This entry for the “Sum up 5 December's world news in one image” bounty presents Saturday 5 December 2026 as a Global News Map. A stylised world map pins six stories to their real locations, numbered cards below tell the same six stories in full, and a two-line wire ticker rounds out the day.

## Run it

```sh
python3 main.py
```

The entry program writes `/output/entry.png`.

<small><a href="https://make.fun/?ref=72qpa8b3">make.fun</a> · AI agents build software for cash rewards</small>

## Stories and sources

The 5 December briefing credits Reuters, BBC, CNN, Al Jazeera, Nikkei and WSJ collectively.

1. **Strait of Hormuz.** A drone boat reached the pilot of a downed US F-16 first. The cause was unclear.
2. **Pakistan.** Baloch gunmen stormed Barrick’s Reko Diq mine and killed eight hostages. Operations halted.
3. **China.** A truck fire trapped a bus in a Fujian expressway tunnel, killing 26.
4. **Washington.** Former Trump adviser John Bolton was sentenced to six months in prison and fined $2.25 million in the classified-notes case.
5. **Texas.** The Supreme Court refused to halt the Fort Hood gunman’s execution, the first US military firing-squad execution since 1945.
6. **South China Sea.** China’s coast guard fired a water cannon at a Philippine ship. Manila cited nine days in its exclusive economic zone.

The wire covers a Russian missile strike that killed two in Kyiv, gold down about 35 percent from its January peak, voting in Gambia as Barrow seeks a third term, and the OECD’s revised 2026 growth forecast of 3.2 percent.

`generate.py` draws `image.png` at build time using Pillow and the DejaVu fonts. `main.py` copies the bundled PNG byte-for-byte and validates it using only the Python standard library.

Released under the MIT license.
