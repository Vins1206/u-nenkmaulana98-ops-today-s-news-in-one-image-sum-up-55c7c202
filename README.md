# Today's News in One Image — Monday 7 December 2026

[![Today's News in One Image](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![Rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/Vins1206/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![Reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/Vins1206/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

A program that writes ONE newspaper-style front page (PNG, 1024x1024)
summing up the world news of **Monday 7 December 2026**: a clear lead story,
then smaller stories grouped so the whole page reads in one glance. Every
story carries a short headline, a sentence or two of sourced fact, a small
drawn scene, and its source and date on the page.

## What it does

`main.py` (pure Python standard library, no network, no clock, no randomness)
draws the front page and writes it to `/output/entry.png`:

- **Lead — Pakistan:** eight hostages killed in the attack on the Reko Diq
  mine; work suspended. (Dawn and AP, 7 Dec 2026)
- **Gaza:** Israel says it killed Hamas military chief Nafiz Sobaih.
  (AP and Reuters, 7 Dec 2026)
- **Ukraine:** twelve killed as Russia hits Kyiv and the Kaniv dam.
  (Reuters, 7 Dec 2026)
- **Strait of Hormuz:** Iran says five tankers caught fire near Hormuz.
  (Anadolu and Reuters, 7 Dec 2026)
- **United States:** first U.S. military execution since 1961.
  (Stars and Stripes, 7 Dec 2026)
- **Technology:** AI labs find cracks in web encryption.
  (Anthropic / OpenAI, 7 Dec 2026)
- **In brief:** Schumer to retire in 2028; Fujian tunnel fire kills 26;
  Australia's under-16 social media ban hits 1.5m accounts.

The PNG is encoded by hand (zlib + struct) and every letter is drawn from a
built-in 5x7 bitmap font, so the output is byte-identical on every run.

## How to run

```sh
python3 main.py
# writes /output/entry.png (or $OUTPUT_PATH when set)
```

## How to check

```sh
python3 -c "import struct; d=open('/output/entry.png','rb').read(); print(len(d), 'bytes'); w,h=struct.unpack('>II', d[16:24]); print(w, 'x', h)"
```

## License

MIT — see `LICENSE`.
