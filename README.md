# MarkEdit Localizations

Community translations for [MarkEdit](https://github.com/MarkEdit-app/MarkEdit). Language packs require **MarkEdit v1.39.0+**.

## Using a language pack

[Download a language pack](https://markedit-app.github.io/localizations/), double-click the `.markeditlang` file, and choose **Install and Relaunch**. Installing a pack replaces the previous one. To update a translation, download and install it again.

Packs marked **Partial translation** use MarkEdit's built-in languages for missing strings.

To remove the pack, choose **MarkEdit → Restore Default Language…** and confirm **Restore and Relaunch**. This command uses your preferred built-in language, even when the rest of the app uses a different language.

To report a translation problem, include the language, where you saw the text, what it says, and what you expected. For layout problems, a screenshot helps.

## Translation contract

Use one UTF-8 JSON file per language in [translations/](translations/). The filename supplies the language identifier, for example `fr.json`, `pt-BR.json`, or `zh-Hant.json`. Use hyphens, not underscores.

```json
{
  "labels": {
    "%d of %d": "%1$d sur %2$d",
    "Bold": "Gras"
  },
  "menu": {
    "File > Open Recent": "Ouvrir un élément récent",
    "Format > Bold": "Gras"
  }
}
```

- **`labels`** maps exact English strings to translations. A shared key has one translation for all its uses.
- **`menu`** maps English menu paths to translated titles. Translate only the last component, never the path. `[Update]` stands for the menu whose title changes with update status.
- Both objects are required. Partial translations are welcome: omit missing entries instead of copying English or using empty strings. MarkEdit falls back to a built-in language. Translate at least one entry.
- Do not change keys, invent new ones, or add metadata. Case, punctuation and whitespace matter. The reference lists only the strings MarkEdit accepts. Some prompts, including installation and language recovery, intentionally use built-in translations.

### Reading the reference

Look up the same key in [reference.json](reference.json). Both sections use `comments` for translation guidance. Read all comments for a shared label. If a menu command has no comments, check its parent menu for context.

```json
{
  "labels": {
    "Normal": {
      "comments": ["Normal line spacing", "Normal mode for window toolbar"]
    }
  },
  "menu": {
    "Format > List": {
      "comments": ["Toggle a bulleted list. The toolbar's Toggle List label covers bullets, numbering and tasks."],
      "ids": ["ANX-uP-CA4.title"]
    }
  }
}
```

Only menu entries have `ids`. The compiler uses them to apply one translation to every matching storyboard object, such as the **Open Recent** command and its submenu. Neither `comments` nor `ids` belongs in a translation file.

## Working with a translation

Two rules matter most, especially for menus:

- **Follow Apple's macOS conventions.** Check TextEdit for standard menus, Pages for Find and Replace, and Finder for file operations. Use the [macOS localization glossary](https://applelocalization.com/macos) to look up the same action in your language. Match Apple's capitalization, punctuation and spacing for that control.
- **Use consistent terminology across MarkEdit.** Check menu titles against toolbar labels, settings, tooltips and alerts. Keep the same term for a feature, but adapt its grammar: `Update` is an action, `Updates` is a category and `Updating…` is a status.

**Using an AI agent?** Have it read [AGENTS.md](AGENTS.md) before translating. A request like “Add German localization” should be enough to produce a complete translation, review it in context, and run the local checks.

1. Read the [reference comments](#reading-the-reference) before translating. For example, `1 tab` refers to indentation, not a document tab. If two uses really need different wording, report the conflict in MarkEdit instead of inventing a second key.
2. Edit only the target language file. Preserve the order of the reference and keep one translation per line. Quick Search placeholders are complete phrases, not fragments.
3. Review each menu as a whole. Keep related commands in pairs, such as `Bigger` and `Smaller`, and distinguish different actions such as `Edit > Font > Bigger`, `View > Zoom In` and `Window > Zoom`.
4. [Validate and build the pack](#local-checks), then review the diff and try it in MarkEdit. A successful check verifies structure, not linguistic quality.

### Reviewing the interface

If text is cut off, try a shorter, natural translation. If that would change the meaning, keep the clear wording and report the layout issue with a screenshot and the menu path or control name.

- **Menus and toolbars:** Open the control to see what it does. For example, `Toggle List` opens a menu for bullets, numbering and tasks, so the French toolbar label is `Listes`, not `Liste à puces`. Check for identical titles on different commands in the same menu. Preserve ellipses and shortcut symbols.
- **Settings:** Try all four system fonts. The picker shows the name and size in the selected typeface, so a name that fits in the menu can still be cut off in the field. Check long options and radio groups on every tab.
- **Extensions:** Narrow the window with an installed extension that has an update. The update, reveal and uninstall buttons share space with its name and version. Shorten labels that crowd out this information, not every phrase that's longer than English.
- **Search and alerts:** Try each Quick Search filter and Find and Replace. Check a real match count, filename, extension name and version number. Natural wrapping in alerts is fine; clipped text or an unclear action isn't.

### Values inserted at runtime

Keep `%d` for integers and `%@` for text. Preserve argument types, counts and order. If the sentence requires reordering, number **every** argument starting at 1. For example, `JavaScript evaluation failed at line %d, column %d: %@` can become `%3$@ (%1$d, %2$d)`. Never mix numbered and unnumbered placeholders.

| Context | Meaning of the arguments |
| --- | --- |
| `%d of %d` | Current search match, then total matches, e.g. `2 of 5` |
| Bookmark and version counts | Bookmark position or number of file versions to delete |
| App and extension updates | Product version, minimum required version, or extension name as indicated in the English text |
| `Downloading%@` | Animated dots supplied by MarkEdit. Do not add your own ellipsis. Keep the arrow and spacing in titles beginning with `↑  `. |
| Export and scripting errors | Preserve the distinction between a file type, a filename extension, a document name and an error message. The app inserts the values, not the surrounding punctuation. |

`title`, `Column` and `Item` become editable Markdown, not UI labels. For instance `Column` appears in `| Column 1 | Column 2 |`. Use a single line without braces or backslashes. Avoid brackets in the link title and pipes in table cells. Preserve shortcuts such as `⌘` and `⇧⌘O`, and keep `MarkEdit` unchanged.

## Local checks

From the repository root, with Python 3.9 or later and no extra packages:

```sh
python3 scripts/pack.py translations/fr.json
python3 -m unittest discover -s scripts
```

The first command checks the source and prints coverage without saving a pack. It rejects unknown or duplicate keys, blank values, mismatched arguments and unsafe snippets. It also checks every menu path in the reference for malformed or duplicate storyboard IDs, even for partial translations. Values over 8 KiB and packs over 1 MiB produce review warnings, not app limits.

To build a language pack from the [French translation](translations/fr.json):

```sh
python3 scripts/pack.py translations/fr.json -o French.markeditlang
```

The `.markeditlang` file is a UTF-8 XML property list containing `version` (integer `1`), `language`, `labels` and `menu`. The compiler converts menu paths to storyboard IDs and sorts both translation tables for stable diffs.

You can inspect or edit a local copy in a text editor. Change only the translated strings, preserve placeholders, and escape `&` as `&amp;` and `<` as `&lt;`. For contributions, edit the JSON source in [translations/](translations/), not the generated pack.

## Publishing

Every push to `main` runs the [validation and publishing workflow](.github/workflows/validate.yml). It tests the compiler, builds all translations, and deploys the directory and packs together to GitHub Pages. Pull requests run the same checks and build without deploying. A failed build leaves the previous site live.

Each translation has a stable URL based on its filename, such as [fr.markeditlang](https://markedit-app.github.io/localizations/fr.markeditlang). The date on the directory is the last commit that changed that translation. Adding or removing a translation updates the directory automatically.

To preview the directory from a Git checkout, use Node.js 22 or later in addition to Python. No packages are required.

```sh
node scripts/build.mjs
```

Open `site/index.html` in a browser. Only `site/` is deployed, and it stays out of Git. In the repository's **Settings → Pages**, select **GitHub Actions** as the source.

## Updating the reference

The [sync workflow](.github/workflows/sync.yml) runs weekly and on demand. It proposes changes from MarkEdit's `main` branch in a pull request that updates only `reference.json`. While that PR is open, scheduled and manual runs skip the sync so contributors can commit translation updates on the same branch. After merge or closure, the next run checks for new changes.

GitHub Actions needs permission to create pull requests. To reproduce a sync on macOS with Xcode and a sibling MarkEdit checkout:

```sh
xcrun swift scripts/sync.swift ../MarkEdit
```

The script reads the **Export Language Pack Keys** input list, extracts Swift strings and their comments with `xcstringstool`, and matches eligible English menu titles to the storyboard. Review changed meanings and paths, migrate renamed keys, and remove obsolete entries. Don't edit `reference.json` by hand.

The script includes [curated menu notes](menu-notes.json) in `comments`. Add a note only when the path alone could mislead a translator. Explain what the command does, not how it is implemented. When a path changes, move its note to the new path. After editing notes, rerun the sync command and include the updated reference in the same PR. Comments never enter a pack.
