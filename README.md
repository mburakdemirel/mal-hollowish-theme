# Hollowish — a cartoonish, Bleach-flavored MyAnimeList list theme

Custom CSS for MyAnimeList's **modern** anime list. Your list becomes a grid of sticker cards: chunky ink outlines, rounded corners and bouncy hovers, with a few Bleach bits floating around.

![Hollowish theme on a MyAnimeList anime list](docs/preview.jpg)

- **Sticker cards.** Each card's offset shadow shows its status: watching sky blue, completed mint, on hold yellow, dropped pink, plan to watch lavender.
- **Score moods.** The score sits in a round sticker that warms up with the score. 9 and 10 burn with a cartoon flame. Anything under 4 cracks, sags, gets a rain cloud, and its cover fades.
- **+1 episode.** When you're logged in on your own list, MAL's +1 episode link becomes a big round button.
- **Bleach bits.** The logo is a hollow mask. On wide screens (1400px+), Zangetsu, Hyōrinmaru, Benihime, Katen Kyōkotsu, Nozarashi, a Getsuga Tenshō, a Quincy cross and hell butterflies drift in the side margins.

## Install

1. On MAL, open **Profile → Edit Profile → List Style**. The list must use the **Modern** design.
2. Paste the contents of [`hollowish.css`](hollowish.css) into **Custom CSS** and save.
3. Keep the **Image** column on in your list settings. The cards use the cover images from it.

MAL filters `@import`, so the theme writes it as `@\import`. Leave that as it is.

## Preview locally

`preview/index.html` is a static copy of MAL's modern-list markup with MAL's base list CSS (`vendor/mal-base-list.css`) and the theme.

```sh
./dev.sh                  # dev panel: starts the server, one key to open, copy the CSS or rebuild
python3 serve.py          # just the server: http://localhost:8765, reloads live as you edit hollowish.css
```

The buttons in the preview's top bar open every popup MAL can show on a list page (`preview_panels.js`), and toggle MAL's dark mode.

To rebuild the preview from your own list:

```sh
# items.json: the JSON from https://myanimelist.net/animelist/<user>/load.json
# covers/:    one <anime_id>.jpg per entry
python3 build_preview.py items.json covers/
```

Cover images aren't committed (`preview/covers/` is gitignored), so the preview needs a rebuild to show covers.

The theme only targets MAL's own classes. If MAL changes its list HTML, the selectors may need updating.

## License

[MIT](LICENSE). `vendor/mal-base-list.css` and `vendor/mal-popups.css` are MyAnimeList's own CSS, included only so the preview renders; they are not covered by this license.
