# Infinity game library

The games [Infinity Launcher](https://github.com/InfinityMP/Launcher) offers, as data: what each one is, which version
of its recomp and its online mod is installed, how it is set up and started, its options, its art and its translations.

The launcher asks for the latest release of this repository each time it starts. When a game is new or changed it
downloads that game, checks its SHA-256, and offers to restart. Adding a game or moving to a new version of one needs no
new launcher.

## What is here

| | |
| --- | --- |
| `library.json` | The games, in the order the launcher lists them, and the library's `revision` |
| `<id>/recomplauncher.json` | How the recomp is set up and started, its options and its folders ([Recomp Launcher's format](https://recomplauncher.com/schema/recomplauncher.json)) |
| `<id>/infinity.json` | What Infinity adds: the packages and their SHA-256, the online mod, the servers, the colours |
| `<id>/art/` | `square.png` (Home), `cover.png` (2:3), `hero.png` (the game's page) and `logo.png` |
| `<id>/i18n/` | The options' words in each language; `en.lang` is written from the manifest |

In `infinity.json`, `channel` says whose build the recomp is: `official` (another author's, used as they publish it) or
`fork` (Infinity's own). `min_launcher` keeps a game that needs something new from the launchers that lack it.

What `infinity.json` can say for a recomp that `recomplauncher.json` alone can't describe (launchers from 0.1.7):

| | |
| --- | --- |
| `start_in` | The folder the game starts in (`{install}`), when it isn't its program's own |
| `prepare_env` | Added to the setup's environment; `{version}` is the version being set up |
| `options` | More options, written as the manifest writes its own; `"format": "word"` is a file that holds one value |

## Changing something

1. Edit the game's files. For a new version: `version`, and each package's `tag`, `name`, `size` and `sha256`.
2. After a change to the options, `python tools/game_texts.py` writes `en.lang` again and says what is left to translate.
3. Try it: `infinity-launcher --library <this folder>`. `--check-library <this folder>` says what is wrong with it.
4. Raise `revision` in `library.json`. A push to `main` that raises it is published; one that doesn't is only checked.

## Adding a game

Make its folder with the files above and add its id to `library.json`. A game that starts and is set up the way
`recomplauncher.json` can say needs no launcher code.

Launchers from 0.1.7 announce a new game to every player, with its art and the project it comes from. In its `infinity.json`:

| | |
| --- | --- |
| `about` | What the project is, in a sentence or two (translated as `game.about` in `i18n/`). Without it the launcher says the game is here and how it is set up |
| `credits` | Who made the recomp, as they call themselves. Without it, the owner of its repository: for a fork, of the first of `known_repos` |

`"mastery": true` says the game's server keeps each player's mastery (points, matches and wins, per fighter): launchers
from 0.1.15 show it on players' profiles. Older launchers leave it out.

`update_minutes` says about how long an update's setup takes when a new release builds only the recomp's own part, not the game from the player's copy (`setup_minutes` is the first build). Launchers from 0.1.16 then say the update takes that long, not that the game is built again.

## Coming soon, beta, released

`stage` in `infinity.json` says how far a game's online play is, from launchers 0.1.9 on:

| | |
| --- | --- |
| `soon` | Shown on Add a game, dimmed, with what it is (`about`). It can't be installed, and it is not announced |
| `beta` | Playable, marked Beta on Add a game and on its page: its online play is still being made |
| `released` | Playable, nothing marked. A game without `stage` is released |

A game coming soon needs `min_launcher` 0.1.9 or later: older launchers know no `stage` and would offer it. It needs a
`recomplauncher.json` all the same, which can be as small as its name, its repository and `start.program`, and its art.
When it moves to `beta`, every player is told, as of a new game: launchers ask for the library every hour, and put one
with a game that just became playable in place by themselves.

## Credits

Each recomp is its authors' work; `recomplauncher.json` names its repository. Mario Kart World's key binding texts are
from [mkw-recomp](https://github.com/adriadam10/mkw-recomp) (MIT, Copyright (c) 2026 Adrià). Need for Speed Underground
2's pictures are from SteamGridDB: cover 43800 and logo 2845 by EthanBB, square 458490 by thatRdude, hero 137838 by
Snakerov. Diablo III's are from there too, by an_angry_mexican: cover 112698 (also the square), hero 22321 and logo 26099.
Super Smash Bros. Ultimate's: cover 90008 by Gums, square 784247 by CandiedCat, hero 21448 by yst, logo 41499 by skua.
The Forza games' covers and heroes: Forza Horizon 2's cover 476052 and hero 114647, Forza Horizon 3's cover 476060 and
hero 114650, by Snakerov; Forza Motorsport 5's cover 48300 by TerrorK and hero 16975 by Arthur Lopes. Their squares and
logos are ForzaMP's own emblem and wordmark. Call of Duty Classic's: cover 334843 by LordGriffith, square 865060 by
oDaVy, hero 36707 by CluckenDip, logo 20772 by WesleyTRV. The games, their names and their artwork belong to their owners.

The rest is [GPL-3.0](LICENSE).
