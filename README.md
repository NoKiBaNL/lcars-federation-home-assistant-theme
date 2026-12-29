# LCARS Federation Home Assistant Theme

Five dark themes that turn Home Assistant into a starship console.

| Enterprise 1701-E | Enterprise 1701-E Nemesis |
| --- | --- |
| ![Enterprise 1701-E on a laptop](docs/images/1701-e-laptop.png) | ![Enterprise 1701-E Nemesis on a laptop](docs/images/nemesis-laptop.png) |
| Thick segmented bars, double elbows and number codes, in orange, mauve and salmon. Inspired by the ship in *First Contact*. | Long bars, wide elbows and round pills, in deep blue with sand and orange. Inspired by the same ship in *Nemesis*. |

| Enterprise 1701-D | Voyager 74656 |
| --- | --- |
| ![Enterprise 1701-D on a laptop](docs/images/1701-d-laptop.png) | ![Voyager 74656 on a laptop](docs/images/voyager-laptop.png) |
| A title between two lines, rounded menu tabs and pills, in bright orange, blue, lilac and yellow. Inspired by *The Next Generation*. | High, calm menu blocks, tiles with one round side and a small display in the bars, in silver, gold and blue. Inspired by *Voyager*. |

| Titan 80102 | |
| --- | --- |
| ![Titan 80102 on a laptop](docs/images/titan-laptop.png) | Hollow blocks with thin lines, sharp corners and small lights in the bars, in grey, white, salmon and blue. Inspired by the last season of *Picard*. |

- Works on phones, tablets, foldables and laptops
- Works in every language of Home Assistant, also from right to left
- Every colour comes from one short list that you can change
- Calm motion, as on the consoles in the series, that you can switch off
- No scripts, no tracking and no external downloads; the font is built in
- Works on its own, and gets the full LCARS frame with the free [UI eXtension (UIX)](https://github.com/Lint-Free-Technology/uix) integration

**Contents:** [Screenshots](#screenshots) · [Requirements](#requirements) · [Installation](#installation) · [Example dashboard](#example-dashboard) · [Change the colours](#change-the-colours) · [Change the shapes](#change-the-shapes) · [Motion](#motion) · [Update and uninstall](#update-and-uninstall) · [Troubleshooting](#troubleshooting) · [Tested with](#tested-with) · [Known limits](#known-limits) · [Development](#development) · [Credits](#credits) · [License](#license)

## Screenshots

### Phone

| 1701-E | Nemesis | 1701-D |
| --- | --- | --- |
| <img src="docs/images/1701-e-phone.png" width="240" alt="1701-E on a phone"> | <img src="docs/images/nemesis-phone.png" width="240" alt="Nemesis on a phone"> | <img src="docs/images/1701-d-phone.png" width="240" alt="1701-D on a phone"> |

| Voyager | Titan |
| --- | --- |
| <img src="docs/images/voyager-phone.png" width="240" alt="Voyager on a phone"> | <img src="docs/images/titan-phone.png" width="240" alt="Titan on a phone"> |

### Tablet

| 1701-E | 1701-D |
| --- | --- |
| ![1701-E on a tablet](docs/images/1701-e-tablet.png) | ![1701-D on a tablet](docs/images/1701-d-tablet.png) |

### Other cards, settings and dialogs

| 1701-E | 1701-D |
| --- | --- |
| ![Cards in 1701-E](docs/images/1701-e-controls.png) | ![Cards in 1701-D](docs/images/1701-d-controls.png) |
| ![Settings in 1701-E](docs/images/1701-e-settings.png) | ![Settings in 1701-D](docs/images/1701-d-settings.png) |
| ![Dialog in 1701-E](docs/images/1701-e-dialog.png) | ![Dialog in 1701-D](docs/images/1701-d-dialog.png) |

| Nemesis | Voyager | Titan |
| --- | --- | --- |
| ![Cards in Nemesis](docs/images/nemesis-controls.png) | ![Cards in Voyager](docs/images/voyager-controls.png) | ![Cards in Titan](docs/images/titan-controls.png) |

## Requirements

| | Version | Needed? |
| --- | --- | --- |
| Home Assistant | 2026.12 or newer | Yes |
| [UI eXtension (UIX)](https://github.com/Lint-Free-Technology/uix) | 10.0.0 or newer | Optional, recommended |

UIX draws the elbows, the segmented bars, the menu blocks and the tiles, and loads the font. Without it you still get all colours and card shapes:

![The theme without UIX](docs/images/without-uix.png)

> [!IMPORTANT]
> Do not use UIX and card-mod together. If you have card-mod, remove it first. UIX also reads existing `card_mod` styles.

## Installation

### Step 1. Install UIX (recommended)

1. In Home Assistant, go to **Settings > Marketplace**. You need an administrator account.
2. Search for **UI eXtension**, open it and select **Install**.
3. Restart Home Assistant if it asks you to.
4. Go to **Settings > Devices & services** and check that **UI eXtension** is in the list. If not, select **Add integration** and add it.
5. Reload the page in your browser.

### Step 2. Install the themes

Choose one of the two ways.

#### With the Marketplace (recommended)

1. Check that `configuration.yaml` in your Home Assistant configuration folder has these lines. If you have to add them, restart Home Assistant.

   ```yaml
   frontend:
     themes: !include_dir_merge_named themes
   ```

2. Go to **Settings > Marketplace** and search for **LCARS Federation**. If you do not find it, search for **LCARS**. The project was called **LCARS Enterprise 1701** before.
3. Open the theme, select **Install**, check the version and select **Install** again.

Home Assistant loads the themes right away.

#### By hand

1. Download [`themes/enterprise-1701.yaml`](themes/enterprise-1701.yaml). It holds all five themes. The file keeps the first name of the project, so that updates keep working.
2. Open your Home Assistant configuration folder. This is the folder that holds `configuration.yaml`.
3. Create a folder named `themes` if there is none, and put the file in it.
4. Check that `configuration.yaml` has these lines:

   ```yaml
   frontend:
     themes: !include_dir_merge_named themes
   ```

5. If you had to add those lines, restart Home Assistant. Otherwise go to **Settings > Tools > Actions** and run `frontend.reload_themes`.

### Step 3. Choose a theme

1. Select your name at the bottom of the sidebar.
2. Under **Theme**, choose one of the five:
   - **Enterprise 1701-D**
   - **Enterprise 1701-E**
   - **Enterprise 1701-E Nemesis**
   - **Titan 80102**
   - **Voyager 74656**

![Choose the theme in your profile](docs/images/choose-theme.png)

LCARS is a dark design, so all themes only have a dark mode. They stay dark on a device that uses light mode.

To make a theme the default for everyone, run this action once in **Settings > Tools > Actions**:

```yaml
action: frontend.set_theme
data:
  name: Enterprise 1701-E
  name_dark: Enterprise 1701-E
```

A choice in someone's own profile goes before this default.

## Example dashboard

The screenshots use [`examples/dashboard.yaml`](examples/dashboard.yaml).

1. Go to **Settings > Dashboards** and add an empty dashboard.
2. Open it, select the pencil, then the three dots and **Raw configuration editor**.
3. Paste the content of the file and save.
4. Replace the entities with your own. The file uses the entities of Home Assistant's demo integration.

These cards suit the themes best:

- **Heading** cards get a line that runs to the edge.
- **Tile** cards become blocks with a cap for the icon.
- **Sections** views use the space best on every screen size.

## Change the colours

Each theme has one list of 16 colours. Everything else follows from that list, so you never have to search through the rest of the file.

![A theme with other colours](docs/images/custom-colors.png)

*The 1701-E shape with other colours, made with the steps of option A.*

### What each colour does

| Colour | Used for |
| --- | --- |
| `background` | Page background |
| `on-color` | Text and icons on a coloured block |
| `text` | Main text |
| `frame` | Elbows, title frame and main bars |
| `block` | First block colour: menu, tabs and notification badges |
| `aux` | Second block colour, secondary text and inactive items |
| `deep` | Lines and quiet blocks |
| `active` | Items that are on, titles and main buttons |
| `current` | The selected menu item and tab |
| `muted` | Quiet actions |
| `accent` | Media players, fans and other accents |
| `success` | Locked, home and armed |
| `warning` | Open, unlocked and movement |
| `error` | Errors and alarms |
| `unavailable` | Unavailable and disabled items |
| `off` | Surface of cards, dialogs and items that are off |

**Enterprise 1701-E**

![Colours of 1701-E](docs/images/colors-1701-e.png)

**Enterprise 1701-D**

![Colours of 1701-D](docs/images/colors-1701-d.png)

**Enterprise 1701-E Nemesis**

![Colours of Nemesis](docs/images/colors-nemesis.png)

**Voyager 74656**

![Colours of Voyager](docs/images/colors-voyager.png)

**Titan 80102**

![Colours of Titan](docs/images/colors-titan.png)

### Option A. Make your own version in Home Assistant

You only need a text editor, such as the File editor app. Work in a copy, because an update replaces the original file.

1. Find the installed file in your configuration folder:
   - Marketplace: `themes/enterprise-1701/enterprise-1701.yaml`
   - By hand: `themes/enterprise-1701.yaml`
2. Create a new file, for example `themes/my-lcars.yaml`.
3. Copy **one** complete theme into it. A theme starts at its name, such as `"Enterprise 1701-E":`, and ends just before the next name or at the end of the file.
4. Change the name in **two** places. Both must be exactly the same:

   ```yaml
   "My LCARS":                  # 1. the first line
     ...
     uix-theme: "My LCARS"      # 2. further down
   ```

5. Find `YOUR COLOURS`. Change only the values between the quotes:

   ```yaml
         # ---- YOUR COLOURS: change the values between the quotes ----
         lcars-background: &t3_background "#000000"
         lcars-frame: &t3_frame "#4FA3A5"
         lcars-block: &t3_block "#7FC4B8"
   ```

   Keep the part that starts with `&`. The number after the `t` is different for each theme. It is what passes your colour on to the rest of the theme.

6. Save the file, go to **Settings > Tools > Actions** and run `frontend.reload_themes`.
7. Choose **My LCARS** in your profile.

Did you choose it before and do you still see the old colours? Reload the page.

### Option B. Use the colour files

This is the best way if you know Git, want to share your version or want to make several.

1. Fork or download this repository.
2. Install Python 3.11 or newer and the requirements:

   ```shell
   pip install -r requirements-dev.txt
   ```

3. Change a file in `src/colors`, or copy one to make an extra theme:

   ```shell
   cp src/colors/enterprise-1701-d.yaml src/colors/my-ship.yaml
   ```

4. In a copy, give the theme its own name and choose a shape:

   ```yaml
   theme: My Ship              # The name in Home Assistant, must be unique
   shape: enterprise-1701-d    # Or another file in src/shapes, without .yaml
   colors:
     frame: "#FF9900"
     # ...
   ```

5. Build the theme file:

   ```shell
   python scripts/build.py
   ```

6. Copy `themes/enterprise-1701.yaml` to your Home Assistant and run `frontend.reload_themes`.

The script stops with a clear message if a colour is missing, misspelled or not valid. The original colour files always keep their own shape, so changing one theme never changes the other.

### Tips for good colours

- Write colours as six characters with quotes: `"#4FA3A5"`. Without quotes, YAML reads the `#` as a comment.
- Text on coloured blocks uses `on-color`, which is black. Choose light or bright colours for the blocks, so the text stays readable.
- Aim for a contrast of at least 4.5:1 between each block colour and `on-color`, and between `text` and `off`. You can check this with the [WebAIM contrast checker](https://webaim.org/resources/contrastchecker/).
- Keep `success`, `warning` and `error` clearly different from each other and from `active`.
- Give `current` a colour of its own, so you can see at once where you are.

### Change one card only

You do not need a new theme for one card. Tile cards have their own **Color** setting. With UIX you can also use the theme colours on a card:

```yaml
type: tile
entity: sensor.outside_temperature
uix:
  style: |
    ha-card {
      --lcars-tile-body-color: var(--lcars-accent) !important;
    }
```

## Change the shapes

Each theme has a shape file in `src/shapes`. The four shapes with double elbows share `src/parts/elbow.yaml`. These files hold no colour values, only colour names such as `var(--lcars-frame)`. After a change, run `python scripts/build.py`.

| What | Where |
| --- | --- |
| Rounding of cards and dialogs | `lcars-round-start`, `lcars-round-end` and `ha-dialog-border-radius` under `variables` |
| Cap and edge of tiles | `lcars-tile-...` under `variables` |
| Bars in the header | the percentages in the gradients under `header` |
| Height of the bars and size of the elbows | `lcars-bar-upper`, `lcars-bar-lower` and `lcars-elbow` under `variables` |
| Menu | `uix-sidebar` |
| Number codes in 1701-E | the `content:` lines in `uix-sidebar` |

Font size, header height and everything else that all themes share are in `src/template.yaml`.

## Motion

With UIX, the themes move a little:

![Moving bars, menu and alarm in 1701-E and 1701-D](docs/images/motion.gif)

| What | When |
| --- | --- |
| Blocks in the bars dim and light up | Always, slowly |
| The bars and the menu build up | When a page opens |
| A tile pulses between red and a light colour | Alarm triggered, siren on, smoke, gas, carbon monoxide or water leak |

The pulse only works on tile cards that use the state colour. If you set a colour on the tile yourself, it does not pulse.

**Switch it off on one device.** Turn on *reduce motion* in the settings of your phone, tablet or computer. The themes follow that setting.

**Switch it off for everyone.** Make your own version with [option A](#option-a-make-your-own-version-in-home-assistant). Below the colours, set `lcars-motion` to `"0"`. With `"2"` everything moves at half the speed. This saves some power on a wall tablet that is always on.

> [!NOTE]
> The pulse is decoration. Do not rely on it as your only warning for smoke, gas or water.

## Update and uninstall

**Update.** The Marketplace shows new versions under **Settings > Updates**. If you installed by hand, replace the file and run `frontend.reload_themes`. Your own copy, such as `my-lcars.yaml`, does not change.

**Uninstall.**

1. Choose another theme in your profile.
2. Open the theme in the Marketplace, select the three dots and **Uninstall**. If you installed by hand, delete the file and run `frontend.reload_themes`.
3. UIX is a separate integration. Remove it only if you use it for nothing else.

## Troubleshooting

| Problem | Solution |
| --- | --- |
| The themes are not in the list | Check the `frontend:` lines in `configuration.yaml`, then restart Home Assistant. |
| I only see colours, no elbows or bars | Check that UIX is added under **Settings > Devices & services**, then reload the page. |
| My own copy has colours but no elbows or bars | The name on the first line and the name after `uix-theme:` must be exactly the same. |
| The letters look wide and plain | UIX loads the font. Choose the theme in your profile, not only for one view or card. |
| A change does not show | Run `frontend.reload_themes` and reload the page. In the companion app, close and reopen the app. |
| Home Assistant reports a YAML error | Check that every colour has quotes and that you did not change the indentation. |
| Something looks wrong after an update of Home Assistant | Look for a new version of the theme and of UIX, or open an issue with a screenshot and both version numbers. |

## Tested with

Home Assistant 2026.12.3 and UIX 10.0.0, all five themes, at 27 window sizes from 320 to 2560 pixels wide:

| Browser engine | Version | Used by |
| --- | --- | --- |
| Chromium | Chrome 159 | Chrome, Edge, Samsung Internet, Android app |
| Gecko | Firefox 162 and Firefox 98 | Firefox |
| WebKit | WebKitGTK 2.52 | Safari and all browsers on iPhone and iPad use Apple's version of this engine |

In each engine we checked the layout, the font, the header and menu, switching a light, opening and closing a dialog, the menu on a phone and the settings page. All worked. At two window sizes WebKit reports a page that is slightly too wide. That also happens with the standard theme of Home Assistant.

## Known limits

- The LCARS font has Latin letters only. Languages with another script, such as Greek, Russian, Arabic or Chinese, use a font of your device.
- Not tested yet on real devices or in the companion apps. Reports are welcome. See [Tested with](#tested-with).
- UIX changes parts of the page that can change in a new version of Home Assistant. The colours keep working if that happens, the frame may need an update.
- Settings pages with tabs, such as **Devices & services**, use a simple header line.
- Numbers along the axes of charts and the titles of some dialogs use the standard font.
- Home Assistant draws the icon of a selected option, for example in the alarm modes, in white. On light colours that has less contrast.
- Cards from other developers follow the theme as far as they use Home Assistant's own colours.

## Development

```text
src/template.yaml     shared base
src/colors/           one colour file per theme
src/shapes/           one shape file per theme
src/parts/            styles that several shapes share
scripts/build.py      builds the theme file
themes/               the result, do not edit by hand
tests/                tests for the script and the colours
```

Each source file starts with an explanation of how it works and what to keep in mind. Comments in the styles are for developers: the build script leaves them out of the theme file.

Before you open a pull request, run:

```shell
python scripts/build.py
python -m unittest discover tests
yamllint .
```

GitHub scans every change, and the whole project once a week, with SonarQube and CodeQL. The SonarQube scan fails on any open issue. It runs on a temporary server, so it needs no account.

The build script reads local files only. The theme holds no scripts, no templates that read your entities and no links to other servers.

## Credits

- LCARS was designed by Michael Okuda for *Star Trek: The Next Generation*.
- The colours of Nemesis, Voyager and Titan, and the idea for their bars, come from the themes of [TheLCARS.com](https://www.thelcars.com) by Jim Robertus. The styles in this project are our own and hold no code or images from that site.
- The look of 1701-D is inspired by the [LCARS page of Dino Ignacio](http://dinoignacio.com/lcars/).

## License

The code is available under the [MIT License](LICENSE). The [Antonio](https://github.com/googlefonts/antonioFont) font is available under the [SIL Open Font License 1.1](assets/fonts/OFL.txt).

This is an unofficial fan project. It is not affiliated with or endorsed by Paramount, CBS or the Open Home Foundation. Star Trek and related names are trademarks of their owners. The project contains no logos, images, sounds or other material from the series or films.
