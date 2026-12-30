# Changelog

## 1.2.1

- The menu and the bars at the top now join exactly, also on screens that show the page at 125% or 150%, such as many Chromebooks and laptops. This was off by one pixel in all themes
- The bars are a little thicker in Enterprise 1701-E and a little thinner in Voyager, Nemesis and Titan
- The line under the tabs in Settings no longer touches the bars
- Enterprise 1701-E: the end of the bar on phones has the right colour

## 1.2.0

- New name: LCARS Federation Home Assistant Theme, because there are now more ships than the Enterprise. Your chosen theme, your own copies and the updates keep working
- New theme: Voyager 74656
- New theme: Enterprise 1701-E Nemesis
- New theme: Titan 80102
- For developers: shared styles are now in one place, in `src/template.yaml` and `src/parts`
- Enterprise 1701-E and Enterprise 1701-D look the same as before
- If you made your own copy of a theme, it does not change. In the new file the colours of 1701-E start with `&t3_` instead of `&t1_`

## 1.1.1

- Phones: the first tab no longer lies on the coloured corner, and the corner grows with a camera cut-out in landscape
- Tiles: space between the coloured block and the controls
- Pages with tabs, such as Settings > Tools: the tabs no longer run into the bars or the corner, and the back arrow is visible
- Media browser: space between the rows
- Text stands in the middle of buttons and is no longer cut off (not in Safari, which ignores this setting)
- 1701-E: the icon of a vertical tile that is off is visible

## 1.1.0

- Motion, as on the consoles in the series: blocks in the bars dim and light up, the bars and the menu build up when a page opens, and tiles pulse during an alarm, smoke, gas or a water leak. Needs UIX. You can switch it off, see the README
- The theme is in the Marketplace, so the install steps now start with the Marketplace search
- The build script now names the file and the part when something is missing, and finds brackets and quotes in the styles that are not closed
- The menu, bars, elbows and cards are mirrored in languages that are read from right to left, such as Arabic and Hebrew
- The font has the letters of more languages, such as Polish, Czech, Turkish, Hungarian and Romanian
- Removed styles that had no effect
- Every source file now explains how it works, for developers

## 1.0.2

- New release for the Marketplace review, no changes to the themes

## 1.0.1

- The project moved to the GitHub account NoKiBaNL; the links and the license now use that name
- No changes to the themes

## 1.0.0

First release.

- Two themes: Enterprise 1701-E and Enterprise 1701-D
- Shared base with a separate colour file and shape file for each theme
- Works without extra software; UI eXtension (UIX) adds the full LCARS frame
- Built-in Antonio font, no external downloads
- Example dashboard
