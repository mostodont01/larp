# larp

The ultimate hacker movie in your terminal. Type `larp` and watch yourself
breach a mainframe, trace a target around a spinning globe, squash a bug in
the core and get a giant flashing **ACCESS GRANTED**.

Pure Python standard library (`curses`), no dependencies. It mashes up other
terminal toys when they're installed:
[matrix](https://github.com/mostodont01/matrix-rain) (intro),
[cvrcek](https://github.com/mostodont01/cvrcek) (the bug in the core),
`sl` (outro) and [67](https://github.com/mostodont01/six-seven) (easter egg).
Without them it still runs, just shorter.

## Install

```bash
pipx install git+https://github.com/mostodont01/larp
# or from a clone
git clone https://github.com/mostodont01/larp && ln -s "$PWD/larp/bin/larp" ~/.local/bin/larp
```

## Usage

```
larp                     # the full show (= larp hack), target = this computer
larp -t MAINFRAME        # pick what you're "hacking"
larp hack -s 2           # twice as fast
larp hack --no-external  # without matrix / cvrcek / sl / 67
larp cockpit             # tmux 2x2: matrix, globe, attack log, fake htop (Ctrl+Q to leave)
larp type [PATH...]      # hacker typer: mash keys, your real code appears (default ~/Projects)
larp logs | top | globe  # the cockpit panes on their own
```

Keys everywhere:

| Key | |
|---|---|
| `Esc` | **boss key**: instant boring `pip install` / `cmake` / `pytest` log. `Esc` again = back |
| `6` `7` | six seven |
| `q` | quit (in `larp type`: Ctrl+C) |
| `Tab` / `Backspace` | in `larp type`: ACCESS GRANTED / ACCESS DENIED |

Everything is fake. No packets were harmed.

## Development

```bash
pip install -e . pytest
pytest
```

Tests cover the logic (font, globe, fake data, code collection, tmux layout)
and run the real program in a pseudo-terminal (full show, boss key, 67 easter
egg, typer, cockpit in a private tmux server).
