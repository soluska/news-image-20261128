# news-image-20261128

![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Node 22](https://img.shields.io/badge/Node-22-339933.svg)
![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-7c3aed.svg)

A 1024×1024 newspaper front page, “THE WORLD TODAY”, summarising world news for Saturday, 28 November 2026 in one image: a lead story from Kunar, nine smaller story cards, and a markets footer. `draw.py` renders `entry.png` with Pillow, and `main.ts` copies the finished image to the make.fun output directory.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## License

MIT — see [LICENSE](LICENSE).
