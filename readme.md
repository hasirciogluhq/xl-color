# xl-color

ANSI colors and styles for terminal output in [xlang](https://github.com/hasirciogluhq/xlang): the basic and bright colors,
backgrounds, text styles, the 256-color palette, 24-bit colors, markup, gradients and links. It finds out how many colors the
terminal shows and uses the nearest ones, switches itself off when the output is not a terminal or the user asks for no color,
and measures, pads and cuts colored text by the columns it takes.

[![ci](https://github.com/hasirciogluhq/xl-color/actions/workflows/ci.yml/badge.svg)](https://github.com/hasirciogluhq/xl-color/actions/workflows/ci.yml)

## Install

```bash
xl pkg add github.com/hasirciogluhq/xl-color
xl pkg install
```

or by hand in `xlang.toml`:

```toml
[dependencies]
"github.com/hasirciogluhq/xl-color" = "v0.2.0"
```

## Usage

```xlang
from "std" import println
from "github.com/hasirciogluhq/xl-color" import red, green, yellow, bold

@entry fn main() -> i32 {
    println(red("error: something failed").asStr())
    println(green("ok").asStr())
    println(yellow("warning").asStr())
    println(bold("done").asStr())
    return 0
}
```

Every helper takes a `str` and returns a `String`: the text between the color's sequence and a reset (`ESC[0m`). Pass a
`String` as `s.asStr()`.

Colored text can stand inside colored text: the outer color comes back after the inner one ends. A line break is written
uncolored, so a background never fills the rest of a line.

### Markup

```xlang
from "github.com/hasirciogluhq/xl-color" import markup, escapeMarkup

println(markup("[bold red]error:[/] cannot open [underline]notes.txt[/]").asStr())
println(markup("[white on #aa0000] FAIL [/] list[0]").asStr())     // brackets without a style stay

local name = escapeMarkup("[red]")                                 // text from outside: "[[red]" prints as "[red]"
```

`[style]` starts a style on top of the open ones and `[/]` ends the last one. A style is a list of words:

- `bold`, `faint`, `italic`, `underline`, `doubleUnderline`, `blink`, `reverse`, `hidden`, `strike`, `overline`
- a color: `red`, `hiRed`, `gray`, ... (the names of the functions), `#ff8800`, `#f80`, `color(208)` of the 256-color palette
- `on` before a color for the background

`parseStyle` reads the same words into a `Color`, for a theme in a configuration file.

### Several attributes

```xlang
from "github.com/hasirciogluhq/xl-color" import Attribute, style

local title = style(Attribute.Bold, Attribute.Underline, Attribute.FgHiMagenta)
title.println("bold, underlined, bright magenta")
local line = title.wrap("as a String")
```

### 256 colors, RGB and hex

```xlang
from "github.com/hasirciogluhq/xl-color" import Attribute, Color

local orange = Color()
orange.hex("#ff8800")              // also "ff8800", "#f80", "f80"; false for anything else
orange.println("24-bit orange")

local badge = Color(Attribute.Bold)
badge.fg256(16)                    // palette index 0-255
badge.bg256(214)
badge.println(" badge ")

local custom = Color()
custom.rgb(30, 144, 255)
custom.bgRgb(20, 20, 20)
```

`Rgb` holds a 24-bit color as a value; `parseHex` and `hsl` make one, and `mix` blends two.

### Gradients and links

```xlang
from "github.com/hasirciogluhq/xl-color" import Rgb, gradient, rainbow, link

println(gradient("violet to orange", Rgb { r: 138, g: 43, b: 226 }, Rgb { r: 255, g: 136, b: 0 }).asStr())
println(rainbow("every color").asStr())
println(link("the docs", "https://hasirciogluhq.github.io/xlang-docs/").asStr())    // "the docs (https://...)" in a pipe
```

### Tables and logs

```xlang
from "github.com/hasirciogluhq/xl-color" import green, padEnd, truncate, displayWidth, strip

local cell = green("日本語")
println("| {} |", padEnd(cell.asStr(), 12))    // padded by columns: escape sequences count none, 日 counts two
println(truncate(cell.asStr(), 5).asStr())      // "日本…", still green and still closed
local plain = strip(cell.asStr())               // without colors, for a log file
```

### Standard error

```xlang
local warning = style(Attribute.FgYellow)
warning.eprintln("careful")                     // colored when standard error is a terminal, even with standard output in a pipe
```

## API

| Name | What it does |
|---|---|
| `black`, `red`, `green`, `yellow`, `blue`, `magenta`, `cyan`, `white` | basic foreground colors |
| `gray`, `hiRed`, `hiGreen`, `hiYellow`, `hiBlue`, `hiMagenta`, `hiCyan`, `hiWhite` | bright foreground colors |
| `bgBlack`, `bgRed`, `bgGreen`, `bgYellow`, `bgBlue`, `bgMagenta`, `bgCyan`, `bgWhite` | basic background colors |
| `bold`, `faint`, `italic`, `underline`, `doubleUnderline`, `overline`, `blink`, `hidden`, `reverse`, `strike` | text styles |
| `style(..attrs) -> Color` | a `Color` with several attributes |
| `parseStyle(spec) -> Option<Color>` | the style a text names, such as `bold red on #222222` |
| `markup(s) -> String`, `markup(s, fd)` | `s` with its `[style]...[/]` tags turned into colors |
| `escapeMarkup(s) -> String` | `s` so that `markup` prints it as it is |
| `gradient(s, start, end)`, `gradient(s, stops)` | `s` running through two or more `Rgb` colors (`*Vec<Rgb>`) |
| `rainbow(s) -> String` | `s` in the colors of the rainbow |
| `link(text, url) -> String` | a link the terminal opens |
| `strip(s) -> String` | `s` without escape sequences |
| `displayWidth(s) -> usize` | the columns `s` takes (its widest line) |
| `padEnd(s, n)`, `padStart(s, n)`, `center(s, n)` | one line of text filled with spaces to `n` columns |
| `truncate(s, n)`, `truncate(s, n, ending)` | one line of text cut to `n` columns, ending in `…` or `ending` |
| `Rgb { r, g, b }`, `c.mix(to, t)` | a 24-bit color, and the color `t` (0.0 to 1.0) of the way to another |
| `parseHex(code) -> Option<Rgb>`, `hsl(hue, saturation, lightness) -> Rgb` | a color from a hex code, or from degrees and 0.0 to 1.0 |
| `Color()`, `Color(a)` | an empty color, or one with attribute `a` |
| `c.add(a)`, `c.add(&other)` | adds an attribute, or everything another `Color` has |
| `c.fg256(n)`, `c.bg256(n)` | 256-color palette foreground / background |
| `c.rgb(r, g, b)`, `c.bgRgb(r, g, b)` | 24-bit foreground / background; also from one `Rgb` |
| `c.hex(code)`, `c.bgHex(code)` | 24-bit color from `#rrggbb` or `#rgb`; `false` when malformed |
| `c.wrap(s) -> String` | `s` between the sequence and a reset (`str` or `*String`) |
| `c.wrap(s, fd)`, `c.sequence(fd)` | the same for the stream `fd` (1 standard output, 2 standard error) |
| `c.print(s)`, `c.println(s)` | writes the wrapped text to standard output |
| `c.eprint(s)`, `c.eprintln(s)` | writes the wrapped text to standard error |
| `c.sequence() -> String` | the sequence alone, empty when colors are off |
| `c.isEmpty()`, `c.clone()` | true when nothing was added; a copy |
| `enabled()`, `enabled(fd)` | true when sequences are written |
| `colorLevel()`, `colorLevel(fd)` | `ColorLevel.None`, `Basic` (16 colors), `Palette` (256) or `TrueColor` |
| `setLevel(level)`, `setEnabled(on)`, `resetEnabled()` | forces a level, all colors or none, or goes back to detection |

`Attribute` holds every SGR code: `Reset`, `Bold`, `Faint`, `Italic`, `Underline`, `Blink`, `Reverse`, `Hidden`, `Strike`,
`DoubleUnderline`, `Overline`, `FgBlack`..`FgWhite`, `FgDefault`, `BgBlack`..`BgWhite`, `BgDefault`, `FgHiBlack`..`FgHiWhite` and `BgHiBlack`..`BgHiWhite`.

## When colors are written

Decided once for each of standard output and standard error, on first use, unless `setLevel` or `setEnabled` forces it:

1. `FORCE_COLOR` set and not empty: `0` or `false` is off, `2` the 256-color palette, anything else every color
   ([force-color.org](https://force-color.org)).
2. `NO_COLOR` set and not empty: off ([no-color.org](https://no-color.org)).
3. `CLICOLOR_FORCE` set and not `0`: every color ([bixense.com/clicolors](https://bixense.com/clicolors/)).
4. `CLICOLOR=0` or `TERM=dumb`: off.
5. The output is a file or a pipe: off.
6. Windows: every color when the console accepts virtual terminal processing, which xl-color turns on (the classic console
   window on Windows 10 1511 and later). Otherwise only in terminals that interpret the sequences themselves (Windows
   Terminal, VS Code, ConEmu, ANSICON, MSYS2, Cygwin, Git Bash).
7. `COLORTERM=truecolor` or a terminal known for it (kitty, Alacritty, WezTerm, Ghostty, foot, iTerm2, VS Code): every color.
   A `TERM` with `256`, or Apple's Terminal: the 256-color palette. Any other: the 16 basic colors.

A color the terminal cannot show becomes the nearest one it can, so `#ff8800` is palette color 208, or yellow with 16 colors.

## Development

```bash
xl test                              # unit tests
xl run examples/demo.xl              # every kind of color once
test/run.sh                          # what CI runs: the unit tests, then the demo with colors off and forced on
python3 scripts/width-table.py       # the Unicode tables of widths.xl, for a new Unicode version
```

The tests and the demo import the library relatively (`"../index"`); in a project that depends on xl-color, import
`"github.com/hasirciogluhq/xl-color"` instead.

CI runs the tests on Linux (x86-64, arm64) and Windows x86-64 with the newest `xlc` and stdlib releases.

Releases are made by [release-please](https://github.com/googleapis/release-please) from
[Conventional Commits](https://www.conventionalcommits.org/) on `main` (`feat: ...`, `fix: ...`). It keeps a release pull
request open; merging it writes `CHANGELOG.md`, tags the merge commit and creates the GitHub release.

## License

Apache 2.0
