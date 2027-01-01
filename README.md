# Valley Companion for Underdeck

A plugin for [Underdeck](https://github.com/zombiehausAI/underdeck) that puts your valley on a
touchscreen beside Disney Dreamlight Valley: backups, pictures, a daily checklist, a critter guide
and the community wiki.

This project is unofficial. It is neither endorsed nor supported by Disney or Gameloft.

> [!NOTE]
> Early software, for the Steam version on Linux. It has not yet been tried with the game itself:
> not the pictures, the save folder, or starting and closing.

## What it does
- **Home:** start, close and restart the game (close and restart are press-and-hold), take a
  picture, and see what is waiting today. The screen comes up when the game starts.
- **Today:** tick off who you have talked to and gifted, and the blue and green chests. Villagers
  start again at 5 AM, chests and critters at midnight, by this computer's clock.
- **Critters:** who is about now, what they love, and which you have fed.
- **Photos:** pictures of the game's window only, never your other screens. View them large, run a
  slideshow, or put one behind the pages, darkened as much as you like.
- **Backups:** back up now, restore by date, star the ones to keep for ever, and choose how many
  others to keep.
- **Wiki:** search recipes, villagers and items on a keyboard drawn on the screen.
- A break reminder, if you want one.

## Your save
A backup is a plain copy of the save folder. The plugin never reads or changes what is in it.

- One is made before the game is started from the plugin and after every session, if anything
  changed. Turn that off on the Backups tab.
- Nothing is overwritten, and a backup counts only once every file in it matches.
- Restoring backs up the current save first, and swaps it only after the copy checks out. The game
  must be closed. If it then offers a cloud save, choose the one on this computer.

Backups go to `ValleyBackups` in your Documents folder, and pictures to `Dreamlight Valley` in your
Pictures folder. Both can be changed, and so can the save folder if it is not found.

## Install
There is no release yet, so install from a copy of this repository:

    git clone https://github.com/zombiehausAI/underdeck-valley
    cd underdeck-valley
    ./install.sh

Then restart Underdeck and turn the plugin on under **Customise > Plugins**.

Pictures need the game to run as an X11 window, which Proton does by default. With
`PROTON_ENABLE_WAYLAND` set they will not work.

## Where the facts come from
Critters, villagers and wiki pages come from the
[Dreamlight Valley Wiki](https://dreamlightvalleywiki.com), written by its community under
CC BY-NC-SA. Pages are kept on your computer for a week. The wiki sometimes refuses programs; the
plugin then says so and tries again later. What you search for is sent to the wiki, and nothing
else leaves your computer.

## Development
    python3 -m unittest discover -s tests
    tools/preview.sh            # pictures of every page, from a pretend profile

## Licence
MIT, including the artwork, which is original. The Baloo 2 font is under the SIL Open Font
License, in `valley/fonts/OFL.txt`. Disney Dreamlight Valley is a trademark of its owners; this
holds none of the game's artwork.
